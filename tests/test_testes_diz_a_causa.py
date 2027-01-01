"""O plano do forge-testes não perde quem cita o arquivo, e a mensagem diz a causa de não haver prova (v052 E900.1621,
FORGE-TESTES-MAPA-E-EQUIVALENTE)."""
import contextlib
import importlib.machinery
import importlib.util
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_manutencao  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401  (guarda do .git/config comum)

RAIZ = Path(__file__).resolve().parent.parent
FERRAMENTA = RAIZ / "bin" / "forge-testes"
COBRE = ("bin/forge-testes",)
RITMO = "skills/trabalho-em-paralelo/ritmo-e-corte.md"
# montados: escritos inteiros, poriam este módulo no plano de cada um
COM_REGRA, DO_CARTAO = "bin/forge-" + "sugerir", "scripts/arvore-" + "testada.py"
# sem o `GIT_*` herdado (um hook exporta `GIT_DIR`) e sem config global: o repositório de brinquedo é só dele
AMBIENTE = sem_manutencao({**{k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k != "GH_TOKEN"},
                           "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
                           "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                           "GIT_COMMITTER_EMAIL": "t@t"})
# lê o módulo de produção pelo arquivo, no topo: sem o arquivo, o módulo de teste nem carrega (e não é ImportError)
POR_ARQUIVO = """import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("novo", Path(__file__).resolve().parent.parent / "novo.py")
novo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(novo)


class T(unittest.TestCase):
    def test_um(self):
        self.assertEqual(novo.UM, 1)
"""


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
                       "tests/test_cita.py": f"P = '{COM_REGRA}'\n"})
        self.assertEqual(self.plano(COM_REGRA), ("dirigido", ["test_forge", "test_sugerir"]))

    def test_na_arvore_real_o_caso_do_cartao(self):
        modo, modulos = self.f.planejar([DO_CARTAO], RAIZ)
        self.assertEqual(modo, "dirigido")
        self.assertLessEqual({"test_arvore_testada", "test_suite_partes", "test_ci_workflow", "test_catraca_promocao"}, set(modulos))


class Vermelho(ComPasta):
    """O `--vermelho` de verdade, num repositório de brinquedo com a base e um commit do diff."""

    def setUp(self):
        super().setUp()
        self.fora, self.raiz = self.raiz / "tmp", self.raiz / "repo"
        self.fora.mkdir()
        self.raiz.mkdir()
        self.git("init", "-q", "-b", "develop")
        self.salvar({".gitignore": ".forge\n__pycache__\n", "lib.py": "UM = 0\n",
                     "tests/test_lib.py": "import unittest\nimport lib\n\n\nclass T(unittest.TestCase):\n"
                                          "    def test_um(self):\n        self.assertEqual(lib.UM, 1)\n"})

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.raiz, env=AMBIENTE, capture_output=True, check=True)

    def salvar(self, arquivos):
        self.escrever(arquivos)
        self.git("add", "-A")
        self.git("commit", "-qm", "x")

    def rodar(self, modulos, codigo):
        r = subprocess.run([sys.executable, "-I", str(FERRAMENTA), "--vermelho", "HEAD~1", "--modulos", modulos],
                           cwd=self.raiz, env={**AMBIENTE, "TMPDIR": str(self.fora)}, capture_output=True, text=True)
        self.assertEqual(r.returncode, codigo, r.stdout + r.stderr)
        return r.stdout.splitlines()


class CargaQueFalha(Vermelho):  # T5, I2312-2206
    def test_modulo_novo_lido_pelo_arquivo_diz_que_a_base_nao_o_tem_e_nao_vira_prova(self):
        self.salvar({"novo.py": "UM = 1\n", "tests/test_novo.py": POR_ARQUIVO})
        linhas = self.rodar("test_novo", 2)
        self.assertIn("test_novo · sem veredito (o módulo não carrega na base: FileNotFoundError em novo.py, arquivo novo do "
                      "diff, que a base não tem)", linhas)
        self.assertIn("contagem: sem veredito=1", linhas)

    def test_arquivo_que_o_diff_nao_criou_sai_sem_a_frase_do_arquivo_novo(self):
        self.salvar({"tests/test_novo.py": POR_ARQUIVO})
        self.assertIn("test_novo · sem veredito (o módulo não carrega no HEAD: FileNotFoundError em novo.py; "
                      "o módulo não carrega na base: FileNotFoundError em novo.py)", self.rodar("test_novo", 2))

    def test_erro_sem_arquivo_diz_so_o_tipo(self):
        self.salvar({"tests/test_novo.py": "raise ValueError('x')\n"})
        self.assertIn("test_novo · sem veredito (o módulo não carrega no HEAD: ValueError; o módulo não carrega na base: "
                      "ValueError)", self.rodar("test_novo", 2))

    def test_executor_que_morre_segue_com_o_motivo_de_antes(self):
        self.salvar({"tests/test_novo.py": "import os\nos._exit(3)\n"})
        self.assertIn("test_novo · sem veredito (prazo, sinal ou executor sem registro em H,B)", self.rodar("test_novo", 2))

    def test_uma_copia_sem_carga_e_a_outra_morta_dizem_as_duas_causas(self):
        registros = {"H": self.raiz / "h", "B": self.raiz / "b"}
        self.f.arquivo_da_causa(registros["B"]).write_text('["SyntaxError", "lib.py"]', encoding="utf-8")
        self.assertEqual(self.f.por_que_sem_registro(registros, {"novo.py"}),
                         "o módulo não carrega na base: SyntaxError em lib.py; prazo, sinal ou executor sem registro em H")

    def test_arquivo_novo_que_falha_no_head_nao_e_dito_ausente_da_base(self):
        self.f.arquivo_da_causa(self.raiz / "h").write_text('["SyntaxError", "novo.py"]', encoding="utf-8")
        self.assertEqual(self.f.por_que_sem_registro({"H": self.raiz / "h"}, {"novo.py"}),
                         "o módulo não carrega no HEAD: SyntaxError em novo.py")


