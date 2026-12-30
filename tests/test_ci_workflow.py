"""CI-SEM-REPETIR (v048 E14.373): o passo `arvore` do ci.yml reaproveita a suíte verde do envio anterior do PR só quando todo caminho
mudado é parecer, o run anterior gravou a base testada e tem as 11 jobs da suíte verdes. O `run` do passo é extraído do ci.yml e executado de
verdade num repositório descartável, com um `gh` falso que confere a consulta e devolve o JSON que a API devolveria (os filtros são de
scripts/ci-reaproveita.py); qualquer guarda faltando roda a suíte inteira."""
import hashlib
import importlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_manutencao  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from trocar_texto import trocar  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
CI = (RAIZ / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
NOME_DO_PASSO = "      - name: Árvore já provada na develop (SP4; sem prova, a suíte roda inteira)\n"
BASE = "b" * 40
CI_YML = ".github/workflows/ci.yml"
RUN = {"id": 4242, "path": CI_YML, "status": "completed", "head_repository": {"full_name": "o/r"}}
ARTEFATOS = {"artifacts": [{"name": f"base-{BASE}-1", "expired": False}]}
JOBS = [{"name": f"suíte (python 3.12, parte {n}/10)", "conclusion": "success"} for n in range(1, 11)] + [
    {"name": "teto de pulados (python 3.12)", "conclusion": "success"}, {"name": "outro", "conclusion": "success"}]
VERMELHA = JOBS[:2] + [{**JOBS[2], "conclusion": "failure"}] + JOBS[3:]
# o gh falso só responde a consulta exata (head de um envio, evento, run) e devolve o JSON que a API daria; `runs.json` é do $DONO_DO_RUN,
# `runs-<sha>.json` e `jobs-5<n>.json` são das rodadas dos outros heads (`rodada`)
GH_FALSO = ('#!/bin/sh\necho "$2" >> "$FALSO_LOG"\ncase "$2" in\n'
            '  "repos/$REPO/actions/runs?head_sha=$DONO_DO_RUN&event=pull_request&per_page=100") cat "$FALSO_DIR/runs.json" ;;\n'
            '  "repos/$REPO/actions/runs?head_sha="*"&event=pull_request&per_page=100") s=${2#*head_sha=}; s=${s%%&*}\n'
            '    if [ -f "$FALSO_DIR/runs-$s.json" ]; then cat "$FALSO_DIR/runs-$s.json"; else echo \'{"workflow_runs": []}\'; fi ;;\n'
            '  "repos/$REPO/actions/runs/4242") [ "$3 $4" = "--jq .status" ] && cat "$FALSO_DIR/status" ;;\n'
            '  "repos/$REPO/actions/runs/4242/artifacts?per_page=100"|"repos/$REPO/actions/runs//artifacts?per_page=100") cat "$FALSO_DIR/artefatos.json" ;;\n'
            '  "repos/$REPO/actions/runs/4242/jobs?per_page=100"|"repos/$REPO/actions/runs//jobs?per_page=100") cat "$FALSO_DIR/jobs.json" ;;\n'
            '  "repos/$REPO/actions/runs/5"*"/jobs?per_page=100") s=${2#*runs/}; cat "$FALSO_DIR/jobs-${s%%/*}.json" ;;\n'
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
        (self.d / "status").write_text("completed\n", encoding="utf-8")
        self.sono("exit 1")  # quem não espera não dorme: o sleep que ninguém pediu derruba o passo
        (self.repo / "scripts").mkdir(parents=True)
        shutil.copy(RAIZ / "scripts" / "ci-reaproveita.py", self.repo / "scripts" / "ci-reaproveita.py")
        self.git("init", "-q", "-b", "x")
        self.escrever({"scripts/arvore-testada.py": "import sys\nsys.exit(1)\n", "codigo.py": "a = 1\n", "docs/reviews/a.md": "1\n",
                       "tests/leitor.py": "LE = 'docs/reviews/citado.md'\n",
                       "tests/partes.py": "P = ('docs/security', 'so-no-nome.md')\n"})
        self.base = self.commitar()  # a ponta da develop: o passo monta o merge de teste de cada head sobre ela
        self.escrever({"codigo.py": "a = 1\nb = 1\n"})
        self.antes = self.commitar()
        self.api(runs=[RUN], artefatos=ARTEFATOS, jobs=JOBS)

    def rodada(self, sha, numero, jobs):
        """Dá ao head `sha` a rodada `numero` (5x) com esses `jobs`; None deixa os jobs ilegíveis."""
        (self.d / f"runs-{sha}.json").write_text(json.dumps({"workflow_runs": [{**RUN, "id": numero}]}), encoding="utf-8")
        if jobs is not None:
            (self.d / f"jobs-{numero}.json").write_text(json.dumps({"jobs": jobs}), encoding="utf-8")

    def parecer(self, nome="docs/qa/p1.md"):
        """Mais um envio só de parecer, que passa a ser o anterior; devolve o head do que veio antes dele."""
        velho = self.antes
        self.escrever({nome: "1\n"})
        self.antes = self.commitar()
        return velho

    def develop_ganha(self, arquivos):
        """A ponta da develop ganha um commit, sem mexer na branch do PR."""
        self.git("checkout", "-q", "-B", "develop", self.base)
        self.escrever(arquivos)
        self.base = self.commitar()
        self.git("checkout", "-q", "x")
        self.api(artefatos=ARTEFATOS)

    def api(self, runs=None, artefatos=None, jobs=None):
        dados = {"runs": runs and {"workflow_runs": runs}, "artefatos": artefatos, "jobs": jobs and {"jobs": jobs}}
        if runs == []:
            dados["runs"] = {"workflow_runs": []}
        for nome, valor in dados.items():
            if valor is not None:
                (self.d / f"{nome}.json").write_text(re.sub(BASE, self.base, json.dumps(valor)), encoding="utf-8")

    def sono(self, corpo):
        """`sleep` falso: não dorme, conta a volta em `voltas` e roda `corpo` (o que muda na API enquanto o passo espera)."""
        (self.d / "bin" / "sleep").write_text(f'#!/bin/sh\necho "$1" >> "$FALSO_DIR/voltas"\n{corpo}\n', encoding="utf-8")
        (self.d / "bin" / "sleep").chmod(0o755)

    def voltas(self):
        return (self.d / "voltas").read_text(encoding="utf-8").splitlines() if (self.d / "voltas").exists() else []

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
               "BASE_REF": "develop", "HEAD_REPO": "o/r", "HEAD_SHA": cabeca, "BASE_SHA": self.base, "ANTES": self.antes,
               "ACAO": "synchronize", "FALSO_DIR": str(self.d), "FALSO_LOG": str(self.d / "gh.log"), "GH_TOKEN": "x",
               "DONO_DO_RUN": self.antes}
        env.update(troca)
        r = subprocess.run(["bash", "-e", "-c", run_do_passo()], cwd=self.repo, env=env, capture_output=True, text=True, timeout=60)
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
                                                                "repos/o/r/actions/runs/4242", "repos/o/r/actions/runs/4242/jobs"])
        self.assertIn("head_sha=" + self.antes, consultas[0])

    def test_rodada_em_curso_com_a_suite_ja_verde_vale_sem_esperar(self):
        # E900.1132: a suíte acabou verde e o run só segue aberto pelo agregador na fila (53 das 73 repetições medidas)
        self.api(runs=[{**RUN, "status": "in_progress"}])
        (self.d / "status").write_text("in_progress\n", encoding="utf-8")
        self.assertEqual(self.provada({"docs/reviews/b.md": "2\n"}), "provada=true")
        self.assertEqual(self.voltas(), [])

    def em_curso(self, fim):
        """O run anterior ainda roda (parte 10 sem fim); na 2.ª volta da espera, a API passa a responder `fim` (status, jobs)."""
        (self.d / "status").write_text("in_progress\n", encoding="utf-8")
        self.api(jobs=JOBS[:9] + [{**JOBS[9], "conclusion": None}])
        (self.d / "fim.json").write_text(json.dumps({"jobs": fim[1]}), encoding="utf-8")
        self.sono(f'[ "$(wc -l < "$FALSO_DIR/voltas")" -lt 2 ] || {{ echo {fim[0]} > "$FALSO_DIR/status"; cp "$FALSO_DIR/fim.json" "$FALSO_DIR/jobs.json"; }}')
        return self.provada({"docs/reviews/b.md": "2\n"})

    def test_rodada_em_curso_e_esperada_e_so_o_verde_dela_vale(self):
        self.assertEqual(self.em_curso(("in_progress", JOBS)), "provada=true")
        self.assertEqual(self.voltas(), ["60", "60"])
        for nome, fim in {"parte vermelha": ("completed", JOBS[:9] + [{**JOBS[9], "conclusion": "failure"}] + JOBS[10:]),
                          "cancelada": ("completed", JOBS[:9] + [{**JOBS[9], "conclusion": "cancelled"}])}.items():
            with self.subTest(nome):
                self.setUp()
                self.assertEqual(self.em_curso(fim), "provada=false")
                self.assertEqual(self.voltas(), ["60", "60"])

    def test_a_espera_tem_prazo_e_estado_ilegivel_nao_espera(self):
        (self.d / "status").write_text("in_progress\n", encoding="utf-8")
        self.api(jobs=JOBS[:9])
        with self.subTest("prazo"):  # com o prazo zerado o passo sai na primeira volta, sem dormir (o sleep do setUp derruba o passo)
            corpo = trocar(run_do_passo(), "SECONDS + 1200", "SECONDS + 0")
            with mock.patch(f"{__name__}.run_do_passo", return_value=corpo):
                self.assertEqual(self.provada({"docs/reviews/b.md": "2\n"}), "provada=false")
            self.assertEqual(self.voltas(), [])
        with self.subTest("estado ilegível"):
            (self.d / "status").write_text("", encoding="utf-8")
            self.assertEqual(self.provada({"docs/reviews/c.md": "2\n"}), "provada=false")
            self.assertEqual(self.voltas(), [])
        self.assertIn("    timeout-minutes: 25\n", CI.split("\n  arvore:\n", 1)[1].split("    steps:\n", 1)[0])  # o prazo cabe no job

    def test_pareceres_em_sequencia_usam_a_rodada_do_codigo(self):
        # três pareceres seguidos: o último acha a rodada do código, sem depender das rodadas dos pareceres do meio
        codigo = self.antes
        for n in "12":
            self.escrever({f"docs/qa/p{n}.md": "1\n"})
            self.antes = self.commitar()
        self.assertEqual(self.provada({"docs/reviews/b.md": "2\n"}, DONO_DO_RUN=codigo), "provada=true")
        self.assertIn("head_sha=" + codigo, (self.d / "gh.log").read_text(encoding="utf-8").splitlines()[0])  # a do código, antes das outras

    def test_codigo_entre_a_rodada_verde_e_o_parecer_roda_a_suite(self):
        verde = self.antes
        self.escrever({"codigo.py": "a = 2\n"})
        self.antes = self.commitar()
        self.assertEqual(self.provada({"docs/reviews/b.md": "2\n"}, DONO_DO_RUN=verde), "provada=false")

    def test_rodada_reprovada_depois_da_prova_roda_a_suite(self):
        # S1 do review: código verde, parecer 1 com a parte 3 em falha, parecer 2; o verde antigo não vale por cima do vermelho mais novo
        def fim(conclusao):
            return JOBS[:2] + [{**JOBS[2], "conclusion": conclusao}] + JOBS[3:]
        casos = {"falha": (VERMELHA, "false"), "cancelada": (fim("cancelled"), "false"), "prazo": (fim("timed_out"), "false"),
                 "jobs ilegíveis": (None, "false"), "verde": (JOBS, "true"), "sem resultado ainda": (fim(None), "true"),
                 "suíte pulada": (fim("skipped"), "true"), "falha fora da suíte": (JOBS[:11] + [{**JOBS[11], "conclusion": "failure"}], "true")}
        for nome, (jobs, esperado) in casos.items():
            with self.subTest(nome):
                self.setUp()
                codigo = self.parecer()
                self.rodada(self.antes, 51, jobs)
                self.assertEqual(self.provada({"docs/reviews/b.md": "2\n"}, DONO_DO_RUN=codigo), "provada=" + esperado)

    def test_resposta_de_erro_ou_cortada_depois_da_prova_conta_como_reprovada(self):
        erro = {"message": "Not Found"}
        for nome, (runs, jobs) in {"erro nos runs": (erro, {"jobs": JOBS}), "erro nos jobs": (None, erro),
                                   "runs cortados": ({"workflow_runs": [], "total_count": 1}, {"jobs": JOBS}),
                                   "jobs cortados": (None, {"jobs": JOBS, "total_count": len(JOBS) + 1})}.items():
            with self.subTest(nome):
                self.setUp()
                codigo = self.parecer()
                self.rodada(self.antes, 51, JOBS)
                (self.d / "jobs-51.json").write_text(json.dumps(jobs), encoding="utf-8")
                if runs:
                    (self.d / f"runs-{self.antes}.json").write_text(json.dumps(runs), encoding="utf-8")
                self.assertEqual(self.provada({"docs/reviews/b.md": "2\n"}, DONO_DO_RUN=codigo), "provada=false")

    def test_vermelho_de_antes_da_prova_nao_conta(self):
        # o código ficou vermelho e a rodada do parecer seguinte, do mesmo conteúdo, verde: vale a mais nova
        codigo = self.parecer()
        self.rodada(codigo, 51, VERMELHA)
        self.assertEqual(self.provada({"docs/reviews/b.md": "2\n"}), "provada=true")

    def test_parte_reprovada_em_rodada_aberta_encerra_a_espera(self):
        (self.d / "status").write_text("in_progress\n", encoding="utf-8")
        self.api(jobs=VERMELHA)
        self.assertEqual(self.provada({"docs/reviews/b.md": "2\n"}), "provada=false")
        self.assertEqual(self.voltas(), [])

    def test_merge_de_teste_diferente_do_testado_roda_a_suite(self):
        # S2 e S3 do review e S1 da segurança: o `merge -s ours` da develop deixa os heads iguais e muda o conteúdo que a suíte testa
        for nome, (rodada_do_merge, envio_junto) in {"S2, rodada do merge vermelha": (VERMELHA, False), "sem rodada do merge": (None, False),
                                                     "S3, merge e parecer no mesmo envio": (None, True)}.items():
            with self.subTest(nome):
                self.setUp()
                self.develop_ganha({"lib.py": "valor = 1\n"})
                codigo = self.antes
                self.git("merge", "-q", "-s", "ours", "-m", "traz a develop", "develop")
                junta = self.git("rev-parse", "HEAD")
                self.assertEqual(self.git("diff", "--name-only", codigo, junta), "")
                if rodada_do_merge:
                    self.rodada(junta, 51, rodada_do_merge)
                self.assertEqual(self.provada({"docs/reviews/b.md": "2\n"}, DONO_DO_RUN=codigo, ANTES=codigo if envio_junto else junta), "provada=false")

    def test_develop_trazida_sem_mudar_o_merge_de_teste_reaproveita(self):
        # os heads diferem no arquivo da develop, mas a suíte já testou esta mesma mistura; a rodada do commit da develop não é do PR
        self.develop_ganha({"lib.py": "valor = 1\n"})
        self.rodada(self.base, 51, VERMELHA)
        codigo = self.antes
        self.git("merge", "-q", "-m", "traz a develop", "develop")
        self.assertEqual(self.provada({"docs/reviews/b.md": "2\n"}, DONO_DO_RUN=codigo, ANTES=self.git("rev-parse", "HEAD")), "provada=true")

    def test_merge_de_teste_com_conflito_ou_erro_roda_a_suite(self):
        with self.subTest("conflito nos dois heads"):  # o git imprime uma árvore com as marcas e sai com 1
            self.develop_ganha({"codigo.py": "a = 1\nb = 2\n"})
            self.assertEqual(self.provada({"docs/reviews/b.md": "2\n"}), "provada=false")
        git_real = shutil.which("git")
        for nome in ("anterior", "deste envio"):
            with self.subTest(nome):
                self.setUp()
                alvo = '= "$ANTES"' if nome == "anterior" else '= "$HEAD_SHA"'
                (self.d / "bin" / "git").write_text(f'#!/bin/sh\n{git_real} "$@" || exit\n[ "$1" != merge-tree ] || ! [ "$4" {alvo} ]\n', encoding="utf-8")
                (self.d / "bin" / "git").chmod(0o755)
                self.assertEqual(self.provada({"docs/reviews/b.md": "2\n"}), "provada=false")

    def test_lista_de_heads_que_falha_depois_da_prova_roda_a_suite(self):
        git_real = shutil.which("git")
        (self.d / "bin" / "git").write_text(f'#!/bin/sh\n[ "$1 $2" = "rev-list $ANTES" ] && exit 1\nexec {git_real} "$@"\n', encoding="utf-8")
        (self.d / "bin" / "git").chmod(0o755)
        self.assertEqual(self.provada({"docs/reviews/b.md": "2\n"}), "provada=false")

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
        ruins = ({"runs": [{**RUN, "path": ".github/workflows/x.yml"}]},
                 {"runs": [{**RUN, "head_repository": {"full_name": "fork/r"}}]}, {"runs": []}, {"runs": [RUN, outro]},
                 {"artefatos": {"artifacts": []}}, {"artefatos": {"artifacts": [{"name": "base-" + "c" * 40 + "-1", "expired": False}]}},
                 {"artefatos": {"artifacts": [{"name": f"base-{BASE}-1", "expired": True}]}},
                 {"jobs": JOBS[1:]}, {"jobs": JOBS[:10]}, {"jobs": [{**j, "name": j["name"].replace("3.12", "3.14")} for j in JOBS]},
                 {"jobs": [{**j, "name": trocar(j["name"], "3.12", "3.14")} for j in JOBS[:5]] + JOBS[5:]},
                 # 10 dos 11 jobs da suíte servem; o 11.º falhou, é repetido ou é o teto do 3.14: contado, daria 11
                 {"jobs": JOBS[:10] + [{**JOBS[10], "conclusion": "failure"}]}, {"jobs": JOBS[:10] + [JOBS[0]]},
                 {"jobs": JOBS[:10] + [{**JOBS[10], "name": trocar(JOBS[10]["name"], "3.12", "3.14")}]})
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
        self.assertIn("name: base-${{ steps.testada.outputs.base }}-${{ github.run_attempt }}", passo)
        self.assertIn("if: github.event_name == 'pull_request'", passo)

    def test_a_base_e_a_do_merge_de_teste_e_nao_a_do_evento(self):
        # E900.1132: a base do evento fica velha quando a develop anda (10 de 28 reaproveitamentos medidos valeram sobre outra develop)
        arvore = CI.split("\n  arvore:\n", 1)[1].split("\n  partes-doze:", 1)[0]
        self.assertNotIn("github.event.pull_request.base.sha", arvore)
        self.assertEqual(arvore.count("BASE_SHA: ${{ steps.testada.outputs.base }}\n"), 2)
        base = self.antes
        self.git("checkout", "-qb", "pr")
        self.escrever({"codigo.py": "a = 3\n"})
        self.commitar()
        self.git("checkout", "-q", "x")
        self.escrever({"outro.py": "b = 1\n"})
        ponta = self.commitar()
        self.git("merge", "-q", "--no-ff", "-m", "merge de teste", "pr")
        corpo = arvore.split("        id: testada\n", 1)[1].split("        run: |\n", 1)[1].split("      - uses:", 1)[0]
        saida = self.d / "saida"
        subprocess.run(["bash", "-e", "-c", textwrap.dedent(corpo)], cwd=self.repo, env={**self.env, "GITHUB_OUTPUT": str(saida)}, check=True)
        self.assertNotEqual(ponta, base)
        self.assertEqual(saida.read_text(encoding="utf-8").splitlines(), ["testada=" + self.git("rev-parse", "HEAD^{tree}"), "base=" + ponta])

    def test_pulados_roda_os_testes_que_leem_docs_quando_a_suite_e_reaproveitada(self):
        pulados = CI.split("  pulados-doze:\n", 1)[1].split("\n  bateria-python-tres-quatorze:", 1)[0]
        passo = pulados.split("      - name: Testes que leem docs", 1)[1].split("      - name:", 1)[0]
        self.assertIn("if: needs.arvore.outputs.provada == 'true' && github.event_name == 'pull_request' && github.base_ref == 'develop'", passo)
        self.assertIn("tests.test_forge.Neutralidade", passo)


