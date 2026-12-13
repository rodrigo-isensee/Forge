"""E1.1807 (v049, cartão ENTREGA-MODELO-DE-AMEACAS-COMO-PARECER, 1ª parte): o predicado único `e_parecer` em
bin/forge_pareceres.py, e o bin/forge-changelog usando o mesmo objeto, sem cópia própria."""
import importlib.machinery
import importlib.util
import os
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BIN = RAIZ / "bin"


def carregar(nome, arquivo):
    carregador = importlib.machinery.SourceFileLoader(nome, str(arquivo))
    spec = importlib.util.spec_from_loader(nome, carregador)
    modulo = importlib.util.module_from_spec(spec)
    antes, sys.dont_write_bytecode = sys.dont_write_bytecode, True  # sem .pyc do script sem extensão em bin/__pycache__
    try:
        carregador.exec_module(modulo)
    finally:
        sys.dont_write_bytecode = antes
    return modulo


sys.path.insert(0, str(BIN))
try:
    pareceres = carregar("forge_pareceres", BIN / "forge_pareceres.py")
finally:
    sys.path.pop(0)
sys.path.insert(0, str(RAIZ / "tests"))
try:
    import test_changelog as changelog_testes  # noqa: E402 - o mesmo repositório falso do teste do forge-changelog
finally:
    sys.path.pop(0)


class Predicado(unittest.TestCase):
    def test_md_nas_quatro_pastas_e_parecer(self):
        for caminho in ("docs/reviews/x.md", "docs/qa/x.md", "docs/security/x.md", "docs/devops/x.md"):
            with self.subTest(caminho=caminho):
                self.assertTrue(pareceres.e_parecer(caminho))

    def test_subpasta_comum_e_pasta_com_underline_seguem_parecer(self):
        """Como o `forge-changelog` hoje (tests/test_changelog.py, `docs/qa/_x/a.md`): só o nome do arquivo com `_` é modelo."""
        for caminho in ("docs/qa/_x/a.md", "docs/security/sub/x.md", "docs/reviews/ameacas/x.md",
                        "docs/security/ameacas-v049.md", "docs/security/aceites.md"):
            with self.subTest(caminho=caminho):
                self.assertTrue(pareceres.e_parecer(caminho))

    def test_ameacas_e_aceites_de_security_nao_sao_parecer(self):
        for caminho in ("docs/security/ameacas/x.md", "docs/security/aceites/x.md", "docs/security/ameacas/sub/x.md"):
            with self.subTest(caminho=caminho):
                self.assertFalse(pareceres.e_parecer(caminho))

    def test_modelo_com_underline_nao_e_parecer(self):
        for caminho in ("docs/reviews/_modelo.md", "docs/qa/_modelo.md", "docs/security/_modelo.md", "docs/devops/_x.md"):
            with self.subTest(caminho=caminho):
                self.assertFalse(pareceres.e_parecer(caminho))

    def test_fora_das_pastas_nao_e_parecer(self):
        for caminho in ("docs/x.md", "docs/ux/x.md", "docs/reviewsx/a.md", "bin/forge-check", "docs/Reviews/x.md", ""):
            with self.subTest(caminho=caminho):
                self.assertFalse(pareceres.e_parecer(caminho))

    def test_a1_ponto_ponto_e_segmento_vazio_nao_passam(self):
        """A1: `..` (ou `.`, `//`, `/` no início, `\\`) que leva a outra pasta não ganha a isenção pelo prefixo."""
        for caminho in ("docs/reviews/../security/ameacas/x.md", "docs/security/ameacas/../../reviews/x.md",
                        "docs/reviews/../../bin/forge-check", "docs/qa/./x.md", "docs/qa//x.md", "/docs/qa/x.md",
                        "docs/qa/..", "docs/qa/..\\..\\bin\\x"):
            with self.subTest(caminho=caminho):
                self.assertFalse(pareceres.e_parecer(caminho))

    def test_a1_ligacao_simbolica_na_cadeia_nao_passa(self):
        """A1: com a raiz, o arquivo ou uma pasta do caminho que é ligação simbólica não é parecer."""
        with tempfile.TemporaryDirectory() as t:
            raiz = Path(t)
            (raiz / "docs/security/ameacas").mkdir(parents=True)
            (raiz / "docs/reviews").mkdir(parents=True)
            (raiz / "docs/security/ameacas/m.md").write_text("x\n", encoding="utf-8")
            (raiz / "docs/reviews/comum.md").write_text("x\n", encoding="utf-8")
            os.symlink("../security/ameacas/m.md", raiz / "docs/reviews/link.md")
            os.symlink("../security/ameacas", raiz / "docs/qa", target_is_directory=True)
            self.assertTrue(pareceres.e_parecer("docs/reviews/comum.md", raiz))
            self.assertTrue(pareceres.e_parecer("docs/reviews/apagado.md", raiz))
            self.assertFalse(pareceres.e_parecer("docs/reviews/link.md", raiz))
            self.assertFalse(pareceres.e_parecer("docs/qa/m.md", raiz))
            self.assertTrue(pareceres.e_parecer("docs/reviews/link.md"))  # sem a raiz, só o nome conta

    def test_a2_prefixo_parecido_de_ameacas_ou_aceites_nao_passa(self):
        for caminho in ("docs/security/ameacas-x/a.md", "docs/security/ameacasx/a.md", "docs/security/aceites2/a.md"):
            with self.subTest(caminho=caminho):
                self.assertFalse(pareceres.e_parecer(caminho))

    def test_a3_caixa_diferente_de_ameacas_ou_aceites_nao_passa(self):
        for caminho in ("docs/security/Ameacas/x.md", "docs/security/AMEACAS/x.md", "docs/security/Aceites/x.md"):
            with self.subTest(caminho=caminho):
                self.assertFalse(pareceres.e_parecer(caminho))


class ChangelogUsaOPredicado(unittest.TestCase):
    def test_forge_changelog_usa_o_mesmo_objeto(self):
        changelog = carregar("forge_changelog_sob_teste", BIN / "forge-changelog")
        self.assertEqual(changelog.e_parecer.__module__, "forge_pareceres")
        self.assertFalse(changelog.e_parecer("docs/security/Ameacas/x.md"))


class ConferirComLigacao(changelog_testes.Base):
    """A1 no `forge-changelog conferir` (subprocesso com `-I`, ambiente do CI limpo): a ligação simbólica em docs/reviews/
    para um arquivo de fora exige fragmento; o parecer comum segue isento."""

    def conferir(self):
        return changelog_testes.forge_changelog(self.dir, "conferir", "--base", "develop")

    def test_ligacao_simbolica_em_docs_reviews_exige_fragmento(self):
        (self.dir / "docs" / "reviews").mkdir(parents=True)
        os.symlink("../../agents/a.md", self.dir / "docs" / "reviews" / "link.md")
        self.commitar()
        r = self.conferir()
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("fragmento novo", r.stdout + r.stderr)

    def test_parecer_comum_segue_isento(self):
        (self.dir / "docs" / "reviews").mkdir(parents=True)
        (self.dir / "docs" / "reviews" / "x.md").write_text("x\n", encoding="utf-8")
        self.commitar()
        r = self.conferir()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("só de parecer", r.stdout)


if __name__ == "__main__":
    unittest.main()
