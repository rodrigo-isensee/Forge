"""O apoio `trocar` (TROCAR-QUE-FALHA, v052 E900.700): troca como o `str.replace` e falha quando o trecho não existe."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from trocar_texto import trocar  # noqa: E402


class Trocar(unittest.TestCase):
    def test_troca_como_o_replace(self):
        self.assertEqual(trocar("a b a", "a", "c"), "c b c")
        self.assertEqual(trocar("a b a", "a", "c", 1), "c b a")
        self.assertEqual(trocar("a b", " b", ""), "a")
        self.assertEqual(trocar(b"a b", b"b", b"c"), b"a c")

    def test_trecho_ausente_falha_e_diz_qual(self):
        with self.assertRaises(AssertionError) as erro:
            trocar("Etapa: codigo\n", "Etapa: qa\n", "Etapa: review\n")
        self.assertIn("o trecho não existe no texto", str(erro.exception))
        self.assertIn(repr("Etapa: qa\n"), str(erro.exception))

    def test_trecho_vazio_falha(self):  # o replace com "" casa sempre e põe o novo entre todas as letras
        with self.assertRaises(AssertionError) as erro:
            trocar("abc", "", "x")
        self.assertIn("trecho vazio", str(erro.exception))


if __name__ == "__main__":
    unittest.main()