class CatracaNoReadyForReview(unittest.TestCase):
    """P5 (C2 do plano do G2): a catraca roda quando o PR sai do rascunho; o CI pesado não."""

    @staticmethod
    def tipos(texto):
        linha = texto.split("  pull_request:\n", 1)[1].split("\n", 1)[0].strip()
        return linha[linha.index("[") + 1:linha.index("]")].replace(" ", "").split(",")

    def test_p5_catraca_roda_no_ready_for_review(self):
        catraca = (RAIZ / ".github" / "workflows" / "catraca.yml").read_text(encoding="utf-8")
        self.assertIn("ready_for_review", self.tipos(catraca))

    def test_p5_ci_nao_roda_no_ready_for_review(self):
        self.assertNotIn("ready_for_review", self.tipos(CI))


WF = RAIZ / ".github" / "workflows"
AGREGADOR = {"ci.yml": "bateria", "catraca.yml": "catraca"}  # os exigidos do ruleset que o agregador carrega (o terceiro é o 3.14)


def ler_wf(nome):
    """O workflow pelo nome (sem `WF / nome`: o mapa do forge-testes leria a pasta toda e mandaria a suíte inteira)."""
    return Path(os.path.join(WF, nome)).read_text(encoding="utf-8")


def sufixo_da_espera(texto):
    achados = re.findall(r'echo "espera=([^"]*)" >> ', texto)
    assert len(achados) == 1, achados
    return achados[0]


