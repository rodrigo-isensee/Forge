"""CI-SEM-REPETIR (v048 E14.373): o passo `arvore` do ci.yml reaproveita a suíte verde do envio anterior do PR só quando todo caminho
mudado é parecer, o run anterior gravou a base testada e tem as 6 partes verdes. O `run` do passo é extraído do ci.yml e executado de
verdade num repositório descartável, com um `gh` falso que confere a consulta e devolve o JSON que a API devolveria (os filtros são de
scripts/ci-reaproveita.py); qualquer guarda faltando roda a suíte inteira."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_manutencao  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

RAIZ = Path(__file__).resolve().parent.parent
CI = (RAIZ / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
NOME_DO_PASSO = "      - name: Árvore já provada na develop (SP4; sem prova, a suíte roda inteira)\n"
BASE = "b" * 40
CI_YML = ".github/workflows/ci.yml"
RUN = {"id": 4242, "path": CI_YML, "status": "completed", "head_repository": {"full_name": "o/r"}}
ARTEFATOS = {"artifacts": [{"name": f"base-{BASE}-1", "expired": False}]}
JOBS = [{"name": f"suíte (python 3.12, parte {n}/5)", "conclusion": "success"} for n in range(1, 6)] + [
    {"name": "teto de pulados (python 3.12)", "conclusion": "success"}, {"name": "outro", "conclusion": "success"}]
# o gh falso só responde a consulta exata (head do envio anterior, evento, run) e devolve o JSON que a API daria
GH_FALSO = ('#!/bin/sh\necho "$2" >> "$FALSO_LOG"\ncase "$2" in\n'
            '  "repos/$REPO/actions/runs?head_sha=$ANTES&event=pull_request&per_page=100") cat "$FALSO_DIR/runs.json" ;;\n'
            '  "repos/$REPO/actions/runs/4242/artifacts?per_page=100"|"repos/$REPO/actions/runs//artifacts?per_page=100") cat "$FALSO_DIR/artefatos.json" ;;\n'
            '  "repos/$REPO/actions/runs/4242/jobs?per_page=100"|"repos/$REPO/actions/runs//jobs?per_page=100") cat "$FALSO_DIR/jobs.json" ;;\n'
            '  *) echo "consulta inesperada: $2" >&2; exit 1 ;;\nesac\n')


def run_do_passo():
    resto = CI.split(NOME_DO_PASSO, 1)[1]
    corpo = resto.split("        run: |\n", 1)[1]
    linhas = []
    for linha in corpo.splitlines():
        if linha.strip() and not linha.startswith("          "):
            break
        linhas.append(linha[10:])
    return "\n".join(linhas) + "\n"


class ReaproveitaSoDeEnvioSoDeParecer(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.d = Path(self._t.name)
        self.repo = self.d / "repo"
        (self.d / "bin").mkdir()
        (self.d / "bin" / "gh").write_text(GH_FALSO, encoding="utf-8")
        (self.d / "bin" / "gh").chmod(0o755)
        self.env = sem_manutencao({"PATH": f"{self.d / 'bin'}:{os.environ['PATH']}", "HOME": str(self.d), "GIT_CONFIG_GLOBAL": "/dev/null",
                                   "GIT_CONFIG_SYSTEM": "/dev/null", "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                                   "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"})
        self.api(runs=[RUN], artefatos=ARTEFATOS, jobs=JOBS)
        (self.repo / "scripts").mkdir(parents=True)
        shutil.copy(RAIZ / "scripts" / "ci-reaproveita.py", self.repo / "scripts" / "ci-reaproveita.py")
        self.git("init", "-q", "-b", "x")
        self.escrever({"scripts/arvore-testada.py": "import sys\nsys.exit(1)\n", "codigo.py": "a = 1\n", "docs/reviews/a.md": "1\n",
                       "tests/leitor.py": "LE = 'docs/reviews/citado.md'\n",
                       "tests/partes.py": "P = ('docs/security', 'so-no-nome.md')\n"})
        self.antes = self.commitar()

    def api(self, runs=None, artefatos=None, jobs=None):
        dados = {"runs": runs and {"workflow_runs": runs}, "artefatos": artefatos, "jobs": jobs and {"jobs": jobs}}
        if runs == []:
            dados["runs"] = {"workflow_runs": []}
        for nome, valor in dados.items():
            if valor is not None:
                (self.d / f"{nome}.json").write_text(json.dumps(valor), encoding="utf-8")

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.repo, env=self.env, capture_output=True, text=True, check=True).stdout.strip()

    def escrever(self, arquivos):
        for nome, texto in arquivos.items():
            (self.repo / nome).parent.mkdir(parents=True, exist_ok=True)
            (self.repo / nome).write_text(texto, encoding="utf-8")

    def commitar(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "c")
        return self.git("rev-parse", "HEAD")

    def provada(self, mudar, **troca):
        """Faz o envio que `mudar` descreve, roda o passo e devolve o `provada` que ele escreveu."""
        self.escrever(mudar)
        cabeca = self.commitar()
        saida, resumo = self.d / "saida", self.d / "resumo"
        saida.write_text("", encoding="utf-8")
        env = {**self.env, "GITHUB_OUTPUT": str(saida), "GITHUB_STEP_SUMMARY": str(resumo), "REPO": "o/r", "EVENTO": "pull_request",
               "BASE_REF": "develop", "HEAD_REPO": "o/r", "HEAD_SHA": cabeca, "BASE_SHA": BASE, "ANTES": self.antes,
               "ACAO": "synchronize", "FALSO_DIR": str(self.d), "FALSO_LOG": str(self.d / "gh.log"), "GH_TOKEN": "x"}
        env.update(troca)
        r = subprocess.run(["bash", "-c", run_do_passo()], cwd=self.repo, env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        return saida.read_text(encoding="utf-8").strip()

    def varios(self, esperado, casos, **troca):
        for mudar in casos:
            with self.subTest(mudar=list(mudar)):
                self.setUp()
                self.assertEqual(self.provada(mudar, **troca), esperado)

    def test_so_parecer_de_classe_reaproveita_e_a_consulta_confere(self):
        self.varios("provada=true", ({"docs/reviews/b.md": "2\n"}, {"docs/qa/q.md": "2\n"}, {"docs/security/s.md": "2\n"},
                                     {"docs/devops/d.md": "2\n", "docs/qa/q.md": "2\n"}))
        consultas = (self.d / "gh.log").read_text(encoding="utf-8").splitlines()
        self.assertEqual([c.split("?")[0] for c in consultas], ["repos/o/r/actions/runs", "repos/o/r/actions/runs/4242/artifacts",
                                                                "repos/o/r/actions/runs/4242/jobs"])
        self.assertIn("head_sha=" + self.antes, consultas[0])

    def test_qualquer_outro_caminho_roda_a_suite_inteira(self):
        # código, parecer de modelo (_), ameaças, aceite, arquivo que não é .md, parecer citado em teste, pedido e docs fora das classes
        self.varios("provada=false", ({"codigo.py": "a = 2\n"}, {"docs/outro.md": "x\n"}, {CI_YML: "x\n"},
                                      {"docs/security/_modelo.md": "m\n"}, {"docs/reviews/_modelo.md": "m\n"},
                                      {"docs/security/ameacas/x.md": "m\n"}, {"docs/security/aceites/x.md": "m\n"},
                                      {"docs/devops/pp1-pre-push.patch": "m\n"}, {"docs/reviews/citado.md": "m\n"},
                                      {"docs/reviews/sub/x.md": "m\n"}, {"docs/pedidos/v.md": "2\n"},
                                      {"docs/reviews/b.md": "2\n", "tests/t.py": "x\n"}, {"docs/reviews/b.md": "2\n", "docs/roteiro.md": "y\n"}))

    def test_arquivo_citado_so_pelo_nome_roda_a_suite(self):
        # test_decisor monta o caminho por partes: a busca pelo nome do arquivo pega o que a busca pelo caminho inteiro perde
        self.varios("provada=false", ({"docs/security/so-no-nome.md": "m\n"},))

    def test_git_diff_que_falha_deixa_a_prova_falsa(self):
        self.assertEqual(self.provada({"docs/reviews/b.md": "2\n"}, ANTES="0" * 39 + "1"), "provada=false")
        self.setUp()
        self.assertEqual(self.provada({"codigo.py": "a = 99\n"}, HEAD_SHA="f" * 40), "provada=false")

    def test_git_diff_que_imprime_um_parecer_e_sai_com_1_deixa_a_prova_falsa(self):
        # a lista parcial que o git imprime antes de falhar não vale: só a saída de um diff completo prova "só parecer"
        git_real = shutil.which("git")
        (self.d / "bin" / "git").write_text(f'#!/bin/sh\n[ "$1" = diff ] && {{ echo docs/reviews/b.md; exit 1; }}\nexec {git_real} "$@"\n',
                                            encoding="utf-8")
        (self.d / "bin" / "git").chmod(0o755)
        self.assertEqual(self.provada({"docs/reviews/b.md": "2\n"}), "provada=false")

    def test_cada_guarda_do_envio_derruba_a_prova(self):
        for troca in ({"EVENTO": "push"}, {"BASE_REF": "homolog"}, {"ACAO": "opened"}, {"HEAD_REPO": "fork/r"}, {"ANTES": ""},
                      {"ANTES": "0" * 40}):
            with self.subTest(troca=troca):
                self.setUp()
                self.assertEqual(self.provada({"docs/reviews/b.md": "2\n"}, **troca), "provada=false")

    def test_o_run_anterior_precisa_servir(self):
        outro = {**RUN, "id": 4243}
        ruins = ({"runs": [{**RUN, "status": "in_progress"}]}, {"runs": [{**RUN, "path": ".github/workflows/x.yml"}]},
                 {"runs": [{**RUN, "head_repository": {"full_name": "fork/r"}}]}, {"runs": []}, {"runs": [RUN, outro]},
                 {"artefatos": {"artifacts": []}}, {"artefatos": {"artifacts": [{"name": "base-" + "c" * 40 + "-1", "expired": False}]}},
                 {"artefatos": {"artifacts": [{"name": f"base-{BASE}-1", "expired": True}]}},
                 {"jobs": JOBS[1:]}, {"jobs": JOBS[:5]}, {"jobs": JOBS[:5] + [{**JOBS[5], "conclusion": "failure"}]},
                 {"jobs": [JOBS[0]] * 6}, {"jobs": [{**j, "name": j["name"].replace("3.12", "3.14")} for j in JOBS]},
                 {"jobs": [{**j, "name": j["name"].replace("3.12", "3.14")} for j in JOBS[:5]] + JOBS[5:]},
                 {"jobs": JOBS[:5] + [{**JOBS[5], "name": JOBS[5]["name"].replace("3.12", "3.14")}]})
        for troca in ruins:
            with self.subTest(troca=list(troca)):
                self.setUp()
                self.api(**troca)
                self.assertEqual(self.provada({"docs/reviews/b.md": "2\n"}), "provada=false")

    def test_o_run_mais_novo_vale_e_a_resposta_estranha_nao(self):
        self.api(runs=[{**RUN, "id": 7}, RUN])  # o fake só atende o 4242: ele é o último
        self.assertEqual(self.provada({"docs/reviews/b.md": "2\n"}), "provada=true")
        for lixo in ("não é json", "[]", '{"workflow_runs": null}'):
            with self.subTest(lixo=lixo):
                self.setUp()
                (self.d / "runs.json").write_text(lixo, encoding="utf-8")
                self.assertEqual(self.provada({"docs/reviews/b.md": "2\n"}), "provada=false")

    def test_prova_ja_dada_pelo_script_nao_consulta_o_envio_anterior(self):
        self.escrever({"scripts/arvore-testada.py": "import sys\nsys.exit(0)\n"})
        self.antes = self.commitar()
        self.assertEqual(self.provada({"docs/reviews/b.md": "2\n"}), "provada=true")
        self.assertFalse((self.d / "gh.log").exists())  # a API nem foi chamada

    def test_o_envio_grava_a_base_que_testou(self):
        passo = CI.split("      - name: Grava a base testada", 1)[1].split("\n  partes-doze:", 1)[0]
        self.assertIn("name: base-${{ github.event.pull_request.base.sha }}-${{ github.run_attempt }}", passo)
        self.assertIn("if: github.event_name == 'pull_request'", passo)

    def test_pulados_roda_os_testes_que_leem_docs_quando_a_suite_e_reaproveitada(self):
        pulados = CI.split("  pulados-doze:\n", 1)[1].split("\n  bateria-python-tres-quatorze:", 1)[0]
        passo = pulados.split("      - name: Testes que leem docs", 1)[1].split("      - name:", 1)[0]
        self.assertIn("if: needs.arvore.outputs.provada == 'true' && github.event_name == 'pull_request' && github.base_ref == 'develop'", passo)
        self.assertIn("tests.test_forge.Neutralidade", passo)


CATRACA = (RAIZ / ".github" / "workflows" / "catraca.yml").read_text(encoding="utf-8")
# PARECERES-ESPERA-AMARELA (v048 E14.620): o gh falso devolve o último status do contexto (GET) e anota cada POST
GH_STATUS = ('#!/bin/sh\ncase "$*" in\n  *"commits/"*) [ "$LEITURA" = falha ] && exit 1; echo "$ATUAL" ;;\n'
             '  *"statuses/"*) echo "$*" >> "$FALSO_LOG" ;;\n  *) exit 1 ;;\nesac\n')


def job_espera(texto):
    """O texto do job `espera-amarela` (se não existe, a asserção de quem chama reprova)."""
    return texto.split("\n  espera-amarela:\n", 1)[1] if "\n  espera-amarela:\n" in texto else ""


class EsperaEmAndamentoNaoVerde(unittest.TestCase):
    """A espera de parecer ou de rótulo não pode aparecer verde na lista: o job grava um status pending (amarelo) com o nome da
    espera; sem espera e com o pending antigo no head, grava success sobre ele; sem os dois, não grava nada; API fora, vermelho."""

    CASOS = {"ci.yml": (CI, "bateria (espera parecer)", "[agregador]", "needs.agregador.outputs.espera"),
             "catraca.yml": (CATRACA, "catraca (espera rótulo)", "[conferencia, catraca]", "needs.conferencia.outputs.espera")}

    def roda(self, texto, espera, atual, leitura="ok"):
        job = job_espera(texto)
        self.assertTrue(job, "sem o job espera-amarela")
        corpo = job.split("        run: |\n", 1)[1]
        run = "\n".join(l[10:] for l in corpo.splitlines() if l.startswith("          ") or not l.strip()) + "\n"
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            (pasta / "gh").write_text(GH_STATUS, encoding="utf-8")
            (pasta / "gh").chmod(0o755)
            env = {"PATH": f"{pasta}:/usr/bin:/bin", "REPO": "o/r", "HEAD_SHA": "a" * 40, "CONTEXTO": "ctx", "ESPERA": espera,
                   "ATUAL": atual, "LEITURA": leitura, "FALSO_LOG": str(pasta / "posts")}
            r = subprocess.run(["bash", "--noprofile", "--norc", "-e", "-c", run], env=env, capture_output=True, text=True, timeout=30)
            posts = (pasta / "posts").read_text(encoding="utf-8").splitlines() if (pasta / "posts").exists() else []
            return r.returncode, posts

    def test_espera_grava_pending_e_o_fim_da_espera_grava_success(self):
        for arquivo, (texto, _, _, _) in self.CASOS.items():
            with self.subTest(arquivo):
                for atual in ("nenhum", "pending", "success"):
                    rc, posts = self.roda(texto, " (espera)", atual)
                    self.assertEqual((rc, len(posts)), (0, 1), (atual, posts))
                    self.assertIn("state=pending", posts[0])
                    self.assertIn("statuses/" + "a" * 40, posts[0])
                    self.assertIn("context=ctx", posts[0])
                rc, posts = self.roda(texto, "", "pending")
                self.assertEqual((rc, len(posts)), (0, 1))
                self.assertIn("state=success", posts[0])
                for atual in ("nenhum", "success", "failure"):  # sem espera e sem pending antigo: nada a gravar
                    self.assertEqual(self.roda(texto, "", atual), (0, []))

    def test_api_que_nao_le_o_status_e_vermelho_e_nao_grava(self):
        for arquivo, (texto, _, _, _) in self.CASOS.items():
            with self.subTest(arquivo):
                self.assertEqual(self.roda(texto, " (espera)", "pending", leitura="falha"), (1, []))

    def test_o_job_so_roda_em_pr_depois_do_agregador_e_so_tem_statuses_write(self):
        for arquivo, (texto, contexto, needs, saida) in self.CASOS.items():
            with self.subTest(arquivo):
                job = job_espera(texto)  # o último job do arquivo
                self.assertTrue(job, "sem o job espera-amarela")
                self.assertIn(f"    needs: {needs}\n", job)
                self.assertIn("    if: github.event_name == 'pull_request'\n", job)
                self.assertIn("    permissions:\n      statuses: write\n    runs-on:", job)
                self.assertIn(f"          CONTEXTO: {contexto}\n", job)
                self.assertIn("          ESPERA: ${{ " + saida + " }}\n", job)
                self.assertNotIn("continue-on-error", job)
        self.assertIn("    outputs:\n      espera: ${{ needs.pareceres.outputs.espera }}\n", CI)  # o agregador repassa a saída


if __name__ == "__main__":
    unittest.main()
