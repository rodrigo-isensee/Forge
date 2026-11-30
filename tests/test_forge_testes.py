"""`bin/forge-testes`: o módulo de teste no diff roda o plano dele, não a suíte inteira (AFETADOS-LOCAIS, ordem do dono
de 27/11). Os demais comportamentos do script ficam em tests/test_testes_tocados.py."""
import importlib.machinery
import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FERRAMENTA = RAIZ / "bin" / "forge-testes"


def carregar():
    carregador = importlib.machinery.SourceFileLoader("forge_testes_plano", str(FERRAMENTA))
    spec = importlib.util.spec_from_loader("forge_testes_plano", carregador)
    modulo = importlib.util.module_from_spec(spec)
    carregador.exec_module(modulo)
    return modulo


class ModuloDeTesteNoDiff(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.f = carregar()

    def brinquedo(self, arquivos):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        raiz = Path(pasta.name)
        for nome, texto in arquivos.items():
            (raiz / nome).parent.mkdir(parents=True, exist_ok=True)
            (raiz / nome).write_text(texto, encoding="utf-8")
        return raiz

    def test_roda_ele_quem_o_importa_e_quem_varre_tests_sem_os_outros(self):
        raiz = self.brinquedo({"tests/test_a.py": "x = 1\n", "tests/test_b.py": "import test_a\n",
                               "tests/test_c.py": 'from pathlib import Path\nPath("tests").glob("test_*.py")\n',
                               "tests/test_f.py": 'from pathlib import Path\nPath("tests").rglob("*.py")\n',
                               "tests/test_d.py": "y = 2\n"})
        self.assertEqual(self.f.planejar(["tests/test_a.py"], raiz),
                         ("dirigido", ["test_a", "test_b", "test_c", "test_f"]))

    def test_o_importador_do_importador_vem_pelo_fecho(self):
        raiz = self.brinquedo({"tests/test_a.py": "x = 1\n", "tests/test_b.py": "import test_a\n",
                               "tests/test_e.py": "from test_b import x\n", "tests/test_d.py": "y = 2\n"})
        self.assertEqual(self.f.planejar(["tests/test_a.py"], raiz), ("dirigido", ["test_a", "test_b", "test_e"]))

    def test_quem_le_o_arquivo_pelo_caminho_entra(self):
        raiz = self.brinquedo({"tests/test_a.py": "x = 1\n", "tests/test_g.py": 'LIDOS = {"tests/test_a.py": 2}\n',
                               "tests/test_d.py": "y = 2\n"})
        self.assertEqual(self.f.planejar(["tests/test_a.py"], raiz), ("dirigido", ["test_a", "test_g"]))

    def test_quem_roda_o_modulo_pelo_nome_entra(self):  # A2 do review: test_fechar_tmp roda "test_fechar_pr_numero.X"
        raiz = self.brinquedo({"tests/test_a.py": "x = 1\n", "tests/test_h.py": 'LACOS = ("test_a.Classe.test_m",)\n',
                               "tests/test_i.py": "NOMES = ['test_a']\n", "tests/test_j.py": 'R = "tests.test_a.C"\n',
                               "tests/test_k.py": 'Y = "test_ab.C", "o_test_a.C", "test_a_b", "test_a.py"\n',
                               "tests/test_d.py": "y = 2\n"})
        self.assertEqual(self.f.planejar(["tests/test_a.py"], raiz),
                         ("dirigido", ["test_a", "test_h", "test_i", "test_j"]))

    def test_ponto_final_de_frase_e_comentario_e_docstring_nao_contam(self):  # E14.506: test_hooks no plano do test_pesos_teto
        raiz = self.brinquedo({
            "tests/test_a.py": "x = 1\n",
            "tests/test_l.py": 'def f():\n    """Abaixo do limite\n    do test_a."""\n    """Roda o test_a.Classe."""\n',
            "tests/test_m.py": "x = 1  # roda test_a.Classe e 'test_a'\n# fim do test_a.\n",
            "tests/test_n.py": 'MSG = "o limite do test_a."\n',
            "tests/test_s.py": '# linha de comentário\n"""Roda o test_a.Classe."""\n',
            "tests/test_o.py": '"tests.test_a.C".split()\n', "tests/test_p.py": '"""Doc."""\nCMD = ["test_a.C"]  # x\n',
            "tests/test_d.py": "y = 2\n"})
        self.assertEqual(self.f.planejar(["tests/test_a.py"], raiz), ("dirigido", ["test_a", "test_o", "test_p"]))

    def test_texto_que_o_tokenize_nao_le_conta_inteiro(self):  # E14.506: a fixture quebrada não some do plano
        raiz = self.brinquedo({"tests/test_a.py": "x = 1\n", "tests/test_q.py": 'X = "test_a.C"\ny = (\n',
                               "tests/test_r.py": 'def f():\n    X = "test_a.C"\n  y\n', "tests/test_d.py": "y = 2\n"})
        self.assertEqual(self.f.planejar(["tests/test_a.py"], raiz), ("dirigido", ["test_a", "test_q", "test_r"]))

    def test_texto_que_nao_cita_o_nome_nem_e_tokenizado(self):  # A1 do review: o plano não tokeniza o que não casa cru
        lidos = []
        original = self.f.so_codigo
        self.f.so_codigo = lambda texto: lidos.append(texto) or original(texto)
        self.addCleanup(setattr, self.f, "so_codigo", original)
        self.assertFalse(self.f.cita_o_nome("test_a", "x = 1  # nada aqui\n"))
        self.assertTrue(self.f.cita_o_nome("test_a", 'CMD = ["test_a.C"]\n'))
        self.assertEqual(lidos, ['CMD = ["test_a.C"]\n'])

    def test_apagado_segue_na_suite_completa(self):
        raiz = self.brinquedo({"tests/test_d.py": "y = 2\n"})
        self.assertEqual(self.f.planejar(["tests/test_sumiu.py"], raiz), ("completo", ["tests/test_sumiu.py sem mapa"]))

    def test_fora_de_pacote_segue_na_suite_completa(self):  # o discover não desce em pasta sem __init__.py
        raiz = self.brinquedo({"tests/fixtures/test_x.py": "x = 1\n", "tests/test_d.py": "y = 2\n"})
        self.assertEqual(self.f.planejar(["tests/fixtures/test_x.py"], raiz),
                         ("completo", ["tests/fixtures/test_x.py sem mapa"]))

    def test_modulo_de_pacote_roda_pelo_nome_do_pacote(self):
        raiz = self.brinquedo({"tests/evals/__init__.py": "", "tests/evals/test_p.py": "x = 1\n",
                               "tests/test_d.py": "y = 2\n"})
        self.assertEqual(self.f.planejar(["tests/evals/test_p.py"], raiz), ("dirigido", ["evals.test_p"]))

    def test_listar_com_o_script_e_o_teste_dele_nao_e_a_suite_completa(self):  # os relatos de 29/11
        ambiente = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        r = subprocess.run([sys.executable, "-I", str(FERRAMENTA), "--listar", "bin/forge-contador",
                            "tests/test_forge_contador.py"], cwd=RAIZ, env=ambiente, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("suíte completa", r.stdout)
        plano = r.stdout.split("dirigido (", 1)[1].split(")", 1)[0].split(", ")
        self.assertLessEqual({"test_forge_contador", "test_forge", "test_testes_tocados"}, set(plano))


if __name__ == "__main__":
    unittest.main()