class EsperaAmarelaSemNomeIgual(unittest.TestCase):
    """ESPERA-AMARELA-RECOMENDADOS (v049 E1.83): o agregador em espera tem nome diferente do status pendente do espera.yml, e o que o
    ruleset exige segue com o nome de hoje; o gatilho do pending no espera.yml é o nome do job, então os dois andam juntos."""

    espera = (WF / "espera.yml").read_text(encoding="utf-8")

    def test_agregador_em_espera_nunca_tem_o_nome_do_status_pendente(self):
        contextos = re.findall(r'CONTEXTO="([^"]*)"', self.espera)
        self.assertEqual(len(contextos), 2, contextos)
        for arquivo, check in AGREGADOR.items():
            with self.subTest(arquivo):
                nome = check + sufixo_da_espera(ler_wf(arquivo))
                self.assertNotIn(nome, contextos, "dois checks de mesmo nome (pendente e verde) enganam quem lê o PR")
                self.assertNotEqual(nome, check)

    def test_o_pending_so_nasce_do_job_com_o_nome_que_o_agregador_recebe(self):
        """Se os dois nomes divergissem o pending sumiria (o exigido ficaria ausente e barrando, sem o amarelo)."""
        jobs = re.findall(r'\bjob="([^"]*)"', self.espera)
        esperados = [check + sufixo_da_espera(ler_wf(arq)) for arq, check in AGREGADOR.items()]
        self.assertEqual(jobs, esperados)
        self.assertIn('grep -qxF "$job"; then\n            novo=pending', self.espera)

    def test_exigidos_do_ruleset_seguem_com_o_nome_de_hoje(self):
        ci = (WF / "ci.yml").read_text(encoding="utf-8")
        cat = (WF / "catraca.yml").read_text(encoding="utf-8")
        for texto, check in ((ci, "bateria"), (cat, "catraca")):  # sem sufixo o nome renderizado é exatamente o exigido
            padrao = rf"(?m)^    name: {check}\$\{{\{{ .*&& needs\.[\w-]+\.outputs\.espera \|\| '' \}}\}}$"
            self.assertEqual(len(re.findall(padrao, texto)), 1)
        self.assertIn("\n    name: bateria (python 3.14)\n", ci)
        self.assertIn("\n  agregador:\n    name: bateria${{", ci)
        self.assertIn("\n  catraca:\n    name: catraca${{", cat)

    def test_nenhum_job_estatico_imita_o_exigido_nem_o_status_pendente(self):
        proibidos = {"bateria", "catraca", "bateria (espera parecer)", "catraca (espera rótulo)"}
        for arq in sorted(f for f in os.listdir(WF) if f.endswith(".yml")):
            for nome in re.findall(r"(?m)^    name: (.+?)\s*$", ler_wf(arq)):
                self.assertNotIn(nome, proibidos, f"{arq}: job com o nome {nome!r}")


def run_de(nome_do_passo):
    """O `run` do passo `nome_do_passo` do job `pareceres`, tirado do ci.yml sem a indentação do YAML."""
    job = CI.split("\n  pareceres:\n", 1)[1].split("\n  verificacoes:\n", 1)[0]
    corpo = job.split(f"      - name: {nome_do_passo}", 1)[1].split("        run: |\n", 1)[1]
    linhas = []
    for linha in corpo.splitlines():
        if linha.strip() and not linha.startswith("          "):
            break
        linhas.append(linha[10:])
    return "\n".join(linhas) + "\n"


PASSO_PUBLICACOES = "Publicações do PR para a conferência de autoria"
PASSO_PARECERES = "Parecer de review (e de QA para a homolog)"
# -S -I encurta a partida do python: os casos de PR grande chamam este gh centenas de vezes
GH_DO_MUNDO = ('#!/usr/bin/env -S python3 -S -I\nimport json, os, sys\nc = sys.argv[2]\nopen(os.environ["MUNDO_LOG"], "a").write(c + "\\n")\n'
               'caminho, _, q = c.partition("?")\npagina = int(q.split("&page=")[1])\nmundo = json.load(open(os.environ["MUNDO"]))\n'
               'if caminho not in mundo or mundo[caminho] == "erro":\n    sys.stderr.write("api: " + c + "\\n")\n    sys.exit(1)\n'
               'paginas = mundo[caminho]\nprint(json.dumps(paginas[pagina - 1] if pagina <= len(paginas) else []))\n')
# teto contra passo travado, não meta de tempo: o caso mais lento mediu 41 s com a máquina carregada
TETO_DO_PASSO_DE_PUBLICACOES = 180
DONA_DA_BASE, PR_N, RAMO_DO_PR = "dona", 7, "melhoria/x"
C_UM, C_HEAD = "1" * 40, "2" * 40
RAIZ_API = "repos/o/r"
CATRACA = importlib.import_module("catraca")
FP = CATRACA.forge_pareceres()


