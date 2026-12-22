"""E1.3270 (v049): o que o hook conformidade deixou de refazer por arquivo e por comando decide o mesmo que antes.

O teste do orçamento de heredocs (`test_muitos_heredocs_recusam_dentro_do_orcamento`) caía no CI por carga; o hook passou a
pular o laço das regras de caminho quando nenhuma pode achar o arquivo (`alguma_regra_alcanca`), a ler `.forge/versao` uma
vez por decisão (`raiz_e_projeto`) e a reaproveitar os alvos já resolvidos (`pastas_do_curinga`). Aqui, cada atalho diante
do caminho longo: o veredito de `caminho_barrado` com o filtro é o mesmo do laço inteiro, caminho a caminho."""
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HOOKS = Path(__file__).resolve().parent.parent / "hooks"
if str(HOOKS) not in sys.path:
    sys.path.insert(0, str(HOOKS))
import conformidade  # noqa: E402


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(os.path.realpath(tempfile.mkdtemp(prefix="custo-conformidade-")))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.raiz, self.home, self.outro = self.tmp / "projeto", self.tmp / "home", self.tmp / "outro"
        self.principal = self.tmp / "principal"  # a cópia principal; a raiz é uma worktree dela (`diretorio_comum`)
        vinculo = self.principal / ".git" / "worktrees" / "projeto"
        for pasta in (self.raiz / "src", self.home, self.outro / ".git", vinculo):
            pasta.mkdir(parents=True)
        (self.raiz / ".git").write_text(f"gitdir: {vinculo}\n", encoding="utf-8")
        (vinculo / "gitdir").write_text(f"{self.raiz / '.git'}\n", encoding="utf-8")
        (vinculo / "commondir").write_text("../..\n", encoding="utf-8")
        home = mock.patch.object(conformidade.Path, "home", staticmethod(lambda: self.home))
        home.start()
        self.addCleanup(home.stop)

    def guarda(self, papel="dev", pol=None):
        return conformidade.Guarda(mock.Mock(raiz=self.raiz), pol or conformidade.politica(), papel)


