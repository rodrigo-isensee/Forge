"""v052 E900.755 (BRIEF-GERAR-DEFEITOS, corte 1C): o brief só pede prova que quem o recebe consegue cumprir. No Forge, a prova da entrega
é a forma por pedido, só leitura, que lê o CI do PR, sem os logs do autor; fora dele, o brief diz como gravar cada log. O brief de parecer
prova o commit local, porque o revisor para nele, e a lista de checks fora traz os status de espera. Sem rede."""
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_pq_entrega_do_head as pq  # noqa: E402  (os módulos, não as classes: os testes deles não rodariam de novo aqui)
import test_pre_envio_brief as base  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from test_forge import ambiente_limpo  # noqa: E402

COBRE = ("bin/forge-check",)
RAIZ = Path(__file__).resolve().parent.parent
fc = base.fc
COM_PR = base.LeOCiNoBrief.COM_PR
REVISOR = "forge:revisor-exemplo"
LOGS = ("--mutantes", "--pronto", "forge-mutantes-", "forge-pronto-")
ABRE, GRAVA = "git log -1 --format=head=%H > <log>", "(<comando>) >> <log> 2>&1 && echo rc=0 >> <log> || echo rc=1 >> <log>"
RECEITA = f"`{ABRE}` e, na chamada seguinte, `{GRAVA}`"


def linha_com(saida, trecho):
    achadas = [linha for linha in saida.splitlines() if trecho in linha]
    return achadas[0] if len(achadas) == 1 else f"{len(achadas)} linhas com {trecho!r}"


class ProvaDaEntrega(unittest.TestCase):
    setUp, gerar = base.Gerar.setUp, base.Gerar.gerar  # o mesmo pedido e o mesmo gh falso, sem herdar os testes do `Gerar`

    def test_no_forge_a_forma_por_pedido_sem_logs(self):
        for pr in (({}, None), COM_PR, (None, "sem gh")):
            with self.subTest(pr=pr):
                saida = self.gerar("codigo", "E1.1", pr=pr)
                self.assertIn("`forge-check entrega --pedido exemplo --branch melhoria/x --etapa codigo --so-leitura` · espera: rc=0", saida)
                self.assertEqual([log for log in LOGS if log in saida], [])
                self.assertEqual(saida.count(fc.PENDENTE_ATE_O_PR), 2 if pr[0] == {} else 0)

    def test_a_ferramenta_aceita_o_comando_do_brief(self):  # sem brief selado ela responde 1; opção recusada pelo argparse daria 2
        comando = re.search(r"`(forge-check entrega [^`]+)`", self.gerar("codigo", "E1.1")).group(1)
        r = subprocess.run([sys.executable, "-I", str(RAIZ / "bin" / "forge-check"), *shlex.split(comando)[1:], "--raiz", str(self.tmp)],
                           capture_output=True, text=True, env=ambiente_limpo(), cwd=self.tmp)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("nenhum brief selado e intacto do pedido", r.stdout)

    def test_pedido_fora_do_clone_leva_a_raiz(self):
        for forge, forma in ((True, "--pedido exemplo"), (False, "exemplo")):
            with self.subTest(forge=forge), mock.patch.object(fc, "pasta_fora_do_clone", return_value="/x/pedidos"):
                self.assertIn(f"`forge-check entrega {forma} --raiz-pedidos /x/pedidos --branch melhoria/x ", self.gerar("codigo", "E1.1", forge=forge))

    def test_fora_do_forge_diz_como_gravar_os_logs(self):
        saida = self.gerar("codigo", "E1.1", forge=False)
        self.assertEqual([log for log in LOGS if log not in saida], [])
        self.assertNotIn("--so-leitura", saida)
        self.assertIn(RECEITA, linha_com(saida, "- logs do PQ da entrega: "))

    def test_a_receita_e_a_das_stacks_e_a_ferramenta_aceita_o_log(self):
        for stack in ("python", "node-react"):
            self.assertIn(RECEITA, (RAIZ / "stacks" / stack / "pronto.md").read_text(encoding="utf-8"))
        self.assertIn(RECEITA, fc.COMO_GRAVAR_OS_LOGS)
        repo = Path(tempfile.mkdtemp(prefix="forge-receita-")).resolve()
        self.addCleanup(shutil.rmtree, repo, True)

        def git(*args):
            return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args], cwd=repo, check=True,
                                  capture_output=True, text=True, env=ambiente_limpo()).stdout.strip()
        git("init", "-q")
        git("commit", "-q", "--allow-empty", "-m", "c")
        for comando, aceito in (("echo Ran 3 tests", True), ("false", False), ("echo Ran 3 tests; false", False)):
            with self.subTest(comando=comando):
                for passo in (ABRE, GRAVA):
                    subprocess.run(["bash", "-c", passo.replace("<comando>", comando).replace("<log>", "p.log")], cwd=repo, env=ambiente_limpo())
                self.assertIs(fc.motivo_da_prova(repo / "p.log", git("rev-parse", "HEAD"), "pronto", {}) is None, aceito)