def texto_de_review(commit=C_HEAD):
    return (f"---\ntipo: review\ncontrato: 1\npedido: v1\nbranch: {RAMO_DO_PR}\ncommit: {commit}\nparecer: aprovado\n"
            f"revisor: r\ndata: 2026-12-08\n---\n# Parecer\nok\n")


def status_de(corpo, conta, ident=5, contexto="parecer-review"):
    sha = hashlib.sha256(FP.normalizar(corpo).encode()).hexdigest()
    return {"id": ident, "created_at": "2026-12-08T10:00:00Z", "context": contexto, "state": "success", "creator": {"login": conta, "id": 9},
            "description": f"aprovado · sha256 {sha} · 0 bloqueantes · 0 recomendados", "node_id": "x",
            "target_url": f"https://github.com/{DONA_DA_BASE}/forge/pull/{PR_N}#issuecomment-{ident}"}


def comentario_de(corpo, conta, ident=5):
    return {"id": ident, "html_url": f"https://github.com/{DONA_DA_BASE}/forge/pull/{PR_N}#issuecomment-{ident}", "body": corpo,
            "user": {"login": conta, "id": 9}, "reactions": {}}


class PublicacoesDoPr(unittest.TestCase):
    """v049 E1.1060 (PR-2 do desenho CATRACA-APROVADO-FORJADO-SEM-AUTORIA): o passo lê commits, statuses e comentários do PR e
    grava o JSON de entrada de conferir_publicacao. A5 (status de outra conta segue no JSON, a dona é decidida pelo script) e A8
    (leitura que falha, trunca ou sai da forma derruba o job sem deixar JSON). O `gh` é um falso que serve a API de um dicionário."""

    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.d = Path(self._t.name)
        (self.d / "bin").mkdir()
        (self.d / "bin" / "gh").write_text(GH_DO_MUNDO, encoding="utf-8")
        (self.d / "bin" / "gh").chmod(0o755)
        self.texto = texto_de_review()
        self.mundo = {f"{RAIZ_API}/pulls/{PR_N}/commits": [[{"sha": C_UM, "extra": 1}, {"sha": C_HEAD}]],
                      f"{RAIZ_API}/commits/{C_UM}/statuses": [[]], f"{RAIZ_API}/commits/{C_HEAD}/statuses": [[]],
                      f"{RAIZ_API}/issues/{PR_N}/comments": [[]]}

    def env_git(self):
        """Ambiente limpo do ponto único de git em teste (ambiente_git), com HOME e config global isolados."""
        return sem_manutencao({"PATH": os.environ["PATH"], "HOME": str(self.d), "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"})

    def rodar(self, head=C_HEAD):
        (self.d / "mundo.json").write_text(json.dumps(self.mundo), encoding="utf-8")
        env = sem_manutencao({"PATH": f"{self.d / 'bin'}:{os.environ['PATH']}", "HOME": str(self.d), "RUNNER_TEMP": str(self.d),
                              "MUNDO": str(self.d / "mundo.json"), "MUNDO_LOG": str(self.d / "gh.log"), "GH_TOKEN": "x",
                              "PR_NUMBER": str(PR_N), "BASE_REPO": "o/r", "HEAD_SHA": head})
        return subprocess.run(["bash", "-c", run_de(PASSO_PUBLICACOES)], cwd=self.d, env=env, capture_output=True, text=True,
                              timeout=TETO_DO_PASSO_DE_PUBLICACOES)

    def publicacoes(self):
        return json.loads((self.d / "publicacoes.json").read_text(encoding="utf-8"))

    def conferir(self, pub):
        return CATRACA.conferir_publicacao(FP, "review", self.texto, PR_N, RAMO_DO_PR, DONA_DA_BASE, pub)

    def publicar(self, conta):
        self.mundo[f"{RAIZ_API}/commits/{C_HEAD}/statuses"] = [[status_de(self.texto, conta), status_de(self.texto, conta, 6, "bateria")]]
        self.mundo[f"{RAIZ_API}/issues/{PR_N}/comments"] = [[comentario_de(self.texto, conta)]]

    def test_a5_status_de_outra_conta_segue_no_json_e_nao_vale(self):
        self.publicar("github-actions[bot]")
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stderr)
        pub = self.publicacoes()
        self.assertEqual([s["creator"]["login"] for s in pub["statuses"][C_HEAD]], ["github-actions[bot]"])
        self.assertEqual(self.conferir(pub), "falta")

    def test_legitimo_da_dona_vale_e_so_com_os_campos_do_contrato(self):
        self.publicar(DONA_DA_BASE)
        self.assertEqual(self.rodar().returncode, 0)
        pub = self.publicacoes()
        self.assertEqual(self.conferir(pub), "vale")
        self.assertEqual(pub["commits"], [C_UM, C_HEAD])
        self.assertEqual([s["context"] for s in pub["statuses"][C_HEAD]], ["parecer-review"])
        self.assertEqual(sorted(pub["statuses"][C_HEAD][0]), sorted(["id", "created_at", "context", "state", "description", "target_url", "creator"]))
        self.assertEqual(sorted(pub["comentarios"][0]), ["body", "html_url", "id", "user"])

    def test_contextos_do_filtro_sao_os_da_lista_fechada(self):
        lista = re.search(r'test\("\^parecer-\(([a-z|]+)\)\$"\)', run_de(PASSO_PUBLICACOES))[1].split("|")
        self.assertEqual(sorted("parecer-" + c for c in lista), sorted(FP.CONTEXTOS.values()))

    def test_a8_leitura_que_falha_derruba_sem_json(self):
        for chave in list(self.mundo):
            with self.subTest(chave=chave):
                (self.d / "publicacoes.json").write_text("{}", encoding="utf-8")  # sobra de rodada anterior não pode valer
                antes, self.mundo[chave] = self.mundo[chave], "erro"
                r = self.rodar()
                self.mundo[chave] = antes
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertFalse((self.d / "publicacoes.json").exists())
                self.assertIn("falha fechada", r.stdout)

    def test_a8_tres_paginas_cheias_sao_truncamento_e_duas_nao(self):
        cheia = [{"sha": f"{n:040x}"} for n in range(100)]
        cheia_de_comentarios = [{"id": n, "html_url": "u", "body": "b", "user": {"login": "x"}} for n in range(100)]
        for chave, pagina in ((f"{RAIZ_API}/pulls/{PR_N}/commits", cheia), (f"{RAIZ_API}/issues/{PR_N}/comments", cheia_de_comentarios)):
            with self.subTest(chave=chave):
                self.setUp()
                for c in cheia:
                    self.mundo[f"{RAIZ_API}/commits/{c['sha']}/statuses"] = [[]]
                self.mundo[chave] = [pagina, pagina, pagina]
                self.assertEqual(self.rodar().returncode, 1)
                self.assertFalse((self.d / "publicacoes.json").exists())
                self.mundo[chave] = [pagina, pagina[:1] + [{"sha": C_HEAD}] if "commits" in chave else pagina[:2]]
                self.mundo[f"{RAIZ_API}/commits/{C_HEAD}/statuses"] = [[]]
                self.assertEqual(self.rodar().returncode, 0)

    def test_a1_pr_com_300_commits_a_api_corta_em_250_e_derruba(self):
        """v049 E1.1085 (A1 da volta 3): pulls/n/commits devolve no máximo 250 (páginas de 100, 100 e 50); o PR de 300 commits chega
        sem o head, e a leitura achava a lista completa porque a terceira página vem curta. Tem de derrubar, sem JSON."""
        antigos = [f"{n:040x}" for n in range(1, 250)] + [C_HEAD]  # com o head dentro: só a guarda de tamanho pode derrubar
        self.mundo[f"{RAIZ_API}/pulls/{PR_N}/commits"] = [[{"sha": c} for c in antigos[:100]], [{"sha": c} for c in antigos[100:200]],
                                                          [{"sha": c} for c in antigos[200:]]]
        for c in antigos:
            self.mundo[f"{RAIZ_API}/commits/{c}/statuses"] = [[]]
        r = self.rodar()
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("falha fechada", r.stdout)
        self.assertFalse((self.d / "publicacoes.json").exists())

    def pr_grande(self, n, api_truncada=250):
        """v049 E1.1965: repositório de verdade em self.d, com o commit de integração do PR (HEAD^1 = base, HEAD^2 = head) e `n` commits no PR;
        a API (falsa) devolve só os `api_truncada` mais antigos, como a real. Devolve (shas do PR do mais antigo ao head, sha do head)."""
        env = self.env_git()
        g = ["git", "-c", "init.defaultBranch=main", "-c", "gc.auto=0"]
        subprocess.run(g + ["init", "-q", str(self.d)], env=env, check=True)
        fluxo = ["blob", "mark :1", "data 1", "x", "commit refs/heads/base", "mark :2", "committer a <a@a> 1 +0000", "data 1", "b",
                 "M 100644 :1 f"]
        for i in range(n):
            fluxo += ["commit refs/heads/pr", f"mark :{10 + i}", "committer a <a@a> 1 +0000", "data 1", "c", f"from :{2 if i == 0 else 9 + i}"]
        fluxo += ["commit refs/heads/integra", "mark :9999", "committer a <a@a> 1 +0000", "data 1", "m", "from :2", f"merge :{9 + n}", "done", ""]
        subprocess.run(g + ["fast-import", "--quiet", "--done"], cwd=self.d, env=env, input="\n".join(fluxo), text=True, check=True)
        git = lambda *a: subprocess.run(g + list(a), cwd=self.d, env=env, capture_output=True, text=True, check=True).stdout.strip()  # noqa: E731
        git("checkout", "-q", "integra")
        shas = git("rev-list", "--reverse", "HEAD^1..HEAD^2").split()
        self.assertEqual(len(shas), n)
        chave = f"{RAIZ_API}/pulls/{PR_N}/commits"
        lida = [{"sha": c} for c in shas[:api_truncada]]
        self.mundo[chave] = [lida[i:i + 100] for i in range(0, len(lida), 100)]
        for c in shas:
            self.mundo[f"{RAIZ_API}/commits/{c}/statuses"] = [[]]
        return shas, shas[-1]

    def test_e1965_pr_com_295_commits_le_a_lista_inteira_do_git_e_passa(self):
        shas, head = self.pr_grande(295)
        r = self.rodar(head)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr[-300:])
        pub = self.publicacoes()
        self.assertEqual(pub["commits"], shas)
        self.assertEqual(sorted(pub["statuses"]), sorted(shas))
        self.assertIn("publicações: 295 commits", r.stdout)

    def test_e1965_ataque_head_diferente_do_segundo_pai_derruba(self):
        shas, _ = self.pr_grande(295)
        r = self.rodar(shas[-2])
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("falha fechada", r.stdout)
        self.assertFalse((self.d / "publicacoes.json").exists())

    def test_e1965_ataque_sem_repositorio_git_derruba(self):
        antigos = [f"{n:040x}" for n in range(1, 250)] + [C_HEAD]
        self.mundo[f"{RAIZ_API}/pulls/{PR_N}/commits"] = [[{"sha": c} for c in antigos[i:i + 100]] for i in (0, 100, 200)]
        r = self.rodar()
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("falha fechada", r.stdout)
        self.assertFalse((self.d / "publicacoes.json").exists())

    def test_e1965_ataque_git_com_menos_commits_que_a_api_derruba(self):
        _, head = self.pr_grande(240, api_truncada=240)
        self.mundo[f"{RAIZ_API}/pulls/{PR_N}/commits"] = [[{"sha": f"{n:040x}"} for n in range(i, min(i + 100, 251))] for i in (1, 101, 201)]  # 250 na API (100, 100, 50: o que a API real devolve); o git tem 240
        r = self.rodar(head)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertFalse((self.d / "publicacoes.json").exists())

    def test_e1965_ataque_lista_do_git_acima_do_teto_derruba(self):
        _, head = self.pr_grande(1001)
        r = self.rodar(head)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("falha fechada", r.stdout)
        self.assertFalse((self.d / "publicacoes.json").exists())

    def test_e1965_ataque_git_que_falha_derruba(self):
        shas, head = self.pr_grande(295)
        subprocess.run(["git", "checkout", "-q", "--detach", shas[0]], cwd=self.d, env=self.env_git(), check=True)  # HEAD sem segundo pai
        r = self.rodar(head)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertFalse((self.d / "publicacoes.json").exists())

    def test_e1965_ataque_rev_list_que_falha_derruba_com_a_mensagem_da_lista(self):
        """O segundo pai confere, mas `git rev-list` falha: o passo cai na guarda da lista (pipefail), não só na forma da lista."""
        _, head = self.pr_grande(295)
        real = shutil.which("git", path=os.environ["PATH"])
        falso = self.d / "bin" / "git"
        falso.write_text(f'#!/bin/sh\n[ "$1" = rev-list ] && exit 1\nexec {real} "$@"\n', encoding="utf-8")
        falso.chmod(0o755)
        r = self.rodar(head)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("lista de commits do git ilegível", r.stdout)
        self.assertFalse((self.d / "publicacoes.json").exists())

    def test_a1_lista_sem_o_head_derruba_mesmo_com_poucos_commits(self):
        self.mundo[f"{RAIZ_API}/pulls/{PR_N}/commits"] = [[{"sha": C_UM}]]
        r = self.rodar()
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("falha fechada", r.stdout)
        self.assertFalse((self.d / "publicacoes.json").exists())

    def test_a1_com_249_commits_e_o_head_na_lista_passa(self):
        antigos = [f"{n:040x}" for n in range(1, 249)] + [C_HEAD]
        self.mundo[f"{RAIZ_API}/pulls/{PR_N}/commits"] = [[{"sha": c} for c in antigos[:100]], [{"sha": c} for c in antigos[100:200]],
                                                          [{"sha": c} for c in antigos[200:]]]
        for c in antigos:
            self.mundo[f"{RAIZ_API}/commits/{c}/statuses"] = [[]]
        self.assertEqual(self.rodar().returncode, 0)

    def test_a8_commit_fora_da_forma_nao_vira_caminho_da_api(self):
        self.mundo[f"{RAIZ_API}/pulls/{PR_N}/commits"] = [[{"sha": "../x"}]]
        self.assertEqual(self.rodar().returncode, 1)
        self.assertFalse((self.d / "publicacoes.json").exists())
        self.assertNotIn("../x", (self.d / "gh.log").read_text(encoding="utf-8"))

    def test_a8_resposta_que_nao_e_lista_derruba(self):
        self.mundo[f"{RAIZ_API}/issues/{PR_N}/comments"] = [{"message": "Not Found"}]
        self.assertEqual(self.rodar().returncode, 1)
        self.assertFalse((self.d / "publicacoes.json").exists())

    def test_a1_comentarios_grandes_nao_estouram_o_argv(self):
        """v049 E1.1067 A1: três comentários de 60 mil caracteres (limite do GitHub: 65536) passam; o JSON não pode ir pelo argv do jq."""
        self.publicar(DONA_DA_BASE)
        chave = f"{RAIZ_API}/issues/{PR_N}/comments"
        self.mundo[chave] = [self.mundo[chave][0] + [comentario_de("x" * 60000, "outra", n) for n in (10, 11, 12)]]
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr[-300:])
        pub = self.publicacoes()
        self.assertEqual([len(c["body"]) for c in pub["comentarios"][1:]], [60000] * 3)
        self.assertEqual(self.conferir(pub), "vale")

    def test_a7_pagina_que_e_objeto_de_objetos_derruba(self):
        """A7: a forma "é lista" é conferida na página (jq -e type == array), não só pelo filtro errar em `.[]`."""
        self.mundo[f"{RAIZ_API}/issues/{PR_N}/comments"] = [{"a": {"id": 1}, "b": {"id": 2}}]
        self.assertEqual(self.rodar().returncode, 1)
        self.assertFalse((self.d / "publicacoes.json").exists())

    def test_a6_mede_commits_e_tempo_no_log(self):
        """A6 (medir): o log diz quantos commits e quantos segundos; as 3 páginas cheias (300 commits) são o teto da leitura (falha fechada)."""
        self.publicar(DONA_DA_BASE)
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertRegex(r.stdout, r"publicações: 2 commits, \d+s")

    def test_job_so_le_com_as_permissoes_de_leitura(self):
        job = CI.split("\n  pareceres:\n", 1)[1].split("\n  verificacoes:\n", 1)[0]
        bloco = job.split("    permissions:\n", 1)[1].split("    outputs:\n", 1)[0]
        self.assertEqual(sorted(bloco.split()), sorted("contents: read checks: read statuses: read issues: read pull-requests: read".split()))
        self.assertIn("env -u TOKEN_DE_LEITURA python3", job)


