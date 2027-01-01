"""O plano local do forge-testes leva quem lê o arquivo de exemplo mudado em tests/<pasta>/ (v052 E900.1537).

Carrega o script sem importar outro teste nem apoio: por eles, este módulo entraria no plano de todo diff da ferramenta de conferência."""
import contextlib
import importlib.machinery
import importlib.util
import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
CASO = "tests/hooks/conformidade/a-bloqueia.json"
AQUI = "from pathlib import Path\nAQUI = Path(__file__).resolve().parent\n"
BASE = {CASO: "{}", "tests/hooks/parecer/b.json": "{}", "hooks/conformidade.py": "",
        "tests/test_base.py": AQUI + 'FIXTURES = AQUI / "hooks"\n'}


class PlanoDaFixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        carregador = importlib.machinery.SourceFileLoader("forge_testes_fixtures", str(RAIZ / "bin" / "forge-testes"))
        cls.f = importlib.util.module_from_spec(importlib.util.spec_from_loader("forge_testes_fixtures", carregador))
        carregador.exec_module(cls.f)

    def brinquedo(self, arquivos):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        raiz = Path(pasta.name)
        for nome, texto in arquivos.items():
            (raiz / nome).parent.mkdir(parents=True, exist_ok=True)
            (raiz / nome).write_text(texto, encoding="utf-8")
        return raiz

    def leem(self, texto, caminho=CASO, **outros):
        """Se o módulo de teste com este texto entra no `--afetados` do caminho."""
        arquivos = {**BASE, "tests/test_x.py": texto, **{f"tests/{nome}.py": t for nome, t in outros.items()}}
        return "test_x" in self.f.planejar_afetados([caminho], self.brinquedo(arquivos))[0]

    def test_os_planos_locais_levam_quem_le_a_pasta_e_so_ele(self):
        raiz = self.brinquedo({**BASE, "tests/test_le.py": 'from test_base import FIXTURES\n(FIXTURES / "conformidade").glob("*.json")\n',
                               "tests/test_outra.py": 'from test_base import FIXTURES\n(FIXTURES / "parecer").glob("*.json")\n'})
        sem_mapa = []
        self.assertEqual(self.f.planejar([CASO], raiz, sem_mapa), ("dirigido", ["test_base", "test_le"]))
        self.assertEqual(sem_mapa, [])
        self.assertEqual(self.f.planejar_afetados([CASO], raiz), (["test_base", "test_le"], []))
        self.assertEqual(self.f.corte_local([CASO], (), raiz), ["test_base", "test_le"])

    def test_as_formas_de_montar_o_caminho(self):
        for forma in ('from test_base import FIXTURES as F\nF.glob("*/*-bloqueia.json")\n',
                      'import test_base\ntest_base.FIXTURES.joinpath("conformidade", nome)\n',
                      'import test_base as b\nb.FIXTURES.rglob("*.json")\n',
                      AQUI + 'RAIZ = AQUI.parent\ndef le(nome):\n    return RAIZ / "tests" / "hooks" / f"conformidade/{nome}.json"\n',
                      AQUI + 'class T:\n    P = AQUI / "hooks"\n    def t(self):\n        return self.P / "conformidade" / "a-bloqueia.json"\n',
                      'from pathlib import Path\nPASTA = "tests/hooks/conformidade"\nPath(PASTA).iterdir()\n',
                      AQUI + 'def a(tmp):\n    P = tmp\ndef b():\n    P = AQUI\n    return P / "hooks" / "conformidade"\n',
                      'from pathlib import Path\nstr(Path(__file__).absolute().parent / "hooks" / "conformidade")\n'):
            with self.subTest(forma):
                self.assertTrue(self.leem(forma))

    def test_quem_nao_le_a_fixture_fica_fora(self):
        for forma in ('from test_base import FIXTURES\nFIXTURES.glob("*/*-libera.json")\n',  # outro nome de arquivo
                      AQUI + 'HOOK = AQUI.parent / "hooks" / "conformidade.py"\n',  # o hook, não a fixture
                      'def t(tmp):\n    return tmp / "tests" / "hooks" / "conformidade"\n',  # pasta temporária
                      AQUI + 'AQUI.parent / nome\nAQUI / nome\n',  # a pasta não se sabe
                      AQUI + 'AQUI.with_name("hooks")\n',
                      'PASTA = "tests/hooks/conformidade"\nprint("tests/hooks/conformidade")\n"tests/hooks" + nome\n',  # texto solto
                      'from test_base import FIXTURES\nFIXTURES / f"parecer/{nome}.json"\n',  # outra pasta, com o nome por variável
                      'LIMITE = 3\nprint(LIMITE)\na, b = "xy"\nPath()\nf(1)(2)\ntmp.parent\n',  # código que não monta caminho
                      "import os, test_base\n"):
            with self.subTest(forma):
                self.assertFalse(self.leem(forma))

    def test_texto_local_de_mesmo_nome_nao_esconde_a_leitura(self):
        texto = 'from test_base import FIXTURES\ndef a():\n    nome = "z.json"\ndef b(nome):\n    return FIXTURES / "conformidade" / nome\n'
        self.assertTrue(self.leem(texto))
        self.assertFalse(self.leem(texto.replace('def a():\n    nome = "z.json"', 'nome = "z.json"')))  # o do módulo é fixo

    def test_apoio_que_le_leva_quem_o_importa_e_para_no_modulo_de_teste(self):
        apoio = {"apoio_le": 'from test_base import FIXTURES\nFIXTURES / "conformidade"\n', "apoio_meio": "import apoio_le\n",
                 "test_direto": "import apoio_le\n"}
        self.assertTrue(self.leem("import apoio_le\n", **apoio))
        self.assertTrue(self.leem("from apoio_meio import x\n", **apoio))
        self.assertFalse(self.leem("import test_direto\n", **apoio))

    def test_modulos_que_se_importam_nao_travam_o_plano(self):
        self.assertTrue(self.leem('import test_y\nfrom test_base import FIXTURES\nFIXTURES / "conformidade"\n', test_y="import test_x\n"))
        self.assertFalse(self.leem("import test_y\n", test_y="import test_x\n"))  # o laço sem fim viraria RecursionError, e ele entraria

    def test_modulo_que_o_ast_nao_le_entra(self):
        self.assertTrue(self.leem("def (\n"))

    def test_expressao_funda_demais_entra_com_quem_importa_dela(self):
        for funda in ("X = (" + " + ".join(['"a"'] * 500) + ").x\n", "X = AQUI" + ' / "a"' * 1200 + "\n"):  # a soma e o caminho
            with self.subTest(funda[:12]):
                funda = AQUI + funda + 'HOOKS = AQUI / "hooks"\n'
                self.assertTrue(self.leem(funda))
                # o nome que vem depois da expressão funda não some para quem é lido em seguida
                importa = 'from test_funda import HOOKS\nHOOKS / "conformidade"\n'
                self.assertEqual(self.f.caminhos_lidos((("test_funda", funda), ("test_x", importa))), {"test_funda": None, "test_x": None})

    def test_nome_com_colchetes_lido_por_caminho_literal_acha_o_leitor(self):
        caso = "tests/hooks/conformidade/a[1].json"
        raiz = self.brinquedo({**BASE, caso: "{}", "tests/test_x.py": AQUI + 'AQUI / "hooks" / "conformidade" / "a[1].json"\n'})
        self.assertEqual(self.f.planejar([caso], raiz, []), ("dirigido", ["test_base", "test_x"]))

    def test_o_corte_nao_le_os_testes_de_novo(self):
        raiz = self.brinquedo(BASE)
        self.f.caminhos_lidos.cache_clear()
        self.f.planejar_afetados([CASO], raiz)
        self.f.corte_local([CASO], (), raiz)
        self.assertEqual(self.f.caminhos_lidos.cache_info().misses, 1)
        (raiz / "tests/test_novo.py").write_text('from test_base import FIXTURES\nFIXTURES / "conformidade"\n', encoding="utf-8")
        self.assertIn("test_novo", self.f.corte_local([CASO], (), raiz))  # o teste mudou: lê de novo

    def afetados(self, caminhos, **testes):
        """(plano, avisos) do comando inteiro, na pasta de brinquedo; cada teste é (quantos testes, começo do módulo)."""
        raiz = self.brinquedo({**BASE, **{f"tests/{nome}.py": inicio + "\nclass T:\n" + "    def test_a(self): pass\n" * quantos
                                          for nome, (quantos, inicio) in testes.items()}})
        self.addCleanup(os.chdir, os.getcwd())
        saida, avisos = io.StringIO(), io.StringIO()
        with (mock.patch.object(self.f, "git", return_value=str(raiz)), contextlib.redirect_stdout(saida),
              contextlib.redirect_stderr(avisos)):
            os.chdir(raiz)
            self.assertEqual(self.f.main(["--afetados", "--listar", *caminhos]), 0)
        return saida.getvalue().split("dirigido (", 1)[1].split(")", 1)[0].split(", "), avisos.getvalue()

    def test_plano_que_cabia_nao_perde_modulo_para_os_leitores_da_fixture(self):
        le = 'from test_base import FIXTURES\nFIXTURES / "conformidade"\n'
        for declara in ("", 'COBRE = ("docs/" "a.md",)'):  # sem ele, só a fixture pede o plano sem os leitores; em partes, não cita
            testes = {"test_cita": (600, 'X = "docs/a.md"'), "test_dono": (200, declara or 'X = "docs/a.md"')}
            with self.subTest(declara):
                antes, avisos = self.afetados(["docs/a.md"], **testes)
                self.assertEqual(antes, ["test_cita", "test_dono"])
                self.assertNotIn("passa do limite", avisos)
                plano, avisos = self.afetados(["docs/a.md", CASO], **testes, test_le_cabe=(200, le), test_le_nao_cabe=(201, le))
                self.assertEqual(plano, ["test_base", "test_cita", "test_dono", "test_le_cabe"])
                self.assertIn("roda o plano sem o COBRE e sem os leitores da fixture (1000 testes", avisos)
                self.assertIn("em 1 módulos cortados: test_le_nao_cabe.", avisos)

    def test_pasta_com_nome_de_modulo_nao_derruba_o_plano(self):
        self.assertEqual(self.f.leitores_das_fixtures([CASO], self.brinquedo({**BASE, "tests/pasta.py/a.txt": ""})), {CASO: {"test_base"}})

    def test_sem_leitor_segue_a_regra_de_antes(self):
        raiz, solto = self.brinquedo({**BASE, "tests/provas/a.md": "x"}), "tests/provas/a.md"
        sem_mapa = []
        self.assertEqual(self.f.planejar([solto], raiz), ("completo", [f"{solto} sem mapa"]))
        self.assertEqual(self.f.planejar([solto], raiz, sem_mapa), ("dirigido", []))
        self.assertEqual(sem_mapa, [solto])
        self.assertEqual(self.f.planejar_afetados([solto], raiz), ([], [f"{solto}: nenhum teste o lê; fica para o CI"]))

    def test_o_plano_do_diff_segue_na_suite_completa(self):  # decisão 7 do dono sobre a opção C da M8
        self.assertEqual(self.f.planejar([CASO], self.brinquedo(BASE)), ("completo", [f"{CASO} sem mapa"]))

    def test_o_que_tem_regra_propria_nao_passa_pela_leitura(self):
        raiz = self.brinquedo({**BASE, "tests/test_x.py": AQUI + "".join(f'AQUI / "{p}"\n' for p in ("mutantes", "evals", "fixtures"))})
        for caminho in ("tests/mutantes/a.json", "tests/evals/x.py", "tests/config.json", "docs/hooks/a.json",
                        "tests/fixtures/mutantes-pendentes.txt"):
            with self.subTest(caminho), mock.patch.object(self.f, "textos_dos_testes", side_effect=AssertionError("leu os testes à toa")):
                self.assertEqual(self.f.leitores_das_fixtures([caminho], raiz), {})
        self.assertEqual(self.f.leitores_das_fixtures(["tests/fixtures/a.txt"], raiz), {"tests/fixtures/a.txt": {"test_x"}})

    def test_na_arvore_real_toda_pasta_de_hook_tem_leitor(self):
        casos = [next(p.glob("*.json")).relative_to(RAIZ).as_posix() for p in sorted((RAIZ / "tests" / "hooks").iterdir()) if p.is_dir()]
        self.assertGreaterEqual(len(casos), 15)
        lidos = self.f.leitores_das_fixtures([*casos, "tests/transcricoes/ok.jsonl"], RAIZ)
        self.assertIn("test_forge", lidos.pop("tests/transcricoes/ok.jsonl"))
        for caso in casos:
            with self.subTest(caso):
                self.assertLessEqual({"test_hooks", "test_indice_fixtures", "test_hooks_volta_corpus"}, lidos[caso])
                self.assertLess(self.f.contar_testes(lidos[caso], RAIZ), self.f.LIMITE_LOCAL)  # cabe no plano local, sem corte


if __name__ == "__main__":
    unittest.main()
