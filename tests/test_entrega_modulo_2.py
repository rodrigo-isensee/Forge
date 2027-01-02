"""DIVIDIR-FORGE-CHECK-EM-MODULOS, E4 (v052 E900.2060): `le_a_pasta_de_casos` em bin/forge_check_entrega.py, chamada pelo `forge-check`.

Cada caso decide um operando das condições movidas; os de antes seguem em `test_forge_check_entrega`."""
import contextlib
import io
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from test_selo_e_entrega import fc  # noqa: E402

COBRE = ("bin/forge_check_entrega.py",)
ANCORA = 'F = Path(__file__).parent / "hooks"\n'


class LeAPasta(unittest.TestCase):
    def confere(self, esperado, *fontes):
        for fonte in fontes:
            with self.subTest(fonte=fonte):
                self.assertIs(fc.le_a_pasta_de_casos(fonte, "pesado"), esperado)

    def test_ancora_e_a_pasta_ou_o_que_esta_dentro(self):
        self.confere(True, ANCORA + 'P = F / "pesado"\n')
        self.confere(True, ANCORA + 'P = F / "pesado/a.json"\n')

    def test_ancora_com_outra_pasta_ou_sem_texto(self):
        self.confere(False, ANCORA + 'P = F / "vigia"\n', ANCORA + "P = F / nome\n")

    def test_glob_de_todas_e_da_pasta(self):
        self.confere(True, ANCORA + 'P = F.glob("*/*.json")\n')
        self.confere(True, ANCORA + 'P = F.rglob("pesado/*.json")\n')

    def test_chamada_que_nao_e_glob_com_texto(self):
        self.confere(False, ANCORA + 'P = F.joinpath("pesado")\n', ANCORA + "P = F.glob()\n", "x = f()\n")

    def test_so_a_barra_junta(self):
        self.confere(False, 'P = (Path(__file__).parent + "hooks") / "pesado"\n', ANCORA + 'P = F + "pesado"\n')

    def test_so_o_parent_do_proprio_arquivo(self):
        self.confere(False, 'P = Path(__file__).name / "hooks" / "pesado"\n', 'P = Path(tmp).parent / "hooks" / "pesado"\n',
                     'P = tmp.parent / "hooks" / "pesado"\n')

    def test_so_a_pasta_hooks_de_tests(self):
        self.confere(False, 'P = Path(__file__).parent / "docs" / "pesado"\n', 'P = RAIZ / "hooks" / "pesado"\n')

    def test_so_a_atribuicao_a_um_nome_so(self):
        self.confere(False, 'F = G = Path(__file__).parent / "hooks"\nP = F / "pesado"\n',
                     'a.b = Path(__file__).parent / "hooks"\nP = a.b / "pesado"\n')


class ModuloAusente(unittest.TestCase):
    def test_sem_o_modulo_ao_lado_sai_com_2(self):
        saida = io.StringIO()
        with mock.patch.dict(sys.modules, {"forge_check_entrega": None}), contextlib.redirect_stdout(saida), \
                self.assertRaises(SystemExit) as saiu:
            fc.le_a_pasta_de_casos(ANCORA, "pesado")
        self.assertEqual(saiu.exception.code, 2)
        self.assertEqual(saida.getvalue(), "forge-check: bin/forge_check_entrega.py ausente ao lado do forge-check; nada feito\n")


if __name__ == "__main__":
    unittest.main()