class PassaPublicacoesSoSeOScriptDeclara(unittest.TestCase):
    """O passo do script da base só passa `--publicacoes` quando o `--help` dele a declara (até o PR-4 a base não a tem)."""

    def rodar(self, declara):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            repo = d / "repo"
            (repo / "tests").mkdir(parents=True)
            falso = ("import sys\nif '--help' in sys.argv:\n    print('usage: catraca" + (" [--publicacoes P]" if declara else "") + "')\n"
                     "else:\n    open(sys.argv[0] + '.args', 'w').write(' '.join(sys.argv[1:]))\n")
            (repo / "tests" / "catraca.py").write_text(falso, encoding="utf-8")
            env = sem_manutencao({"PATH": os.environ["PATH"], "HOME": t, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
                                  "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t",
                                  "RUNNER_TEMP": str(d / "tmp"), "GITHUB_OUTPUT": str(d / "out"), "TOKEN_DE_LEITURA": "x", "HEAD_REF": "x",
                                  "BASE_REF": "develop", "HEAD_REPO": "o/r", "BASE_REPO": "o/r", "PR_AUTOR": "a"})
            (d / "tmp").mkdir()

            def git(*a):
                return subprocess.run(["git", *a], cwd=repo, env=sem_manutencao(env), capture_output=True, text=True, check=True).stdout.strip()
            git("init", "-q", "-b", "main")
            git("add", "-A")
            git("commit", "-qm", "base")
            git("switch", "-q", "-c", "x")
            (repo / "a").write_text("1", encoding="utf-8")
            git("add", "-A")
            git("commit", "-qm", "x")
            git("switch", "-q", "main")
            (repo / "b").write_text("1", encoding="utf-8")
            git("add", "-A")
            git("commit", "-qm", "b")
            git("merge", "-q", "--no-ff", "-m", "m", "x")
            env["HEAD_SHA"] = git("rev-parse", "HEAD")
            r = subprocess.run(["bash", "-c", run_de(PASSO_PARECERES)], cwd=repo, env=env, capture_output=True, text=True, timeout=60)
            self.assertEqual(r.returncode, 0, r.stderr)
            return (d / "tmp" / "base" / "tests" / "catraca.py.args").read_text(encoding="utf-8"), str(d / "tmp")

    def test_base_que_declara_recebe_o_json(self):
        args, tmp = self.rodar(True)
        self.assertTrue(args.endswith(f"--publicacoes {tmp}/publicacoes.json"), args)

    def test_base_que_nao_declara_nao_recebe(self):
        self.assertNotIn("--publicacoes", self.rodar(False)[0])


