"""bin/forge-vigiar-ci (O6-VIGIA-CI-POR-PR, PR-2 e PR-3): espera os checks do head do PR, avisa o resultado e grava o
batimento `vigia-ci.json` ao lado do `agentes.json`."""
import importlib.machinery
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
FERRAMENTA = RAIZ / "bin" / "forge-vigiar-ci"
# gh falso: a n-ésima chamada devolve resp/<n>.json (a última se repete); com resp/rc, sai com esse código depois.
GH_FALSO = """#!/bin/sh
printf '%s\\n' "$*" >> "$GH_DIR/log"
n=$(( $(cat "$GH_DIR/n" 2>/dev/null || echo 0) + 1 )); echo "$n" > "$GH_DIR/n"
[ -f "$GH_DIR/$n.json" ] || n=$(ls "$GH_DIR" | grep -c '^[0-9]*\\.json$')
cat "$GH_DIR/$n.json"
exit "$(cat "$GH_DIR/rc" 2>/dev/null || echo 0)"
"""


def run(nome, status="COMPLETED", conclusao="SUCCESS"):
    return {"__typename": "CheckRun", "name": nome, "status": status, "conclusion": conclusao}


def pr(*checks, estado="OPEN", exigidos=True):
    """O PR com os checks; por padrão, com os agregadores exigidos (bateria e catraca) já verdes."""
    return {"state": estado, "statusCheckRollup": list(checks) + ([run("bateria"), run("catraca")] if exigidos else [])}


def carregar_ferramenta():
    carregador = importlib.machinery.SourceFileLoader("forge_vigiar_ci", str(FERRAMENTA))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader(carregador.name, carregador))
    carregador.exec_module(modulo)
    return modulo


def agregadores_dos_workflows():
    """{agregador: sufixo de espera} lido de .github/workflows: o job cujo nome soma `outputs.espera` e o `espera=`."""
    achados = {}
    for wf in ("ci.yml", "catraca.yml"):
        texto = (RAIZ / ".github" / "workflows" / wf).read_text(encoding="utf-8")
        base = re.findall(r"^    name: ([a-z]+)\$\{\{ .*outputs\.espera \|\| '' \}\}$", texto, re.M)
        sufixo = re.findall(r'echo "espera=( \([^)]*\))" >> "\$GITHUB_OUTPUT"', texto)
        assert len(base) == 1 and len(sufixo) == 1, (wf, base, sufixo)
        achados[base[0]] = sufixo[0]
    return achados


class ComGhFalso(unittest.TestCase):
    """O `gh` falso, as respostas dele e a chamada da ferramenta, comuns às duas classes."""

    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        falsos = Path(t.name) / "falsos"
        falsos.mkdir()
        (falsos / "gh").write_text(GH_FALSO, encoding="utf-8")
        (falsos / "gh").chmod(0o755)
        self.resp = Path(t.name) / "resp"
        self.resp.mkdir()
        self.env = sem_manutencao({"PATH": f"{falsos}:/usr/bin:/bin", "HOME": t.name, "LANG": "C.UTF-8",
                                   "GH_DIR": str(self.resp), "GIT_CEILING_DIRECTORIES": t.name})
        self.tmp = Path(t.name)
        self.cwd = self.tmp / "fora"  # fora de repositório: sem batimento, como antes do PR-3
        self.cwd.mkdir()

    def respostas(self, *prs):
        for i, p in enumerate(prs, 1):
            (self.resp / f"{i}.json").write_text(json.dumps(p), encoding="utf-8")

    def vigiar(self, alvo="123", *extra, timeout=60):
        return subprocess.run([sys.executable, "-I", str(FERRAMENTA), alvo, "--intervalo", "0", *extra], env=self.env,
                              cwd=self.cwd, capture_output=True, text=True, timeout=timeout)

    def chamadas(self):
        return (self.resp / "log").read_text(encoding="utf-8").splitlines()


