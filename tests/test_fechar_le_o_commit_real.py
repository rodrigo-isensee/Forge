"""v052 E900.1139: o passo 3b do `forge-fechar` lê a lista fechada no commit da develop como o servidor o tem; a troca de objeto
(`git replace`) feita só na cópia local não muda a resposta. Ambiente de brinquedo do `test_fechar_agregado`."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar_agregado as ta  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)

COBRE = ("bin/forge-fechar",)


class FecharLeOCommitReal(unittest.TestCase):
    """Com a lista no servidor, o agregado decide; sem ela, o passo não roda. A troca local não muda nenhum dos dois."""
    setUp, tearDown, git = ta.FecharAgregado.setUp, ta.FecharAgregado.tearDown, ta.FecharAgregado.git
    fechar, chamadas = ta.FecharAgregado.fechar, ta.FecharAgregado.chamadas
    com_a_lista, merge = ta.FecharAgregado.com_a_lista, ta.FecharAgregado.merge

    def trocar(self, objeto, por):
        """A troca local, com a prova de que o git desta cópia a segue: sem isso o teste passaria sem provar nada."""
        real = self.git("--no-replace-objects", "cat-file", "-p", objeto)
        self.git("replace", objeto, por)
        self.assertNotEqual(self.git("cat-file", "-p", objeto), real)

    def assert_para_no_agregado(self):
        (self.estado / "agregar_rc").write_text("1")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo 3b: o agregado pareceres não ficou success", r.stderr)
        self.assertEqual(self.merge(), "")

    def test_sem_troca_a_lista_do_servidor_vale(self):
        self.com_a_lista()
        self.assert_para_no_agregado()

    def test_troca_do_commit_nao_esconde_a_lista(self):
        self.com_a_lista()
        sem = self.git("commit-tree", "develop~1^{tree}", "-p", "develop~1", "-m", "sem a lista")
        self.trocar(self.git("rev-parse", "develop"), sem)
        self.assert_para_no_agregado()

    def test_troca_da_arvore_nao_esconde_a_lista(self):
        self.com_a_lista()
        self.trocar(self.git("rev-parse", "develop^{tree}"), self.git("rev-parse", "develop~1^{tree}"))
        self.assert_para_no_agregado()

    def test_troca_que_poe_a_lista_nao_liga_o_passo(self):
        """O outro lado: sem a lista no servidor, o passo segue sem rodar (o agregado de verdade, ali, sai dormente com 0)."""
        real = self.git("rev-parse", "develop")
        blob = self.git("hash-object", "-w", "a")
        self.git("update-index", "--add", "--cacheinfo", f"100644,{blob},.github/pareceres-lista-fechada.json")
        com = self.git("commit-tree", self.git("write-tree"), "-m", "com a lista")
        self.git("reset", "-q")
        self.trocar(real, com)
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertFalse([c for c in self.chamadas() if "parecer agregar" in c], r.stderr + r.stdout)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertNotIn("--body", self.merge())


if __name__ == "__main__":
    unittest.main()
