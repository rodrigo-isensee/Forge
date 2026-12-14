"""E1.1807 (v049, cartão ENTREGA-MODELO-DE-AMEACAS-COMO-PARECER, 1ª parte): o predicado único `e_parecer` em
bin/forge_pareceres.py, e o bin/forge-changelog usando o mesmo objeto, sem cópia própria."""
import importlib.machinery
import importlib.util
import os
import subprocess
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
    import forge_pareceres as pareceres  # noqa: E402
finally:
    sys.path.pop(0)
sys.path.insert(0, str(RAIZ / "tests"))
try:
    from ambiente_git import sem_manutencao  # noqa: E402
finally:
    sys.path.pop(0)


def git(cwd, *args):
    ambiente = sem_manutencao({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(cwd), "LANG": "C.UTF-8",
                               "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null", "GIT_AUTHOR_NAME": "t",
                               "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"})
    subprocess.run(["git", *args], cwd=cwd, env=ambiente, capture_output=True, text=True, check=True)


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
        for caminho in ("docs/x.md", "docs/ux/x.md", "docs/reviewsx/a.md", "bin/forge-x", "docs/Reviews/x.md", ""):
            with self.subTest(caminho=caminho):
                self.assertFalse(pareceres.e_parecer(caminho))

    def test_a1_ponto_ponto_e_segmento_vazio_nao_passam(self):
        """A1: `..` (ou `.`, `//`, `/` no início, `\\`) que leva a outra pasta não ganha a isenção pelo prefixo."""
        for caminho in ("docs/reviews/../security/ameacas/x.md", "docs/security/ameacas/../../reviews/x.md",
                        "docs/reviews/../../bin/forge-x", "docs/qa/./x.md", "docs/qa//x.md", "/docs/qa/x.md",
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


class ConferirComLigacao(unittest.TestCase):
    """A1 no `forge-changelog conferir` (subprocesso com `-I` e ambiente limpo): a ligação simbólica em docs/reviews/
    para um arquivo de fora exige fragmento; o parecer comum segue isento."""

    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.dir = Path(self._t.name)
        git(self.dir, "init", "-q", "-b", "develop")
        (self.dir / "CHANGELOG.md").write_text("# Changelog\n\n## [Não publicado]\n", encoding="utf-8")
        (self.dir / "agents").mkdir()
        (self.dir / "agents" / "a.md").write_text("a\n", encoding="utf-8")
        (self.dir / ".claude-plugin").mkdir()
        (self.dir / ".claude-plugin" / "plugin.json").write_text('{"version": "0.1.0"}\n', encoding="utf-8")
        self.commitar()
        git(self.dir, "switch", "-q", "-c", "melhoria/minha-mudanca")

    def commitar(self):
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-qm", "c")

    def conferir(self):
        ambiente = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.dir), "LANG": "C.UTF-8",
                    "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}
        return subprocess.run([sys.executable, "-I", str(BIN / "forge-changelog"), "conferir", "--base", "develop"],
                              cwd=self.dir, env=ambiente, capture_output=True, text=True, timeout=60)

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
