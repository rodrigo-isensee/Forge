"""`forge-changelog release <versão> <data>` imprime as entradas gravadas na seção, além dos fragmentos (I-257)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from test_changelog import Base, forge_changelog  # noqa: E402


class ReleaseContagens(Base):
    def fragmento(self, nome, texto):
        (self.dir / "changelog.d").mkdir(exist_ok=True)
        (self.dir / "changelog.d" / nome).write_text(texto, encoding="utf-8")

    def nao_publicado(self, linhas):
        caminho = self.dir / "CHANGELOG.md"
        texto = caminho.read_text(encoding="utf-8")
        caminho.write_text(texto.replace("## [Não publicado]\n", "## [Não publicado]\n" + linhas), encoding="utf-8")

    def release(self):
        r = forge_changelog(self.dir, "release", "0.2.0", "2026-02-02")
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_dois_fragmentos_com_tres_entradas_contam_as_duas_coisas(self):
        self.fragmento("a.md", "### Adicionado\n- um\n- dois\n")
        self.fragmento("b.md", "### Corrigido\n- três\n")
        saida = self.release()
        self.assertIn("2 fragmento(s)", saida)
        self.assertIn("3 entrada(s)", saida)

    def test_linha_antiga_de_nao_publicado_conta_como_entrada(self):
        self.nao_publicado("- antiga\n")
        self.fragmento("a.md", "### Adicionado\n- nova\n")
        saida = self.release()
        self.assertIn("1 fragmento(s)", saida)
        self.assertIn("2 entrada(s)", saida)

    def test_linha_de_continuacao_conta_com_a_entrada_anterior(self):
        self.fragmento("a.md", "### Adicionado\n- uma entrada\n  que continua aqui\n")
        saida = self.release()
        self.assertIn("1 entrada(s)", saida)
        self.assertNotIn("2 entrada(s)", saida)

    def test_frase_antiga_fica_e_o_changelog_gravado_nao_muda(self):
        self.fragmento("a.md", "### Adicionado\n- **Item:** faz x\n  e continua\n")
        saida = self.release()
        self.assertIn("[0.2.0]: 1 fragmento(s) juntado(s) e apagado(s)", saida)
        esperado = ("# Changelog\n\nFormato.\n\n## [Não publicado]\n\n## [0.2.0] - 2026-02-02\n### Adicionado\n"
                    "- **Item:** faz x\n  e continua\n\n## [0.1.0] - 2026-01-01\n### Adicionado\n- **Antigo:** x\n")
        self.assertEqual((self.dir / "CHANGELOG.md").read_text(encoding="utf-8"), esperado)

    def test_anexar_fica_com_a_saida_de_hoje(self):
        self.fragmento("a.md", "### Adicionado\n- tardio\n")
        r = forge_changelog(self.dir, "release", "--anexar", "0.1.0")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.splitlines()[0],
                         "[0.1.0]: 1 fragmento(s) anexado(s) à entrada existente e apagado(s)")
        self.assertNotIn("entrada(s)", r.stdout)


if __name__ == "__main__":
    unittest.main()