class VigiarCi(ComGhFalso):

    def test_pendente_e_depois_verde_sai_com_0(self):
        pendente = pr(run("testes", "IN_PROGRESS", ""), run("catraca"))
        self.respostas(pendente, pendente, pr(run("testes"), run("catraca")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertEqual(self.chamadas(), ["pr view 123 --json state,statusCheckRollup"] * 3)

    def test_um_vermelho_sai_com_1_e_o_nome(self):
        self.respostas(pr(run("testes", conclusao="FAILURE"), run("catraca"), {"context": "lint", "state": "ERROR"}))
        r = self.vigiar("melhoria/x")
        self.assertEqual((r.returncode, r.stdout), (1, "fim=vermelho: lint, testes\n"), r.stderr)

    def test_a_espera_nao_falha_por_tempo(self):
        pendente = pr(run("testes", "QUEUED", ""))
        self.respostas(*[pendente] * 40, pr(run("testes")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertEqual(len(self.chamadas()), 41)

    def test_agregadores_do_vigia_sao_os_dos_workflows(self):
        self.assertEqual(carregar_ferramenta().ESPERA, agregadores_dos_workflows())

    def rollup_real_em_espera(self, *extra):
        """O rollup do PR com os nomes reais dos jobs do ci.yml e do catraca.yml, sem parecer nem rótulo."""
        nomes = ["cancela runs obsoletos do PR", "bateria (passos)", "bateria (pareceres)", "bateria (python 3.14)",
                 "suíte (python 3.12, parte 1/10)", "catraca (conferência)"]
        nomes += [base + sufixo for base, sufixo in agregadores_dos_workflows().items()]
        return pr(*[run(n) for n in nomes], *extra, exigidos=False)

    def test_agregador_em_espera_de_parecer_nao_segura_a_espera(self):
        self.respostas(self.rollup_real_em_espera())
        r = self.vigiar(timeout=15)
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.respostas(self.rollup_real_em_espera(run("bateria", "IN_PROGRESS", ""), run("catraca", "QUEUED", "")))
        (self.resp / "n").unlink()
        r = self.vigiar(timeout=15)
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)

    def test_agregador_sem_espera_e_pendente_segura_a_espera(self):
        reais = self.rollup_real_em_espera()["statusCheckRollup"]
        sem_espera = [c for c in reais if "(espera" not in c["name"]]
        rodando = pr(*sem_espera, run("bateria", "IN_PROGRESS", ""), run("catraca"), exigidos=False)
        self.respostas(rodando, rodando, pr(*sem_espera, run("bateria"), run("catraca"), exigidos=False))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertEqual(len(self.chamadas()), 3)

    # Sonda S1 do review (2c041c9): gh falso com {"state":"OPEN","statusCheckRollup":[]}; python3 -I bin/forge-vigiar-ci 123 --intervalo 0
    # Sonda S1 da segurança (2c041c9): gh falso que imprime {"state":"OPEN","statusCheckRollup":[]} e depois {"state":"OPEN"}; python3 -I bin/forge-vigiar-ci 123 --intervalo 0
    def test_rollup_vazio_ou_ausente_segue_esperando(self):
        self.respostas({"state": "OPEN", "statusCheckRollup": []}, {"state": "OPEN"}, pr(run("testes")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertEqual(len(self.chamadas()), 3)

    # Sonda S2 do review (2c041c9): gh falso com rollup só de "cancela runs obsoletos do PR" COMPLETED/SUCCESS (o 1.º check a registrar no PR #991)
    def test_rollup_sem_os_exigidos_segue_esperando(self):
        so_obsoletas = pr(run("cancela runs obsoletos do PR"), exigidos=False)
        self.respostas(so_obsoletas, pr(run("cancela runs obsoletos do PR"), run("bateria"), exigidos=False),
                       pr(run("cancela runs obsoletos do PR")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertEqual(len(self.chamadas()), 3)

    def test_exige_troca_os_checks_exigidos(self):
        self.respostas(pr(run("suíte"), exigidos=False), pr(run("suíte"), run("ci"), exigidos=False))
        r = self.vigiar("123", "--exige", "ci")
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertEqual(len(self.chamadas()), 2)

    def test_stale_e_reprovado(self):
        self.respostas(pr(run("testes", conclusao="STALE")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (1, "fim=vermelho: testes\n"), r.stderr)

    def test_estado_desconhecido_sai_com_erro_2(self):
        for resposta in ({}, {"state": "DRAFT\nfim=verde", "statusCheckRollup": []}):
            with self.subTest(resposta=resposta):
                (self.resp / "n").unlink(missing_ok=True)
                self.respostas(resposta)
                r = self.vigiar()
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertTrue(r.stdout.startswith("fim=erro: estado desconhecido"), r.stdout)
                self.assertEqual(len(r.stdout.splitlines()), 1, r.stdout)

    def test_nome_de_check_com_controle_sai_escapado(self):
        self.respostas(pr(run("x\nfim=verde", conclusao="FAILURE"), run("y\x1b[0m", conclusao="FAILURE")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (1, "fim=vermelho: x\\u000afim=verde, y\\u001b[0m\n"), r.stderr)

    def test_pr_fora_de_open_encerra(self):
        for estado, rc in (("MERGED", 0), ("CLOSED", 1)):
            with self.subTest(estado=estado):
                (self.resp / "n").unlink(missing_ok=True)
                self.respostas(pr(run("testes", "IN_PROGRESS", ""), estado=estado), pr(run("testes")))
                r = self.vigiar()
                self.assertEqual((r.returncode, r.stdout), (rc, f"fim={estado}\n"), r.stderr)

    def test_gh_que_falha_ou_resposta_ilegivel_sai_com_2(self):
        self.respostas(pr(run("testes")))  # o gh que falha com JSON legível na saída ainda é erro
        (self.resp / "rc").write_text("1", encoding="utf-8")
        self.assertEqual(self.vigiar().returncode, 2)
        (self.resp / "rc").unlink()
        for ilegivel in ("nao e json", "[1]"):
            with self.subTest(ilegivel=ilegivel):
                (self.resp / "n").unlink(missing_ok=True)
                (self.resp / "1.json").write_text(ilegivel, encoding="utf-8")
                r = self.vigiar()
                self.assertEqual((r.returncode, r.stdout), (2, "fim=erro: o gh não leu o PR 123\n"), r.stderr)

    def test_sem_gh_no_path_sai_com_2(self):
        r = subprocess.run([sys.executable, "-I", str(FERRAMENTA), "123"], env={**self.env, "PATH": "/nao-existe"},
                           capture_output=True, text=True, timeout=60)
        self.assertEqual((r.returncode, r.stdout), (2, "fim=erro: o gh não leu o PR 123\n"), r.stderr)

    def test_item_do_rollup_que_nao_e_objeto_fica_de_fora(self):
        self.respostas(pr("lixo", run("testes")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)

    def test_alvo_invalido_nao_chama_o_gh(self):
        r = self.vigiar("x;rm")
        self.assertEqual(r.returncode, 2)
        self.assertFalse((self.resp / "log").exists())


class Batimento(ComGhFalso):
    """PR-3 (a2): a cada volta, `vigia-ci.json` ao lado do `agentes.json`, para o hook `vigia` saber, sem rede, se o CI do
    último envio tem vigia. Falha de gravação não muda a saída nem o código."""

    def repositorio(self, pasta_de_estado=True):
        self.cwd = self.tmp / "proj"
        subprocess.run(["git", "init", "-q", str(self.cwd)], env=self.env, check=True, timeout=60)
        self.run_dir = self.cwd / ".forge" / "run"
        if pasta_de_estado:
            self.run_dir.mkdir(parents=True)

    def test_grava_o_batimento_a_cada_volta(self):
        self.repositorio()
        self.respostas(pr(run("testes", "IN_PROGRESS", "")), pr(run("testes")))
        r = self.vigiar("melhoria/x")
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        dados = json.loads((self.run_dir / "vigia-ci.json").read_text(encoding="utf-8"))
        self.assertEqual((dados["versao"], dados["alvo"]), (1, "melhoria/x"))
        self.assertIsInstance(dados["gravado_em"], int)
        self.assertEqual((self.run_dir / "vigia-ci.json").stat().st_mode & 0o777, 0o600)

    def test_sem_pasta_de_estado_nao_cria_nada(self):
        self.repositorio(pasta_de_estado=False)
        self.respostas(pr(run("testes")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertFalse((self.cwd / ".forge").exists())

    def test_fora_de_repositorio_nao_grava(self):
        (self.cwd / ".forge" / "run").mkdir(parents=True)
        self.respostas(pr(run("testes")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertEqual(list((self.cwd / ".forge" / "run").iterdir()), [])

    def test_sem_git_no_path_nao_grava(self):
        self.repositorio()
        so_gh = self.tmp / "so-gh"
        so_gh.mkdir()
        (so_gh / "gh").symlink_to(self.tmp / "falsos" / "gh")
        for util in ("cat", "ls", "grep"):
            (so_gh / util).symlink_to(next(Path(d, util) for d in ("/usr/bin", "/bin") if Path(d, util).exists()))
        self.env["PATH"] = str(so_gh)
        self.respostas(pr(run("testes")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertEqual(list(self.run_dir.iterdir()), [])

    def test_sem_diretorio_de_estado_o_caminho_e_none(self):
        self.repositorio()
        modulo = carregar_ferramenta()
        sys.path.insert(0, str(RAIZ / "bin"))
        self.addCleanup(sys.path.remove, str(RAIZ / "bin"))
        import forge_estado
        sem_estado = types.SimpleNamespace(lista_de_prs=lambda raiz: None)
        with mock.patch.object(forge_estado, "vigia", lambda: sem_estado), \
             mock.patch.object(modulo.subprocess, "run", return_value=types.SimpleNamespace(returncode=0, stdout="/x\n")):
            self.assertIsNone(modulo.caminho_do_batimento())

    def test_gravacao_que_falha_nao_muda_a_saida(self):
        self.repositorio()
        (self.run_dir / "vigia-ci.json").mkdir()  # diretório no lugar do arquivo: o replace falha
        self.respostas(pr(run("testes", conclusao="FAILURE")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (1, "fim=vermelho: testes\n"), r.stderr)
        self.assertEqual(sorted(p.name for p in self.run_dir.iterdir()), ["vigia-ci.json"])

    def test_pasta_de_estado_arquivo_sai_com_o_veredito(self):
        """S1 do review 9b63cde: `.forge/run` arquivo; o temporário nem pode existir e o unlink dele falha. Sem traceback,
        o veredito do PR sai como sem batimento e o arquivo fica como estava.
        Sonda S1: repo git com `.forge/run` arquivo regular, gh falso com state MERGED, `python3 -I bin/forge-vigiar-ci 123 --intervalo 0`"""
        self.repositorio(pasta_de_estado=False)
        (self.cwd / ".forge").mkdir()
        self.run_dir.write_text("x", encoding="utf-8")
        self.respostas(pr(estado="MERGED"))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "fim=MERGED\n", ""))
        self.assertEqual(self.run_dir.read_text(encoding="utf-8"), "x")


if __name__ == "__main__":
    unittest.main()