class ClasseAusente(Vermelho):  # T6, VERMELHO-CLASSE-AUSENTE-MENSAGEM
    def test_classe_que_nao_existe_e_dita_pelo_nome(self):
        self.salvar({"lib.py": "UM = 1\n"})
        for pedido in ("test_lib.NaoExiste", "test_lib.NaoExiste.test_um"):
            with self.subTest(pedido):
                linhas = self.rodar(pedido, 2)
                self.assertIn(f"{pedido} · sem veredito (a classe NaoExiste não existe no HEAD nem na base)", linhas)
                self.assertIn("contagem: sem veredito=1", linhas)
                self.assertNotIn("falha da entrega", "\n".join(linhas))

    def test_classe_que_so_existe_com_a_producao_do_diff_e_dita_ausente_na_base(self):
        self.salvar({"lib.py": "UM = 1\n", "tests/test_lib.py": "import unittest\nimport lib\n\n\nif lib.UM:\n"
                                                              "    class Nova(unittest.TestCase):\n"
                                                              "        def test_um(self):\n            pass\n"})
        self.assertIn("test_lib.Nova · sem veredito (a classe Nova não existe na base)", self.rodar("test_lib.Nova", 2))

    def test_classe_que_existe_segue_com_o_veredito_dela(self):
        self.salvar({"lib.py": "UM = 1\n"})
        for pedido in ("test_lib.T", "test_lib"):
            with self.subTest(pedido):
                self.assertIn("tests.test_lib.T.test_um · H=ok · B=falha · prova (asserção)", self.rodar(pedido, 0))

    def test_modulo_que_nao_importa_nao_e_classe_ausente(self):
        self.salvar({"tests/test_lib.py": "import unittest\nimport nao_ha\n\n\nclass T(unittest.TestCase):\n"
                                          "    def test_um(self):\n        pass\n"})
        self.assertNotIn("não existe", "\n".join(self.rodar("test_lib.T", 1)))


class MotivoDoNadaARodar(ComPasta):  # T9, AFETADOS-MOTIVO-MAPA-SEM-ARQUIVO
    def setUp(self):
        super().setUp()
        self.escrever({"tests/config.json": '{"invariantes": {}}'})

    def motivo(self, *caminhos):
        """O motivo na linha do `--afetados --listar`, na pasta de brinquedo."""
        self.addCleanup(os.chdir, os.getcwd())
        saida = io.StringIO()
        with (mock.patch.object(self.f, "git", return_value=str(self.raiz)), contextlib.redirect_stdout(saida),
              contextlib.redirect_stderr(io.StringIO())):
            os.chdir(self.raiz)
            self.assertEqual(self.f.main(["--afetados", "--listar", *caminhos]), 0)
        linha = saida.getvalue().splitlines()[0]
        self.assertTrue(linha.startswith("forge-testes: nada a rodar (nenhum teste afetado): "), linha)
        return linha.split("nenhum teste rodou; ", 1)[1].removesuffix(". O CI do PR roda a suíte inteira.")

    def test_modulo_do_mapa_sem_arquivo_nao_passa_por_arquivo_que_ninguem_le(self):
        self.assertEqual(self.motivo("docs/guia.md"),
                         "1 arquivo(s) mudado(s) e o módulo de teste que o mapa pede não tem arquivo (notas acima)")

    def test_os_dois_motivos_juntos_saem_os_dois(self):
        self.assertEqual(self.motivo("docs/guia.md", "solto.txt"),
                         "2 arquivo(s) mudado(s) e o módulo de teste que o mapa pede não tem arquivo; os outros, nenhum teste lê "
                         "(notas acima)")

    def test_arquivo_que_ninguem_le_segue_com_o_motivo_de_antes(self):
        self.assertEqual(self.motivo("solto.txt"), "1 arquivo(s) mudado(s) e nenhum teste os lê (notas acima)")

    def test_plano_cortado_inteiro_diz_que_foi_o_corte(self):
        testes = "    def test_x(self): pass\n" * (self.f.LIMITE_LOCAL + 1)
        self.escrever({"tests/test_le.py": f"P = 'solto.txt'\nclass T:\n{testes}"})
        self.assertEqual(self.motivo("solto.txt"), "1 arquivo(s) mudado(s) e o corte do limite local deixou todo o plano para "
                                                   "o CI (1 módulos, aviso acima)")


class PesosRegerados(unittest.TestCase):  # T10, I2312-2115
    def test_a_skill_manda_rodar_o_teste_do_teto_ao_regerar_os_pesos(self):
        linhas = [x for x in (RAIZ / RITMO).read_text(encoding="utf-8").splitlines() if "scripts/pesos-do-ci.py --repo" in x]
        self.assertEqual(len(linhas), 1)
        self.assertRegex(linhas[0], r"pesos-do-ci\.py --repo .*`python3 -m unittest -q tests\.test_pesos_teto`.* o commita")


if __name__ == "__main__":
    unittest.main()
