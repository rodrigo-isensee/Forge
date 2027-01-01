"""FECHAR-DEFEITOS-TRIADOS, F5 a F7 (v052 E900.1573): o `bin/forge-fechar` para dizendo o passo certo, lê a configuração do git como o git
a lê e busca os pareceres do pedido na pasta de `--raiz-pedidos`.

Reaproveita os ambientes de `test_fechar` e vizinhos (repositório temporário, `gh`, `git` e `forge-check` falsos).
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (os módulos, não as classes: a classe seria coletada de novo aqui)
import test_fechar_busca_pareceres as busca  # noqa: E402
import test_fechar_marca_sem_worktree as marca  # noqa: E402

COBRE = ("bin/forge-fechar",)


class RecusaDoP2(base.AmbienteFechar, unittest.TestCase):
    """F5: o P2 do --promover e o 1c do item usam a mesma conferência; cada recusa diz o seu passo e o que fazer nele."""
    fechar = base.Fechar.fechar

    def assert_parou_no_p2(self, r, trecho):
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn(f"parou no passo P2: {trecho}", r.stderr)
        self.assertNotIn("passo 1c", r.stderr)
        self.assertNotIn("antes de mesclar outra branch", r.stderr)
        self.assertNotIn("[P3]", r.stdout)

    def real(self, *extra, **env):
        (self.proj / ".claude-plugin" / "plugin.json").write_text('{\n  "name": "forge",\n  "version": "0.9.0"\n}\n')
        self.git("commit", "-q", "--allow-empty", "-am", "chore(release): 0.9.0")
        self.git("push", "-q", "origin", "develop")
        return self.fechar("release-0.9.0", "--promover", self.git("rev-parse", "HEAD"), *(extra or ("--espera", "0")), **env)

    def promover(self, **env):
        return self.real("--dry-run", **env)

    def test_recusa_diz_p2_e_o_que_fazer_na_promocao(self):
        for modo, rodar in (("real", self.real), ("ensaio", self.promover)):
            with self.subTest(modo=modo):
                r = rodar(PROMOVER_RC="1", PROMOVER_SAIDA="falta a retro da 0.9.0")
                self.assert_parou_no_p2(r, "a árvore que entra na homolog não é promovível (rc 1")
                self.assertIn("falta a retro da 0.9.0\n", r.stderr)
                self.assertIn("\ncorrija na develop, por PR,", r.stderr)
                self.assertEqual("--dry-run: conferido contra" in r.stderr, modo == "ensaio")

    def test_script_ausente_diz_p2(self):
        for modo, rodar in (("real", self.real), ("ensaio", self.promover)):
            with self.subTest(modo=modo):
                self.assert_parou_no_p2(rodar(FORGE_PROMOVER=str(self.tmp / "nao-existe.py")), "não achei")

    def test_recusa_do_item_segue_no_1c_com_o_texto_dele(self):
        for extra in ((), ("--dry-run",)):
            with self.subTest(extra=extra):
                r = self.fechar("p1", "--ref", "melhoria/x", *extra, PROMOVER_RC="1")
                self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
                self.assertIn("parou no passo 1c: a árvore ", r.stderr)
                self.assertIn("promova-a (scripts/promover-homolog.py) antes de mesclar outra branch (R-FLUXO)", r.stderr)
                self.assertNotIn("P2", r.stderr)


class GanchoDaMarca(unittest.TestCase):
    """F6: a cópia da marca só conta o core.hooksPath dos arquivos que o git lê; o hook que vale na cópia de quem roda vale na da marca."""
    M = marca.MarcaSemWorktree
    setUp, tearDown, git, fechar, chamadas = M.setUp, M.tearDown, M.git, M.fechar, M.chamadas
    versao, fragmentos, gancho_em = M.versao, M.fragmentos, M.gancho_em
    sobras, gancho_roda_na_marca = M.sobras, M.gancho_roda_na_marca

    def do_sistema(self, ganchos):
        arquivo = self.tmp / "sistema.cfg"
        arquivo.write_text(f"[core]\n\thooksPath = {ganchos}\n", encoding="utf-8")
        self.env["GIT_CONFIG_SYSTEM"] = str(arquivo)

    def test_arquivo_do_sistema_ignorado_nao_tira_o_gancho(self):
        self.env["GIT_CONFIG_NOSYSTEM"] = "1"
        self.do_sistema(self.tmp / "sem-ganchos")
        self.gancho_em(self.proj / ".git" / "hooks")
        self.gancho_roda_na_marca()

    def test_arquivo_do_sistema_lido_vale_na_marca(self):
        self.env["GIT_CONFIG_NOSYSTEM"] = "0"
        self.do_sistema(self.gancho_em(self.tmp / "ganchos-sis"))
        self.gancho_roda_na_marca()

    def test_segundo_arquivo_global_vale_na_marca(self):  # o --global lê só o ~/.gitconfig; o git lê também o do XDG
        (self.tmp / ".gitconfig").write_text(Path(self.env.pop("GIT_CONFIG_GLOBAL")).read_text(encoding="utf-8"), encoding="utf-8")
        xdg = self.tmp / "xdg" / "git"
        xdg.mkdir(parents=True)
        (xdg / "config").write_text(f"[core]\n\thooksPath = {self.gancho_em(self.tmp / 'ganchos-xdg')}\n", encoding="utf-8")
        self.env["XDG_CONFIG_HOME"] = str(xdg.parent)
        self.gancho_roda_na_marca()


class PedidoNaRaizPedida(unittest.TestCase):
    """F7: a busca dos pareceres citados procura o pedido primeiro na pasta de --raiz-pedidos, na mesma ordem do forge-check."""
    B = busca.FecharBuscaPareceres
    setUp, tearDown, git, fechar, chamadas, pedido, le = B.setUp, B.tearDown, B.git, B.fechar, B.chamadas, B.pedido, B.le

    def fechar_com_raiz(self, raiz):
        r = self.fechar("p1", "--ref", "melhoria/x", "--raiz-pedidos", str(raiz))
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        return r

    def test_pedido_da_raiz_pedida_vence_o_da_pasta_de_controle(self):
        raiz = self.tmp / "pasta dos pedidos"
        self.pedido(self.a, pasta=raiz)
        self.pedido(busca.INEXISTENTE)
        r = self.fechar_com_raiz(raiz)
        self.assertTrue(self.le(self.a), r.stderr)
        self.assertNotIn(busca.INEXISTENTE, r.stderr)

    def test_raiz_sem_o_pedido_segue_na_pasta_de_controle(self):
        raiz = self.tmp / "vazia"
        raiz.mkdir()
        self.pedido(self.a)
        r = self.fechar_com_raiz(raiz)
        self.assertTrue(self.le(self.a), r.stderr)


if __name__ == "__main__":
    unittest.main()
