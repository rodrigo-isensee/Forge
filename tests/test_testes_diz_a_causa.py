"""O plano do forge-testes não perde quem cita o arquivo, e a mensagem diz a causa de não haver prova (v052 E900.1621,
FORGE-TESTES-MAPA-E-EQUIVALENTE)."""
import importlib.machinery
import importlib.util
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FERRAMENTA = RAIZ / "bin" / "forge-testes"
COBRE = ("bin/forge-testes",)


def carregar():
    carregador = importlib.machinery.SourceFileLoader("forge_testes_causa", str(FERRAMENTA))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader("forge_testes_causa", carregador))
    carregador.exec_module(modulo)
    return modulo


class ComPasta(unittest.TestCase):
    """Uma pasta de brinquedo por teste."""

    @classmethod
    def setUpClass(cls):
        cls.f = carregar()

    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.raiz = Path(pasta.name).resolve()

    def escrever(self, arquivos):
        for nome, texto in arquivos.items():
            (self.raiz / nome).parent.mkdir(parents=True, exist_ok=True)
            (self.raiz / nome).write_text(texto, encoding="utf-8")


class ConvencaoNaoTiraQuemCita(ComPasta):  # T4, I2312-0776
    def setUp(self):
        super().setUp()
        self.escrever({"tests/test_forge.py": "x = 1\n", "tests/test_testes_tocados.py": "x = 1\n"})

    def plano(self, caminho):
        return self.f.planejar([caminho], self.raiz)

    def test_quem_cita_o_script_entra_com_o_teste_da_convencao(self):
        self.escrever({"tests/test_coisa_nova.py": "x = 1\n", "tests/test_cita.py": "P = 'scripts/coisa-nova.py'\n",
                       "tests/test_monta.py": "P = RAIZ / 'scripts' / 'coisa-nova.py'\n",
                       "tests/test_outro.py": "P = 'scripts/outra-coisa-nova.py'\n",
                       "tests/test_comenta.py": "x = 1  # como o scripts/coisa-nova.py\n",
                       "tests/test_diz.py": "\"\"\"Testa o scripts/coisa-nova.py.\"\"\"\n"})
        self.assertEqual(self.plano("scripts/coisa-nova.py"),
                         ("dirigido", ["test_cita", "test_coisa_nova", "test_diz", "test_forge", "test_monta", "test_testes_tocados"]))

    def test_modulo_do_bin_leva_quem_o_importa_pelo_nome(self):
        self.escrever({"tests/test_forge_novo.py": "x = 1\n", "tests/test_importa.py": "import forge_novo\n"})
        self.assertEqual(self.plano("bin/forge_novo.py"), ("dirigido", ["test_forge", "test_forge_novo", "test_importa"]))

    def test_sem_o_teste_da_convencao_segue_na_suite_completa(self):
        self.escrever({"tests/test_cita.py": "P = 'scripts/coisa-nova.py'\n"})
        self.assertEqual(self.plano("scripts/coisa-nova.py"), ("completo", ["scripts/coisa-nova.py sem mapa"]))

    def test_caminho_com_regra_no_mapa_segue_so_com_ela(self):
        self.escrever({"tests/test_sugerir.py": "x = 1\n", "tests/test_forge_sugerir.py": "x = 1\n",
                       "tests/test_cita.py": "P = 'bin/forge-sugerir'\n"})
        self.assertEqual(self.plano("bin/forge-sugerir"), ("dirigido", ["test_forge", "test_sugerir"]))

    def test_na_arvore_real_o_caso_do_cartao(self):
        modo, modulos = self.f.planejar(["scripts/arvore-testada.py"], RAIZ)
        self.assertEqual(modo, "dirigido")
        self.assertLessEqual({"test_arvore_testada", "test_suite_partes", "test_ci_workflow", "test_catraca_promocao"}, set(modulos))


if __name__ == "__main__":
    unittest.main()
