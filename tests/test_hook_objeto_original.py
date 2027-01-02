"""v052 E900.1878: o hook `conformidade` lê a lista fechada no objeto original do git, como o remoto o tem. De ponta a
ponta: o hook de verdade num subprocesso, num repositório temporário."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
import test_conformidade_pareceres as base  # noqa: E402  (o módulo: a classe importada rodaria aqui de novo)

COBRE = ("hooks/conformidade.py",)


class ObjetoOriginal(base.NoTerminal):
    """A virada já chegou à `develop` do `origin` e ao `HEAD`; cada caso muda só o que a cópia mostra."""

    LISTA, ITENS = base.ParecerDeItem.LISTA, base.ParecerDeItem.ITENS[:1]
    git, write = base.ParecerDeItem.git, base.ParecerDeItem.write
    barra_write, libera_write = base.ParecerDeItem.barra_write, base.ParecerDeItem.libera_write

    def setUp(self):
        super().setUp()
        (self.repo / self.LISTA).parent.mkdir()
        (self.repo / self.LISTA).write_text('{"prs": [7]}\n', encoding="utf-8")
        self.git("add", self.LISTA)
        self.git("commit", "-q", "-m", "lista")
        self.git("update-ref", "refs/remotes/origin/develop", "HEAD")

    def trocar(self, parte, de, por):
        """A `parte` do commit `de` aparece na cópia como a do commit `por`; a leitura comum do git confirma a troca."""
        self.git("replace", self.git("rev-parse", f"{de}{parte}"), self.git("rev-parse", f"{por}{parte}"))

    def na_copia(self):
        return self.git("ls-tree", "--name-only", "HEAD", "--", self.LISTA)

    def test_objeto_trocado_nao_esconde_a_lista(self):
        for parte in ("^{commit}", "^{tree}"):
            with self.subTest(parte=parte):
                self.trocar(parte, "HEAD", "HEAD~1")
                self.assertEqual(self.na_copia(), "")
                self.barra_write(self.ITENS)
                self.git("replace", "-d", self.git("--no-replace-objects", "rev-parse", f"HEAD{parte}"))
                self.assertEqual(self.na_copia(), self.LISTA)

    def test_enxerto_nao_esconde_a_lista(self):
        enxertos = self.repo / ".git" / "info" / "grafts"
        enxertos.parent.mkdir(exist_ok=True)
        enxertos.write_text(self.git("rev-parse", "HEAD") + "\n", encoding="utf-8")
        self.assertEqual(self.git("rev-list", "--count", "HEAD"), "1")
        self.barra_write(self.ITENS)

    def test_objeto_trocado_nao_inventa_a_lista(self):
        """O outro lado da mesma regra: sem a lista no commit original, a virada não chegou e a recusa dorme."""
        self.trocar("^{commit}", "HEAD~1", "HEAD")
        com_a_lista = self.git("--no-replace-objects", "rev-parse", "HEAD")
        self.git("update-ref", "refs/remotes/origin/develop", f"{com_a_lista}~1")
        self.git("update-ref", "HEAD", f"{com_a_lista}~1")
        self.assertEqual(self.na_copia(), self.LISTA)
        self.libera_write(self.ITENS)


if __name__ == "__main__":
    unittest.main()