class ProvaDaVolta(pq.eb.Repo):
    ANTERIOR, volta = pq.Volta.ANTERIOR, pq.Volta.volta  # só o arnês: os casos dele rodam no módulo de origem

    def test_no_forge_a_volta_nao_pede_logs(self):
        saida = self.volta("src/app.py", True)
        self.assertIn("- PQ-2 (cmd, do autor): `forge-check entrega --pedido exemplo --branch melhoria/x --etapa codigo --so-leitura`", saida)
        self.assertEqual([log for log in LOGS if log in saida], [])
        self.assertIn("- PQ-3 (cmd, do autor): `bin/forge-mutante --cobertura", saida)

    def test_fora_do_forge_a_volta_diz_como_gravar(self):
        saida = self.volta("src/app.py", False)
        self.assertIn("- grave a rodada de mutantes em ", saida)
        self.assertIn(RECEITA, linha_com(saida, "- logs do PQ da entrega: "))


class ChecksEParecer(unittest.TestCase):
    setUp, gerar = base.Gerar.setUp, base.Gerar.gerar

    def test_os_status_de_espera_sao_os_que_a_entrega_nao_conta(self):
        citados = re.findall(r"`([^`]+)`", fc.STATUS_DE_ESPERA)
        self.assertEqual(citados, [c for c in fc.FORA_DA_ENTREGA if c not in fc.CHECKS_FORA_DA_LINHA_DO_CI])
        workflow = (RAIZ / ".github" / "workflows" / "espera.yml").read_text(encoding="utf-8")
        for status in citados:
            self.assertIn(f'CONTEXTO="{status}"', workflow)

    def test_cada_lista_traz_os_status_e_o_commit(self):
        codigo = linha_com(self.gerar("codigo", "E1.1", pr=COM_PR), "`gh pr checks <n>`")
        self.assertIn("no head entregue", codigo)
        self.assertIn(fc.STATUS_DE_ESPERA, codigo)
        for etapa in fc.ETAPAS_DE_PARECER:
            with self.subTest(etapa=etapa):
                saida = self.gerar(etapa, "E1.4", destino=REVISOR, pr=COM_PR)
                self.assertIn(f"`gh pr checks 7` no `Revisar-sha` ({fc.STATUS_DE_ESPERA})", saida)
                if etapa in fc.PORTOES_QUE_LEEM_O_CI:
                    self.assertIn(fc.STATUS_DE_ESPERA, linha_com(saida, "- G3 (PARECER-LE-O-CI)"))

    def test_o_parecer_prova_o_commit_local_e_o_autor_o_envio(self):
        for etapa in fc.ETAPAS_DE_PARECER:
            with self.subTest(etapa=etapa):
                saida = self.gerar(etapa, "E1.4", destino=REVISOR)
                self.assertNotIn("(push)", saida)
                self.assertIn("- PQ-N (sha): `git log -1 --format=%H` na sua cópia, o commit só do parecer, sem push; só se o envio foi seu, "
                              "`git ls-remote origin refs/heads/melhoria/x` igual a ele", saida)
        self.assertIn("- PQ-N (push): `git ls-remote origin refs/heads/melhoria/x` igual ao head local", self.gerar("codigo", "E1.1"))


if __name__ == "__main__":
    unittest.main()
