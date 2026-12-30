"""`bin/forge-testes`: o módulo de teste no diff roda o plano dele, não a suíte inteira (AFETADOS-LOCAIS, ordem do dono
de 27/11); acima do limite local o `--afetados` roda só o corte que anuncia, e o rc separa o teste vermelho da falta
de rótulo (E1.170, FORGE-TESTES-CORTE-NAO-ACONTECE). Os demais comportamentos do script ficam em
tests/test_testes_tocados.py e tests/test_afetados_catraca_custo.py."""
import importlib.machinery
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402
from apoio_copia_forge_check import copiar_forge_check  # noqa: E402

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


class PlanoSemVarreduraQuadratica(unittest.TestCase):
    """E1.226 (TESTES-TOCADOS-LENTO-NO-SANDBOX): o plano do módulo de teste filtra por substring antes da regex e
    calcula o varrem e os importados uma vez por texto, sem mudar o plano (60 planos: 26,3 s para 3,0 s na medição)."""

    @classmethod
    def setUpClass(cls):
        cls.f = carregar()

    def test_o_plano_de_tocados_reais_e_o_mesmo_da_varredura_antiga(self):
        tocados = ["tests/test_forge.py", "tests/test_hooks.py", "tests/test_fechar.py", "tests/test_ambiente_git.py",
                   "tests/test_forge_testes.py", "tests/test_testes_tocados.py"]
        novos = {t: self.f.planejar([t], RAIZ) for t in tocados}
        self.assertEqual({modo for modo, _ in novos.values()}, {"dirigido"})  # o tocado sumido cairia no completo
        f, padroes = self.f, {}

        def cita_o_nome_antigo(modulo, texto):  # o corpo de antes da E1.226: a regex em todo texto
            nome = re.escape(modulo)
            padrao = padroes.setdefault(nome, re.compile(rf"(?<!\w){nome}\.(?!py\b)(?=[A-Za-z_])|[\"']{nome}[\"']"))
            return padrao.search(texto) is not None and padrao.search(f.so_codigo(texto)) is not None

        trocas = {"cita_o_nome": cita_o_nome_antigo, "importados": self.f.importados.__wrapped__,
                  "varre_a_pasta_de_testes": lambda texto: f.VARRE_A_PASTA_DE_TESTES.search(texto) is not None}
        for nome, antigo in trocas.items():
            self.addCleanup(setattr, self.f, nome, getattr(self.f, nome))
            setattr(self.f, nome, antigo)
        self.assertEqual({t: self.f.planejar([t], RAIZ) for t in tocados}, novos)
        self.assertGreater(len(novos["tests/test_forge.py"][1]), 3)

    def test_texto_sem_o_nome_nao_chega_a_regex(self):
        original = self.f.re
        self.f.re = types.SimpleNamespace(escape=re.escape, compile=lambda *_: self.fail("regex sem o nome no texto"))
        self.addCleanup(setattr, self.f, "re", original)
        self.assertFalse(self.f.cita_o_nome("test_a", 'x = "test_b.C"  # nada aqui\n'))

    def test_varrem_e_importados_saem_uma_vez_por_texto_em_dois_planos(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        raiz = Path(pasta.name)
        (raiz / "tests").mkdir()
        for nome, texto in {"test_a": "x = 11\n", "test_b": "import test_a\n", "test_d": "y = 22\n",
                            "test_c": 'from pathlib import Path\nPath("t").glob("test_*.py")  # e1226\n'}.items():
            (raiz / "tests" / f"{nome}.py").write_text(texto, encoding="utf-8")
        buscas, original = [], self.f.VARRE_A_PASTA_DE_TESTES
        self.f.VARRE_A_PASTA_DE_TESTES = types.SimpleNamespace(search=lambda t: buscas.append(t) or original.search(t))
        self.addCleanup(setattr, self.f, "VARRE_A_PASTA_DE_TESTES", original)
        self.f.varre_a_pasta_de_testes.cache_clear()
        self.f.importados.cache_clear()
        planos = [self.f.planejar([f"tests/{n}.py"], raiz) for n in ("test_a", "test_d")]
        self.assertEqual(planos, [("dirigido", ["test_a", "test_b", "test_c"]), ("dirigido", ["test_c", "test_d"])])
        self.assertEqual(len(buscas), 4)
        self.assertEqual(len(set(buscas)), 4)
        self.assertEqual(self.f.importados.cache_info().misses, 4)


def modulo_com(testes, falha=False):
    corpo = "".join(f"    def test_{i}(self):\n        {'self.fail()' if falha else 'pass'}\n\n" for i in range(testes))
    return f"import unittest\n\n\nclass T(unittest.TestCase):\n{corpo}"


CATRACA = ('import sys\nPROTEGIDOS = (".githooks/",)\nNAO_LIBERAVEL = "o rótulo não libera esta violação"\n'
           'print(open("catraca-texto", encoding="utf-8").read(), end="")\nsys.exit(int(open("catraca-rc").read()))\n')
ROTULO = "R-CONFORMIDADE: invariante removido de tests/config.json: x. Por quê: y. Corrigir: peça o rótulo ao dono\n"


class CorteEDesfecho(unittest.TestCase):
    """E1.170: o comando inteiro num repositório de brinquedo, com a catraca e o teste de custo de brinquedo."""

    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.raiz, True)
        (self.raiz / "bin").mkdir()
        (self.raiz / "tests").mkdir()
        shutil.copy2(FERRAMENTA, self.raiz / "bin" / "forge-testes")
        shutil.copy2(RAIZ / "bin" / "forge_apoio_testes.py", self.raiz / "bin" / "forge_apoio_testes.py")
        shutil.copy2(RAIZ / "bin" / "forge_semaforo.py", self.raiz / "bin" / "forge_semaforo.py")
        copiar_forge_check(self.raiz / "bin")  # o git protegido (E1.3700)
        self.escrever({"tests/catraca.py": CATRACA, "catraca-texto": "", "catraca-rc": "0",
                       "tests/test_hooks_volta_corpus.py": modulo_com(1), "tests/test_x.py": modulo_com(1)})
        self.env = sem_manutencao({**{k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "PYTHON", "FORGE_"))},
                                        "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"})
        subprocess.run(["git", "init", "-q"], cwd=self.raiz, env=self.env, check=True)

    def escrever(self, arquivos):
        for nome, texto in arquivos.items():
            (self.raiz / nome).write_text(texto, encoding="utf-8")

    def rodar(self, *args):
        return subprocess.run([sys.executable, "-I", "bin/forge-testes", "--afetados", *args], cwd=self.raiz,
                              env=self.env, capture_output=True, text=True, timeout=120)

    def plano(self, r):
        return r.stdout.splitlines()[0].split("dirigido (", 1)[1].split(")", 1)[0].split(", ")

    def test_o_corte_cabe_no_limite_e_diz_o_modulo_cortado(self):  # I-236: o corte anunciado lançava 4.260 testes
        # A regra do MAPA de bin/forge-testes: test_testes_tocados (aqui sem arquivo), test_forge (fica para o CI, mesmo
        # cabendo) e test_semaforo_rodada (entra se cabe); o test_grande só cita o caminho.
        self.escrever({"tests/test_forge.py": modulo_com(1),
                       "tests/test_grande.py": modulo_com(500).replace("import unittest", 'import unittest\nX = "bin/forge-testes"')})
        for semaforo, plano, fica in ((600, ["test_hooks_volta_corpus", "test_semaforo_rodada"],
                                       "plano de 1102 testes passa do limite local de 1000: roda só a catraca, o teste de custo e"
                                       " os testes do arquivo mudado (601 testes; a regra do mapa até o limite); 501 testes ficam"
                                       " para o CI do PR, em 2 módulos cortados: test_forge, test_grande."),
                                      (1000, ["test_hooks_volta_corpus"], "1501 testes ficam para o CI do PR, em 3 módulos"
                                       " cortados: test_forge, test_grande, test_semaforo_rodada.")):
            with self.subTest(semaforo=semaforo):
                self.escrever({"tests/test_semaforo_rodada.py": modulo_com(semaforo)})
                r = self.rodar("--listar", "bin/forge-testes")
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertEqual(self.plano(r), plano)
                self.assertIn(fica, r.stderr)

    def test_o_corte_nunca_tira_o_teste_do_diff(self):  # nem o test_forge, nem acima do limite
        self.escrever({"tests/test_semaforo_rodada.py": modulo_com(600), "tests/test_forge.py": modulo_com(1),
                       "tests/test_grande.py": modulo_com(1200)})
        r = self.rodar("--listar", "bin/forge-testes", "tests/test_forge.py", "tests/test_grande.py")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.plano(r), ["test_forge", "test_grande", "test_hooks_volta_corpus"])
        self.assertIn("test_semaforo_rodada", r.stderr.split("módulos cortados:", 1)[1])

    def desfecho(self, texto, rc, falha=False):
        self.escrever({"catraca-texto": texto, "catraca-rc": str(rc), "tests/test_x.py": modulo_com(1, falha)})
        r = self.rodar("bin/forge-x")
        return r.returncode, r.stdout.splitlines()[-1]

    def test_so_falta_o_rotulo_sai_3_e_diz_espera(self):
        rc, linha = self.desfecho(ROTULO + "catraca: 1 violação\n", 1)
        self.assertEqual(rc, 3, linha)
        self.assertTrue(linha.startswith("forge-testes: espera: testes verdes; a catraca só pede o rótulo"), linha)
        self.assertEqual(self.desfecho("catraca: espera (falta o rótulo do dono)\n", 3), (3, linha))  # a espera da catraca no CI

    def test_teste_vermelho_sai_1_mesmo_com_a_catraca_so_pedindo_o_rotulo(self):
        self.assertEqual(self.desfecho(ROTULO, 1, falha=True), (1, "forge-testes: vermelho: teste (rc=1); catraca rc=1"))

    def test_o_que_o_rotulo_nao_libera_segue_vermelho(self):
        vermelho = (1, "forge-testes: vermelho: catraca (rc=1); testes verdes")
        for texto in (ROTULO + "R-CUSTO: chamada paga. Por quê: y. Corrigir: z\n",
                      ROTULO + "R-CONFORMIDADE: falha do git (o rótulo não libera esta violação)\n",
                      "Traceback (most recent call last):\n", ""):
            with self.subTest(texto=texto):
                self.assertEqual(self.desfecho(texto, 1), vermelho)
        self.assertEqual(self.desfecho("", 2), (2, "forge-testes: vermelho: catraca (rc=2); testes verdes"))

    def test_catraca_sem_a_marca_legivel_segue_vermelha(self):  # falha fechada
        for catraca in (CATRACA.replace("NAO_LIBERAVEL", "OUTRA"), CATRACA.replace('"o rótulo não libera esta violação"', "5"),
                        CATRACA + "def (\n"):
            with self.subTest(catraca=catraca):
                self.escrever({"tests/catraca.py": catraca})
                rc, linha = self.desfecho(ROTULO, 1)
                self.assertEqual(rc, 1, linha)
                self.assertEqual(linha, "forge-testes: vermelho: catraca (rc=1); testes verdes")

    def test_tudo_verde_sai_0(self):
        self.assertEqual(self.desfecho("", 0), (0, "forge-testes: verde: testes e catraca"))


