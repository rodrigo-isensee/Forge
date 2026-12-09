"""RASCUNHO-POR-AGENTE (v048 E14.1261): o `brief gerar` escreve os logs do PQ do autor com caminho literal por pedido, branch e
papel. Com o nome comum (`${TMPDIR:-/tmp}/forge-mutantes.log`) um agente sobrescrevia a prova do outro, e o `${...}` o hook
conformidade recusa. Biblioteca padrão, `gh` falso, sem rede; o subprocesso roda com ambiente limpo e `python -I`."""
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gh_falso import com_gh_falso  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
import test_estado_da_branch as eb  # noqa: E402  (o repositório com origin e o pedido de exemplo)
import test_volta_por_delta as vd  # noqa: E402  (a volta com o brief anterior selado e o parecer reprovado)

FORGE_CHECK = Path(__file__).resolve().parent.parent.joinpath("bin", "forge-check")
fc = eb.carregar_forge_check()
PQ_DO_AUTOR = re.compile(r"^- PQ-N \(cmd, do autor\): `forge-check entrega .*$", re.M)


class LogsPorAgente(eb.Repo):

    def gerar_com(self, branch, tmpdir):
        """O `brief gerar` de código com o ambiente limpo (só PATH com o `gh` falso, HOME e TMPDIR) e o Python isolado."""
        env = {"PATH": com_gh_falso()["PATH"], "HOME": str(self.tmp / "home"), "LC_ALL": "C.UTF-8", "TMPDIR": tmpdir}
        r = subprocess.run([sys.executable, "-I", str(FORGE_CHECK), "--raiz", str(self.repo), "brief", "gerar", "--pedido", "exemplo",
                            "--destino", "forge:dev-exemplo", "--branch", branch, "--base", "develop", "--etapa", "codigo"],
                           capture_output=True, text=True, env=env, timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        linhas = PQ_DO_AUTOR.findall(r.stdout)
        self.assertEqual(len(linhas), 1, r.stdout)
        return linhas[0]

    def test_duas_branches_tem_logs_distintos_e_sem_cifrao(self):
        pasta = str(self.tmp)
        x, y = self.gerar_com("melhoria/x", pasta), self.gerar_com("melhoria/y", pasta)
        for linha in (x, y):
            self.assertNotIn("$", linha)
        self.assertIn(f" --mutantes {pasta}/forge-mutantes-exemplo-melhoria-x-dev-exemplo.log"
                      f" --pronto {pasta}/forge-pronto-exemplo-melhoria-x-dev-exemplo.log --etapa codigo", x)
        self.assertIn(f" --mutantes {pasta}/forge-mutantes-exemplo-melhoria-y-dev-exemplo.log", y)
        logs = lambda linha: set(re.findall(r"--(?:mutantes|pronto) (\S+)", linha))  # noqa: E731
        self.assertEqual(len(logs(x) | logs(y)), 4)

    def test_tmpdir_fora_da_forma_cai_no_tmp(self):
        for ruim in ("relativo/pasta", "/r $(id)", "/r/../etc"):
            with self.subTest(tmpdir=ruim):
                linha = self.gerar_com("melhoria/x", ruim)
                self.assertNotIn("$", linha)
                self.assertIn(" --mutantes /tmp/forge-mutantes-exemplo-melhoria-x-dev-exemplo.log", linha)


class PapelDoLog(unittest.TestCase):

    def test_papel_fora_da_forma_ou_ausente_vira_autor(self):
        for papel in (None, "", "a;rm", "$(id)"):
            with self.subTest(papel=papel):
                provas = fc.provas_do_pq("p", "melhoria/x", papel)
                self.assertNotIn("$", provas)
                self.assertIn("forge-mutantes-p-melhoria-x-autor.log", provas)

    def test_papel_na_forma_entra_no_nome(self):
        self.assertIn("forge-pronto-p-melhoria-x-qa.log", fc.provas_do_pq("p", "melhoria/x", "qa"))


class VoltaPorAgente(vd.BriefDeVolta):
    """BRIEF-VOLTA-LOGS-DE-NOME-COMUM (v049 E1.1090): o PQ do autor que o `brief gerar --volta` escreve usa os mesmos logs literais
    por pedido, branch e papel do primeiro brief; antes trazia `${TMPDIR:-/tmp}/forge-mutantes.log`, comum a todos e recusado pelo hook."""

    def volta_com(self, tmpdir, destino="forge:dev-exemplo", brief=False):
        vd.selar(self.pedido, self.repo / self.rel_anterior)
        vd.conferida(self.pedido, self.c1)
        env = dict(vd.ambiente_limpo(), HOME=str(self.home), TMPDIR=tmpdir)
        r = subprocess.run([sys.executable, "-I", str(FORGE_CHECK), "--raiz", str(self.repo), "brief", "gerar", "--pedido", str(self.pedido),
                            "--destino", destino, "--volta", self.rel_anterior, "--ref", "melhoria/x"],
                           capture_output=True, text=True, env=env, timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("${", r.stdout)  # ataque 5: nenhum `${` em parte alguma do brief da volta
        linhas = re.findall(r"^- PQ-\d+ \(cmd, do autor\): `forge-check entrega .*$", r.stdout, re.M)
        self.assertEqual(len(linhas), 1, r.stdout)
        return r.stdout if brief else linhas[0]

    def test_entregar_cria_os_logs_e_a_conferencia_aceita(self):
        """O Entregar da volta nomeia os logs do PQ: a conferência do brief recusa o PQ que lê em /tmp/<pasta>/ o que o Entregar
        não cria (EJ 96), e o brief gerado e preenchido passa nela com o TMPDIR numa subpasta de /tmp."""
        pasta = str(self.tmp)
        saida = self.volta_com(pasta, brief=True)
        entregar = saida.split("## Entregar (volta 1)")[1].split("## Fora do escopo")[0]
        nome = "pedido-sintetico-melhoria-x-dev-exemplo.log"
        self.assertIn(f"- grave a rodada de mutantes em {pasta}/forge-mutantes-{nome} e a de pronto em {pasta}/forge-pronto-{nome} ", entregar)
        rc, conferencia = self.conferir(self.preenchido(saida))
        self.assertEqual(rc, 0, conferencia)

    def test_tmpdir_seguro_da_logs_por_pedido_branch_e_papel(self):
        pasta = str(self.tmp / "t")
        linha = self.volta_com(pasta)
        self.assertIn(f" --mutantes {pasta}/forge-mutantes-pedido-sintetico-melhoria-x-dev-exemplo.log"
                      f" --pronto {pasta}/forge-pronto-pedido-sintetico-melhoria-x-dev-exemplo.log --etapa codigo --desde {self.c1}`", linha)

    def test_papeis_diferentes_tem_logs_diferentes(self):
        pasta = str(self.tmp)
        logs = lambda linha: set(re.findall(r"--(?:mutantes|pronto) (\S+)", linha))  # noqa: E731
        autor, outro = logs(self.volta_com(pasta)), logs(self.volta_com(pasta, "forge:qa"))
        self.assertEqual(len(autor | outro), 4)
        self.assertIn(f"{pasta}/forge-pronto-pedido-sintetico-melhoria-x-qa.log", outro)

    def test_tmpdir_fora_da_forma_cai_no_tmp(self):
        for ruim in ("", "relativo/pasta", "/r $(id)"):
            with self.subTest(tmpdir=ruim):
                self.assertIn(" --mutantes /tmp/forge-mutantes-pedido-sintetico-melhoria-x-dev-exemplo.log", self.volta_com(ruim))

    def test_papel_fora_da_forma_vira_autor(self):
        self.assertIn(f"{self.tmp}/forge-mutantes-pedido-sintetico-melhoria-x-autor.log", self.volta_com(str(self.tmp), "forge:-x"))


for _nome in [n for n in dir(vd.BriefDeVolta) if n.startswith("test")]:
    setattr(VoltaPorAgente, _nome, None)  # só os ataques desta classe; os de BriefDeVolta rodam no módulo dele


if __name__ == "__main__":
    unittest.main()