class FiltroDasRegras(Base):
    """`caminho_barrado` com o filtro e com o laço inteiro (`alguma_regra_alcanca` sempre True) dão o mesmo veredito."""

    def caminhos(self):
        return {
            "solto": self.raiz / "f0",
            "src": self.raiz / "src" / "app.js",
            "pedido": self.raiz / "docs" / "pedidos" / "x.md",  # regra do projeto com `quem` (âncora, sem trecho)
            "githooks": self.raiz / ".githooks" / "pre-push",
            "regras": self.raiz / "docs" / "regras" / "x.md",  # `so_forge`
            "git de outro": self.outro / ".git" / "config",  # fora da raiz: só pelo trecho de `em_qualquer_lugar`
            "maquina": self.home / ".forge" / "maquina" / "x",  # regra do home sem trecho do projeto
            "claude do home": self.home / ".claude" / "settings.json",
            "ordens da principal": self.principal / ".forge" / "ordens" / "x",  # `PELA_COPIA_PRINCIPAL`
        }

    def vereditos(self, forge, filtro=True):
        with mock.patch.object(conformidade, "tem_manifesto_do_forge", return_value=forge):
            if filtro:
                guarda = self.guarda()
                return {nome: guarda.caminho_barrado(p) for nome, p in self.caminhos().items()}
            with mock.patch.object(conformidade.Guarda, "alguma_regra_alcanca", return_value=True):
                guarda = self.guarda()
                return {nome: guarda.caminho_barrado(p) for nome, p in self.caminhos().items()}

    def test_o_filtro_decide_como_o_laco_inteiro(self):
        for forge in (True, False):
            with self.subTest(forge=forge):
                com, sem = self.vereditos(forge), self.vereditos(forge, filtro=False)
                self.assertEqual(com, sem)
                barrados = {nome for nome, achado in sem.items() if achado}
                esperados = ({"pedido", "githooks", "git de outro", "maquina", "claude do home", "ordens da principal"}
                             | ({"regras"} if forge else set()))
                self.assertEqual(barrados, esperados, "o controle: o laço inteiro barra estes")

    def test_o_filtro_so_pula_o_que_nenhuma_regra_acha(self):
        with mock.patch.object(conformidade, "tem_manifesto_do_forge", return_value=True):
            guarda = self.guarda()
            self.assertFalse(guarda.alguma_regra_alcanca((self.raiz / "f0").as_posix(), ["f0"], []))
            for rel in ("docs/pedidos/x.md", "docs/regras/x.md", ".githooks/pre-push"):
                self.assertTrue(guarda.alguma_regra_alcanca((self.raiz / rel).as_posix(), [rel], []), rel)
            self.assertTrue(guarda.alguma_regra_alcanca((self.outro / ".git" / "config").as_posix(), [], []))
            self.assertTrue(guarda.alguma_regra_alcanca((self.principal / ".forge" / "ordens" / "x").as_posix(), [], []))
            self.assertTrue(guarda.alguma_regra_alcanca((self.home / ".forge" / "maquina" / "x").as_posix(), [],
                                                        ["~/.forge/maquina/x"]))

    def test_so_forge_fora_do_forge_nao_entra_no_filtro(self):
        with mock.patch.object(conformidade, "tem_manifesto_do_forge", return_value=False):
            guarda = self.guarda()
            self.assertFalse(guarda.alguma_regra_alcanca((self.raiz / "docs" / "regras" / "x.md").as_posix(),
                                                         ["docs/regras/x.md"], []))
            self.assertFalse(guarda.alguma_regra_alcanca((self.raiz / "f0").as_posix(), ["f0"], []))
            self.assertTrue(guarda.alguma_regra_alcanca((self.raiz / "docs" / "pedidos" / "x.md").as_posix(),
                                                        ["docs/pedidos/x.md"], []))

    def test_so_forge_do_home_vale_fora_do_forge_como_no_laco(self):
        """A1 do review e da segurança (v049): a regra `so_forge` de `~/` barra fora do Forge com o filtro e sem ele."""
        pol = conformidade.politica()
        pol["caminhos"].append({"caminho": "~/.sonda/", "quem": [], "motivo": "sonda", "so_forge": True})
        alvo = self.home / ".sonda" / "x"
        with mock.patch.object(conformidade, "tem_manifesto_do_forge", return_value=False):
            com = self.guarda(pol=pol).caminho_barrado(alvo)
            with mock.patch.object(conformidade.Guarda, "alguma_regra_alcanca", return_value=True):
                sem = self.guarda(pol=pol).caminho_barrado(alvo)
        self.assertIsNotNone(sem, "o controle: o laço inteiro barra a regra do home")
        self.assertEqual(com, sem)


class LidoUmaVezPorDecisao(Base):
    def test_raiz_e_projeto_le_o_disco_uma_vez_por_guarda(self):
        guarda = self.guarda()
        self.assertFalse(guarda.raiz_e_projeto())
        (self.raiz / ".forge").mkdir()
        (self.raiz / ".forge" / "versao").write_text("0.0.0\n", encoding="utf-8")
        self.assertFalse(guarda.raiz_e_projeto(), "a decisão já leu a raiz: o comando ainda não rodou")
        self.assertTrue(self.guarda().raiz_e_projeto(), "outra decisão lê de novo")

    def test_pastas_do_curinga_sem_os_alvos_resolve_e_com_eles_nao(self):
        guarda = self.guarda()
        self.assertEqual(guarda.pastas_do_curinga("x*", self.raiz / "src"), [self.raiz / "src", None])
        with mock.patch.object(conformidade.Guarda, "alvos_da_escrita", side_effect=AssertionError("resolveu de novo")):
            self.assertEqual(guarda.pastas_do_curinga("x*", self.raiz, alvos=[self.raiz / "src" / "x"]),
                             [self.raiz / "src", None])


if __name__ == "__main__":
    unittest.main()
