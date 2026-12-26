"""O `forge atualizar` que dá certo repete o aviso do `forge-upgrade` sobre submódulo em outro commit (ATUALIZAR-AVISO-DO-SUBMODULO).
O caso: a `develop` do remoto registra um commit novo do submódulo e a pasta dele segue no antigo; o `forge salvar` gravaria o antigo.
Mesmo ambiente sem rede de `test_atualizar` (Base)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from test_atualizar import ATUALIZAR, Base  # noqa: E402

COBRE = ("bin/forge-atualizar",)

AVISO = "atenção  submódulo em outro commit, que não entrou nesta branch: peca-anexa."


class AvisoDoSubmodulo(Base):
    def registrar_commit_do_submodulo(self, texto):
        pasta = self.proj / "peca-anexa"
        self.escrever("peca-anexa/peca.txt", texto)
        self.git("add", "-A", cwd=pasta)
        self.git("commit", "-q", "-m", f"peça {texto.strip()}", cwd=pasta)
        self.git("add", "peca-anexa")
        self.git("commit", "-q", "-m", f"chore: submódulo {texto.strip()}")
        return self.git("rev-parse", "HEAD", cwd=pasta)

    def submodulo_atrasado(self):
        """Tudo salvo no começo; a `develop` do remoto já registra o commit novo e a pasta do submódulo está no antigo."""
        (self.proj / "peca-anexa").mkdir()
        self.git("init", "-q", "-b", "main", cwd=self.proj / "peca-anexa")
        antigo = self.registrar_commit_do_submodulo("um\n")
        self.git("branch", "-f", "develop", "HEAD")
        self.registrar_commit_do_submodulo("dois\n")
        self.git("push", "-q", "origin", "HEAD:develop")
        self.git("reset", "-q", "--hard", "HEAD~1")
        self.git("checkout", "-q", antigo, cwd=self.proj / "peca-anexa")
        self.assertEqual(self.git("status", "--porcelain"), "", "pré-condição: tudo salvo")

    def assertSoOAviso(self, saida):
        self.assertEqual(saida.count(AVISO), 1, saida)
        self.assertIn("git submodule update", saida)
        self.assertNotIn("Pronto na branch", saida, "o resto da saída do forge-upgrade segue escondido")

    def test_submodulo_em_outro_commit_mostra_o_aviso_com_o_nome(self):
        self.publicar("9.9.0")
        self.submodulo_atrasado()
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertIn("Pronto: o Forge está na versão 9.9.0", saida)
        self.assertSoOAviso(saida)

    def test_problema_novo_do_doutor_mostra_o_aviso_e_o_achado(self):
        self.publicar("9.9.2", falha="doutor")
        self.submodulo_atrasado()
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s", "n"])
        self.assertEqual(codigo, 1, saida)
        self.assertIn("problema novo do doutor", saida)
        self.assertSoOAviso(saida)

    def test_sem_submodulo_nao_mostra_aviso(self):
        self.publicar("9.9.0")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 0, saida)
        self.assertNotIn("submódulo", saida)
        self.assertNotIn("Pronto na branch", saida)


if __name__ == "__main__":
    unittest.main()