PASSO_UUTILS = "      - name: env com -a (uutils-coreutils do apt; prova viva de 20 formas do lançador)\n"
FONTES_DO_UBUNTU = ["-o", "Dir::Etc::sourcelist=/etc/apt/sources.list.d/ubuntu.sources", "-o", "Dir::Etc::sourceparts=/dev/null"]
# sudo falso que só repassa e apt-get falso que grava os argumentos (um por linha, bloco por chamada) e sai com o código pedido
SUDO_FALSO = '#!/bin/sh\nexec "$@"\n'
APT_FALSO = ("#!/bin/sh\nprintf '%s\\n' \"$@\" >> \"$APT_LOG\"\necho -- >> \"$APT_LOG\"\n"
             'case " $* " in *" update "*) exit "${APT_UPDATE_RC:-0}" ;; esac\nexit 0\n')


def runs_do_uutils():
    """O `run` de cada ocorrência do passo do uutils no ci.yml (job da suíte e job da instalação), sem a indentação do YAML."""
    runs = []
    for resto in CI.split(PASSO_UUTILS)[1:]:
        linhas = []
        for linha in resto.split("        run: |\n", 1)[1].splitlines():
            if linha.strip() and not linha.startswith("          "):
                break
            linhas.append(linha[10:])
        runs.append("\n".join(linhas) + "\n")
    return runs


class AptDoUutilsSoUbuntu(unittest.TestCase):
    """v049 E1.1686 (CI-APT-MICROSOFT-403): o `apt-get update` do passo do uutils lê só as fontes do Ubuntu, nos dois jobs; um
    repositório de terceiros do runner fora do ar (403 do packages.microsoft.com no run 48838207571) não derruba a parte. O `run` é
    executado de verdade com `sudo` e `apt-get` falsos. Ataques: A1 a falha do update segue reprovando o passo; A2 as duas
    ocorrências mudam juntas; A3 nenhum repositório novo nem URL de terceiros; A4 os dois pacotes e as conferências do env ficam."""

    def rodar(self, run, update_rc=0):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            (d / "bin").mkdir()
            for nome, corpo in (("sudo", SUDO_FALSO), ("apt-get", APT_FALSO)):
                (d / "bin" / nome).write_text(corpo, encoding="utf-8")
                (d / "bin" / nome).chmod(0o755)
            env = {"PATH": f"{d / 'bin'}:/usr/bin:/bin", "HOME": str(d), "RUNNER_TEMP": str(d), "GITHUB_PATH": str(d / "gh_path"),
                   "APT_LOG": str(d / "apt.log"), "APT_UPDATE_RC": str(update_rc)}
            r = subprocess.run(["bash", "-c", run], cwd=d, env=env, capture_output=True, text=True, timeout=60)
            log = (d / "apt.log").read_text(encoding="utf-8") if (d / "apt.log").exists() else ""
        chamadas = [c.strip("\n").split("\n") for c in log.split("--\n") if c.strip()]
        return r, chamadas

    def test_duas_ocorrencias(self):
        self.assertEqual(len(runs_do_uutils()), 2)

    def test_update_le_so_as_fontes_do_ubuntu(self):
        for i, run in enumerate(runs_do_uutils()):
            with self.subTest(ocorrencia=i):
                _, chamadas = self.rodar(run)
                updates = [c for c in chamadas if "update" in c]
                self.assertEqual(len(updates), 1, chamadas)
                self.assertEqual(updates[0], ["update", "-qq", *FONTES_DO_UBUNTU])

    def test_a1_update_que_falha_reprova_o_passo(self):
        for i, run in enumerate(runs_do_uutils()):
            with self.subTest(ocorrencia=i):
                antes_do_update = run.split("apt-get update", 1)[0]
                self.assertIn("set -euo pipefail\n", antes_do_update)
                r, chamadas = self.rodar(run, update_rc=100)
                self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertFalse([c for c in chamadas if "install" in c], chamadas)

    def test_a2_as_duas_ocorrencias_iguais(self):
        primeiro, segundo = runs_do_uutils()
        self.assertEqual(primeiro, segundo)

    def test_a3_sem_repositorio_novo_nem_url(self):
        proibidos = re.compile(r"https?://|add-apt-repository|apt-key|signed-by|/etc/apt/(?!sources\.list\.d/ubuntu\.sources\b)|\.list(?![.\w])")
        for i, run in enumerate(runs_do_uutils()):
            with self.subTest(ocorrencia=i):
                self.assertIsNone(proibidos.search(run), proibidos.search(run))

    def test_a4_pacotes_e_conferencias_do_env(self):
        for i, run in enumerate(runs_do_uutils()):
            with self.subTest(ocorrencia=i):
                _, chamadas = self.rodar(run)
                installs = [c for c in chamadas if "install" in c]
                self.assertEqual(len(installs), 1, chamadas)
                self.assertTrue({"rust-coreutils", "gnu-coreutils"} <= set(installs[0]), installs)
                for conferencia in ("env -a x true || {", "env --version | head -1"):
                    self.assertIn(conferencia, run)


class PareceresEnvTest(unittest.TestCase):
    """E1.1755: toda variável de ambiente que o modo pareceres da catraca lê está no env do passo `pareceres` do ci.yml."""

    def test_env_do_passo_pareceres_tem_as_variaveis_do_modo(self):
        passo = CI.split("        id: pareceres\n", 1)[1].split("        run: |\n", 1)[0]
        env = set(re.findall(r"^          ([A-Z_]+): ", passo.split("        env:\n", 1)[1], re.M))
        self.assertTrue({"HEAD_REPO", "BASE_REPO", "PR_NUMBER", "HEAD_REF"} <= env, sorted(env))


class BateriaForaDePrNaoTemONomeExigido(unittest.TestCase):
    """CI-BATERIA-DISPATCH-SEM-PARECER (v049 E1.2578, AT1): o check `bateria` do ruleset da develop só sai de rodada de pull_request,
    onde o job de pareceres roda. Avalia a expressão `name:` do agregador do ci.yml (o que o Actions renderiza) por evento."""

    JOBS = ("bateria", "pareceres", "verificacoes", "partes-doze", "pulados-doze", "mutacao-lista", "mutacao")

    def nome(self, evento, resultado="success", espera=""):
        texto = ler_wf("ci.yml")
        (achado,) = re.findall(r"(?m)^  agregador:\n    name: bateria\$\{\{ (.+) \}\}$", texto)
        expr = re.sub(r"needs\.([\w-]+)\.result", r'R["\1"]', achado)
        expr = re.sub(r"needs\.pareceres\.outputs\.espera", "ESPERA", expr)
        expr = expr.replace("github.event_name", "EVENTO").replace("&&", " and ").replace("||", " or ")
        escopo = {"R": {j: resultado for j in self.JOBS}, "ESPERA": espera, "EVENTO": evento}
        return "bateria" + eval(expr, {"__builtins__": {}}, escopo)  # noqa: S307 (expressão do nosso workflow, ambiente vazio)

    def test_em_pr_com_tudo_verde_o_nome_e_o_exigido(self):
        self.assertEqual(self.nome("pull_request"), "bateria")

    def test_em_pr_sem_o_parecer_o_nome_segue_o_da_espera(self):
        self.assertEqual(self.nome("pull_request", espera=" (suíte verde, falta parecer)"), "bateria (suíte verde, falta parecer)")

    def test_fora_de_pr_nunca_tem_o_nome_exato_nem_o_de_espera(self):
        for evento in ("workflow_dispatch", "push", "schedule", "pull_request_target", ""):
            for resultado in ("success", "failure", "skipped", "cancelled"):
                with self.subTest(evento=evento, resultado=resultado):
                    nome = self.nome(evento, resultado, espera=" (suíte verde, falta parecer)")
                    self.assertNotEqual(nome, "bateria")
                    self.assertEqual(nome, "bateria (fora de PR)")

    def test_a_rodada_fora_de_pr_ainda_aceita_o_pulo_do_job_de_pareceres(self):
        """O prefixo é só no nome: o agregador fora de PR segue verde com `pareceres` pulado (rodada do push), sem o nome exigido."""
        texto = ler_wf("ci.yml")
        self.assertIn('[ "$PARECERES" = skipped ] && [ "$EVENTO" != pull_request ]', texto)


