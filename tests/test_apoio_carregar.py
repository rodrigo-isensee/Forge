"""TESTES-LOAD-MODULE-315 (v052 E900.803): o `carregar` deixa o nome e o registro em `sys.modules` como o `load_module()` deixava."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from apoio_carregar import carregar  # noqa: E402

NOME = "apoio_carregar_de_mentira"


class Carregar(unittest.TestCase):
    def setUp(self):
        self.pasta = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.addCleanup(sys.modules.pop, NOME, None)

    def carregar(self, texto, arquivo="ferramenta"):
        (self.pasta / arquivo).write_text(texto, encoding="utf-8")
        return carregar(NOME, self.pasta / arquivo)

    def test_arquivo_sem_extensao_ganha_o_nome_pedido_e_o_registro(self):
        modulo = self.carregar("VALOR = 1\n")
        self.assertEqual((modulo.VALOR, modulo.__name__, modulo.__file__), (1, NOME, str(self.pasta / "ferramenta")))
        self.assertIs(sys.modules[NOME], modulo)

    def test_o_registro_vale_ja_durante_a_execucao(self):
        modulo = self.carregar("import sys\nEU = sys.modules[__name__]\n")
        self.assertIs(modulo.EU, modulo)

    def test_nome_ja_registrado_executa_de_novo_no_mesmo_objeto(self):
        antes = self.carregar("VALOR = 1\nSO_NO_PRIMEIRO = True\n")
        self.assertIs(self.carregar("VALOR = 2\n", "outra"), antes)
        self.assertEqual((antes.VALOR, antes.SO_NO_PRIMEIRO, antes.__file__), (2, True, str(self.pasta / "outra")))

    def test_execucao_que_falha_tira_o_modulo_novo_do_registro(self):
        self.assertRaises(ZeroDivisionError, self.carregar, "1 / 0\n")
        self.assertNotIn(NOME, sys.modules)

    def test_execucao_que_falha_mantem_o_modulo_que_ja_estava(self):
        antes = self.carregar("VALOR = 1\n")
        self.assertRaises(ZeroDivisionError, self.carregar, "1 / 0\n", "outra")
        self.assertIs(sys.modules[NOME], antes)