class SpecComEquivalente(unittest.TestCase):
    """v049 E1.3552 (I2312-1538): o equivalente declarado sem `testes`, com a marca que o `forge-mutante` aceita, não tira o
    mapa da spec; todo o resto sem `testes` segue sem mapa (suíte completa)."""

    COMUM = {"id": "M1", "testes": ["tests.test_a.X.y"]}
    JUSTIFICATIVA = "a troca não muda o resultado"

    @classmethod
    def setUpClass(cls):
        cls.f = carregar()

    def modulos(self, *mutantes):
        with tempfile.TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "spec.json"
            arquivo.write_text(json.dumps({"mutantes": mutantes}), encoding="utf-8")
            return self.f.modulos_da_spec(arquivo)

    def test_equivalente_sem_testes_mapeia_pelos_demais(self):
        for justificativa in (self.JUSTIFICATIVA, "x" * 20):  # 20 caracteres é o limite do forge-mutante
            equivalente = {"id": "E1", "equivalente": justificativa}
            with self.subTest(justificativa=justificativa):
                self.assertEqual(self.modulos(equivalente, self.COMUM), ("test_a",))
                self.assertEqual(self.modulos(self.COMUM, equivalente), ("test_a",))

    def test_equivalente_com_testes_segue_no_mapa(self):
        com_testes = {"id": "E1", "equivalente": self.JUSTIFICATIVA, "testes": ["tests.test_b.X.y"]}
        self.assertEqual(self.modulos(self.COMUM, com_testes), ("test_a", "test_b"))
        for testes in (None, 5, "tests.test_b", ["fora"]):
            with self.subTest(testes=testes):
                self.assertIsNone(self.modulos(self.COMUM, {**com_testes, "testes": testes}))

    def test_equivalente_falso_nao_escapa(self):
        for falso in ({}, {"equivalente": True}, {"equivalente": None}, {"equivalente": ["x"] * 20}, {"equivalente": ""},
                      {"equivalente": "x" * 19}, {"equivalente": " " * 9 + "curta" + " " * 9},
                      {"Equivalente": self.JUSTIFICATIVA}, {"guarda": "equivalente: " + self.JUSTIFICATIVA}):
            with self.subTest(falso=falso):
                self.assertIsNone(self.modulos(self.COMUM, {"id": "E1", **falso}))

    def test_so_equivalentes_ou_lista_vazia_segue_sem_mapa(self):
        self.assertIsNone(self.modulos({"id": "E1", "equivalente": self.JUSTIFICATIVA}))
        self.assertIsNone(self.modulos())

    def test_mutante_que_nao_e_objeto_segue_sem_mapa(self):
        for torto in ("equivalente", ["equivalente"], None, 5):
            with self.subTest(torto=torto):
                self.assertIsNone(self.modulos(self.COMUM, torto))


if __name__ == "__main__":
    unittest.main()