class SeloDaSuiteInteira(unittest.TestCase):
    """C1 (S1, C1.2, C1.3, C1.6): o selo do job `arvore` sai só com o modo `inteira`, numa saída única, com o nome que o --do-pr exige."""

    @classmethod
    def setUpClass(cls):
        cls.job = CI.split("\n  arvore:\n", 1)[1].split("\n  partes-doze:", 1)[0]

    def test_o_selo_e_o_job_leem_a_mesma_saida_modo_por_igualdade_positiva(self):
        selo = self.job.split("      - name: suíte inteira, árvore testada", 1)[1]
        self.assertIn("&& steps.modo.outputs.modo == 'inteira'\n", selo)
        self.assertIn("      modo: ${{ steps.modo.outputs.modo }}\n", self.job)
        self.assertEqual(len(re.findall(r"outputs\.modo\b", CI)), 2)  # a do selo e a saída do job; nenhuma outra fonte de modo
        self.assertNotIn("outputs.modulos", CI)
        self.assertNotIn("!= 'inteira'", CI)

    def test_valor_de_modo_fora_de_inteira_ou_afetados_reprova_o_job(self):
        passo = self.job.split("        id: modo\n", 1)[1].split("      - name:", 1)[0]
        self.assertIn('case "$modo" in inteira|afetados) ;; *) echo "modo fora de inteira|afetados" >&2; exit 1 ;; esac', passo)
        self.assertIn('echo "modo=$modo" >> "$GITHUB_OUTPUT"', passo)
        self.assertIn("modo=inteira\n", passo)

    def test_o_nome_antigo_do_selo_nao_sobrevive_no_workflow(self):
        self.assertEqual(len(re.findall(r"(?m)^      - name: .*árvore testada ", CI)), 1)
        self.assertNotRegex(CI, r"(?m)^      - name: árvore testada ")


class MarcaSemGuardaNaRelease(unittest.TestCase):
    """PR-1c2 (V1.1a, V1.1g): a ref `sem-guarda/vX.Y.Z` sai do passo "Tag e release", depois do `gh release create`, só com as quatro
    condições juntas, por `POST` sem força, sem contexto interpolado no `run` e sem permissão nova."""

    @classmethod
    def setUpClass(cls):
        cls.texto = ler_wf("release.yml")
        cls.job = cls.texto.split("\n  release:\n", 1)[1]
        cls.passo = cls.job.split("      - name: Tag e release\n", 1)[1]
        cls.corpo = cls.passo.split("        run: |\n", 1)[1]

    def test_as_quatro_condicoes_vem_nesta_ordem_depois_do_release_create(self):
        marcas = ["gh release create ", "awk 'length {print; exit}' notas.md", '[ "$primeira" = "Guarda: não" ]',
                  "(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*)$ ]]", "bin/forge-changelog sem-guarda-cabe", "gh api -X POST "]
        for m in marcas:
            self.assertIn(m, self.corpo)
        posicoes = [self.corpo.index(m) for m in marcas]
        self.assertEqual(posicoes, sorted(posicoes))
        self.assertEqual(self.corpo.count("gh release create "), 1)
        self.assertLess(self.corpo.index("exit 0\n          fi"), posicoes[0])  # o `exit 0` de tag existente vem antes de tudo
        self.assertIn('"$anterior" "$GITHUB_SHA"', self.corpo)

    def test_a_chamada_e_post_com_a_ref_pelo_shell_e_sem_interpolacao_no_run(self):
        self.assertIn('gh api -X POST "repos/$GITHUB_REPOSITORY/git/refs" -f "ref=refs/tags/sem-guarda/$tag" -f "sha=$GITHUB_SHA"', self.corpo)
        self.assertNotIn("${{", self.corpo)
        self.assertEqual(self.corpo.count("refs/tags/sem-guarda/"), 2)  # a conferência da marca existente e o POST

    def test_sem_patch_nem_force_no_passo(self):
        self.assertNotIn("PATCH", self.corpo.upper())
        self.assertNotIn("--force", self.corpo)
        self.assertNotRegex(self.corpo, r"force\s*=")

    def test_a_primeira_linha_das_notas_e_comparada_byte_a_byte_sem_strip(self):
        self.assertIn("primeira=$(awk 'length {print; exit}' notas.md)", self.corpo)
        self.assertIn('[ "$primeira" = "Guarda: não" ] ||', self.corpo)
        trecho = self.corpo.split("gh release create", 1)[1].split("anterior=$(", 1)[0]
        for tira in ("strip", "xargs", "tr -d", "sed ", "grep "):
            self.assertNotIn(tira, trecho)

    def test_o_job_segue_sem_permissao_nova(self):
        cabeca = self.job.split("    steps:\n", 1)[0]
        self.assertIn("    needs: testes\n", cabeca)
        self.assertEqual(re.findall(r"(?m)^      ([a-z-]+): (?:read|write)", cabeca), ["contents"])
        self.assertEqual(self.texto.count("write"), 1)
        self.assertNotIn("permissions", self.passo)


class MarcaSemGuardaExecutada(unittest.TestCase):
    """PR-1c2 (V1.1a, V1.1g): o `run` do passo "Tag e release" roda em bash, com git real num repositório de teste, `gh` e
    `forge-changelog` falsos: cada ramo sem marca, a marca já existente e a escolha da tag anterior."""

    NOTAS = "## [{v}] - 2026-12-22\n\n{linha}\n### Corrigido\n- x\n"

    @classmethod
    def setUpClass(cls):
        passo = ler_wf("release.yml").split("\n  release:\n", 1)[1].split("      - name: Tag e release\n", 1)[1]
        linhas = []
        for linha in passo.split("        run: |\n", 1)[1].splitlines():
            if linha.strip() and not linha.startswith("          "):
                break
            linhas.append(linha[10:])
        cls.passo_run = "\n".join(linhas) + "\n"

    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.d, True)
        (self.d / "bin").mkdir()
        (self.d / "falsos").mkdir()
        (self.d / ".claude-plugin").mkdir()
        fake = self.d / "bin" / "forge-changelog"
        fake.write_text('#!/usr/bin/env python3\nimport os, sys\nopen(os.environ["LOG_CHANGELOG"], "w").write(" ".join(sys.argv[1:]))\n'
                        'sys.exit(int(os.environ["CABE"]))\n', encoding="utf-8")
        fake.chmod(0o755)
        gh = self.d / "falsos" / "gh"
        gh.write_text('#!/bin/bash\necho "$*" >> "$LOG_GH"\n[[ "$*" == *git/refs* ]] && exit "${POST_RC:-0}"\nexit 0\n', encoding="utf-8")
        gh.chmod(0o755)
        self.env = sem_manutencao({"PATH": f"{self.d / 'falsos'}:{os.environ['PATH']}", "HOME": str(self.d), "GIT_CONFIG_GLOBAL": "/dev/null",
                                   "GIT_CONFIG_SYSTEM": "/dev/null", "GH_TOKEN": "x", "GITHUB_REPOSITORY": "o/r", "CABE": "0",
                                   "LOG_GH": str(self.d / "gh.log"), "LOG_CHANGELOG": str(self.d / "cl.log")})
        self.git("init", "-q")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "c")
        self.env["GITHUB_SHA"] = self.git("rev-parse", "HEAD").stdout.strip()

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.d, env=self.env, capture_output=True, text=True, timeout=60)

    def rodar(self, linha="Guarda: não", tags=("v0.50.4",), versao="0.51.0", **env):
        (self.d / ".claude-plugin" / "plugin.json").write_text(json.dumps({"version": versao}), encoding="utf-8")
        (self.d / "CHANGELOG.md").write_text(self.NOTAS.format(v=versao, linha=linha), encoding="utf-8")
        for t in tags:
            self.git("tag", t)
        return subprocess.run(["bash", "-e", "-c", self.passo_run], cwd=self.d, env={**self.env, **env}, capture_output=True, text=True, timeout=60)

    def log_gh(self):
        log = self.d / "gh.log"
        return log.read_text(encoding="utf-8") if log.exists() else ""

    def anterior(self):
        log = self.d / "cl.log"
        return log.read_text(encoding="utf-8").split()[:2] if log.exists() else []

    def test_a_linha_exata_com_tudo_junto_faz_o_post_sem_forca_e_sai_com_rc_0(self):
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("api -X POST repos/o/r/git/refs -f ref=refs/tags/sem-guarda/v0.51.0", self.log_gh())
        self.assertEqual(self.anterior(), ["sem-guarda-cabe", "v0.50.4"])

    def test_linha_diferente_da_exata_nao_posta(self):
        for linha in ("  Guarda: não", "- Guarda: não", "Guarda: não ", "Guarda: nao", "### Corrigido\nGuarda: não", "Guarda: não\r"):
            with self.subTest(linha=linha):
                (self.d / "gh.log").unlink(missing_ok=True)
                r = self.rodar(linha)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertNotIn("git/refs", self.log_gh())

    def test_sem_tag_anterior_nao_posta_nem_mede(self):
        r = self.rodar(tags=())
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("git/refs", self.log_gh())
        self.assertFalse((self.d / "cl.log").exists())

    def test_sem_guarda_cabe_rc_1_ou_2_nao_posta(self):
        for rc in ("1", "2"):
            with self.subTest(rc=rc):
                r = self.rodar(CABE=rc)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertNotIn("git/refs", self.log_gh())

    def test_a_tag_anterior_e_a_maior_abaixo_da_atual(self):
        r = self.rodar(tags=("v0.9.0", "v0.50.4", "v0.99.0", "v0.51.1", "sem-guarda/v0.50.4", "v0.51.0-rc1"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.anterior(), ["sem-guarda-cabe", "v0.50.4"])

    def test_a_ordem_numerica_vale_sobre_a_lexica(self):
        r = self.rodar(tags=("v0.9.0", "v0.2.0"), versao="0.10.0")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.anterior(), ["sem-guarda-cabe", "v0.9.0"])

    def test_marca_ja_existente_deixa_o_job_vermelho_com_ou_sem_guarda(self):
        for linha in ("Guarda: não", "Guarda: sim"):
            with self.subTest(linha=linha):
                self.git("tag", "-f", "sem-guarda/v0.51.0")
                r = self.rodar(linha)
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertNotIn("git/refs", self.log_gh())

    def test_post_recusado_deixa_o_job_vermelho(self):
        r = self.rodar(POST_RC="1")
        self.assertEqual(r.returncode, 1)
        self.assertIn("git/refs", self.log_gh())


class SuiteEmPartesNaRelease(unittest.TestCase):
    """E1.3462: sem prova da árvore a suíte da release roda em 10 partes; o `release` só publica com a prova, ou com as partes e o teto
    em success. O `run` do agregador `testes` é extraído do release.yml e executado em bash com cada combinação de resultados."""

    def job(self, nome, texto=None):
        achado = re.search(rf"(?ms)^  {nome}:\n(.*?)(?=^  \S|\Z)", texto or ler_wf("release.yml"))
        self.assertIsNotNone(achado, f"sem o job {nome}")
        return achado.group(1)

    def chave(self, bloco, chave):
        achado = re.search(rf"(?m)^    {chave}: (.*)$", bloco)
        return achado.group(1) if achado else ""

    def passo(self, job, nome, texto=None):
        """(bloco do passo de nome começado por `nome`, o `run` dele sem as linhas de comentário)."""
        (bloco,) = [p for p in self.job(job, texto).split("\n      - ")[1:] if p.startswith(f"name: {nome}")]
        bloco = bloco.rstrip("\n") + "\n"
        if "        run: |\n" not in bloco:
            return bloco, re.search(r"(?m)^        run: (.*)$", bloco).group(1) + "\n"
        linhas = bloco.split("        run: |\n", 1)[1].splitlines()
        return bloco, "".join(l[10:] + "\n" for l in linhas if not l.lstrip().startswith("#"))

    def publica(self, arvore="success", provada="false", partes="success", pulados="success"):
        """O `release` roda? O `if` dele é conferido por igualdade em outro teste e só lê o resultado do agregador."""
        _, run = self.passo("testes", "Árvore provada")
        env = {"PATH": os.environ["PATH"], "ARVORE": arvore, "PROVADA": provada, "PARTES": partes, "PULADOS": pulados}
        return subprocess.run(["bash", "-e", "-c", run], env=env, capture_output=True, text=True, timeout=60).returncode == 0

    def test_controle_publica_com_a_prova_ou_com_partes_e_teto_verdes(self):
        self.assertTrue(self.publica())
        self.assertTrue(self.publica(provada="true", partes="skipped", pulados="skipped"))

    def test_uma_parte_que_falha_nao_publica(self):  # o teto fica pulado pelo needs
        self.assertFalse(self.publica(partes="failure", pulados="skipped"))
        self.assertFalse(self.publica(partes="failure", pulados="success"))

    def test_uma_parte_cancelada_nao_publica(self):
        self.assertFalse(self.publica(partes="cancelled", pulados="skipped"))
        for resultado in ("cancelled", "skipped", ""):  # o teto verde não encobre a parte sem success
            with self.subTest(partes=resultado):
                self.assertFalse(self.publica(partes=resultado, pulados="success"))
        self.assertFalse(self.publica(partes="success", pulados="cancelled"))

    def test_partes_puladas_sem_prova_nao_publicam(self):
        for provada in ("false", "", "True", "1"):
            with self.subTest(provada=provada):
                self.assertFalse(self.publica(provada=provada, partes="skipped", pulados="skipped"))

    def test_job_da_arvore_em_falha_nao_publica(self):
        for resultado in ("failure", "cancelled", "skipped", ""):
            with self.subTest(resultado=resultado):
                self.assertFalse(self.publica(arvore=resultado, provada="true", partes="skipped", pulados="skipped"))
                self.assertFalse(self.publica(arvore=resultado))

    def test_teto_de_pulados_vermelho_nao_publica(self):
        for resultado in ("failure", "skipped", ""):
            with self.subTest(resultado=resultado):
                self.assertFalse(self.publica(pulados=resultado))

    def test_prova_com_parte_que_rodou_nao_publica(self):
        self.assertFalse(self.publica(provada="true", partes="failure", pulados="skipped"))
        self.assertFalse(self.publica(provada="true", partes="skipped", pulados="failure"))

    def test_o_agregador_le_os_resultados_certos_e_o_release_so_depende_dele(self):
        agregador, release = self.job("testes"), self.job("release")
        self.assertEqual(self.chave(agregador, "if"), "always()")
        self.assertEqual(self.chave(agregador, "needs"), "[arvore, partes, pulados]")
        passo, _ = self.passo("testes", "Árvore provada")
        self.assertEqual(agregador.count("      - "), 1)
        self.assertEqual(re.findall(r"(?m)^          (\w+): (.*)$", passo.split("        run: |\n", 1)[0]), [
            ("ARVORE", "${{ needs.arvore.result }}"), ("PROVADA", "${{ needs.arvore.outputs.provada }}"),
            ("PARTES", "${{ needs.partes.result }}"), ("PULADOS", "${{ needs.pulados.result }}")])
        self.assertNotRegex(passo, r"(?m)^        (if|uses):")
        self.assertEqual(self.chave(release, "needs"), "testes")
        # sem função de status o GitHub aplica success() à cadeia toda, e as partes puladas (árvore provada) pulariam a publicação
        self.assertEqual(self.chave(release, "if"), "${{ !cancelled() && needs.testes.result == 'success' }}")

    def test_as_partes_e_o_teto_so_pulam_com_a_arvore_provada(self):
        for job, needs, passo in (("partes", "[arvore]", "Testes do Forge (parte)"), ("partes", "[arvore]", "env com -a"),
                                  ("pulados", "[arvore, partes]", "Teto de pulados")):
            with self.subTest(job=job, passo=passo):
                self.assertEqual(self.chave(self.job(job), "if"), "needs.arvore.outputs.provada != 'true'")
                self.assertEqual(self.chave(self.job(job), "needs"), needs)
                self.assertNotRegex(self.passo(job, passo)[0], r"(?m)^        if:")

    def test_partes_e_teto_iguais_aos_da_develop(self):
        partes = self.job("partes")
        self.assertIn("        parte: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]\n", partes)
        for nome in ("env com -a", "Testes do Forge (parte)", "Falhas no resumo"):
            with self.subTest(nome):  # os comentários ficam no ci.yml
                self.assertEqual(self.passo("partes", nome)[1], self.passo("rapida-partes-doze", nome, CI)[1])
        self.assertEqual(self.passo("pulados", "Teto de pulados")[1],
                         'python3 scripts/suite-partes.py --somar-pulados 10 "$RUNNER_TEMP/pulados"\n')
        self.assertIn("        if: ${{ !cancelled() }}\n", self.passo("partes", "Falhas no resumo")[0])  # a parte vermelha também resume
        self.assertIn("      fail-fast: false\n", partes)
        self.assertIn("          if-no-files-found: error\n", partes)
        self.assertNotIn("GH_TOKEN", partes + self.job("pulados") + self.job("testes"))
        self.assertNotIn("continue-on-error", ler_wf("release.yml"))


if __name__ == "__main__":
    unittest.main()
