"""`bin/forge-mutante` (OK-14 e M-1): mutantes declarados do pedido; evidência do QA, não portão."""
import hashlib
import importlib.machinery
import importlib.util
import io
import itertools
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_manutencao  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401  (guarda do .git/config comum)
from test_mutantes_id_unico import LEGADO, problemas, repetidos  # noqa: E402
from trocar_texto import trocar  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
FERRAMENTA = RAIZ / "bin" / "forge-mutante"
AMBIENTE = sem_manutencao({**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
                           "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                           "GIT_COMMITTER_EMAIL": "t@t"})


def ambiente_isolado(base, **extra):
    """S7, X12 (E1.1792): ambiente do forge-mutante por lista positiva, sem `FORGE_*`, `PYTHON*` nem `CLAUDE_*` de quem
    roda o teste; `FORGE_MAQUINA` privado em `<base>/maquina` dá a vez sem o registro da máquina (no sandbox ele não
    grava). O `**extra` do chamador entra por cima."""
    base = Path(base)
    (base / "casa").mkdir(exist_ok=True)
    return sem_manutencao({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LANG": "C.UTF-8",
                           "HOME": str(base / "casa"), "TMPDIR": str(base), "FORGE_MAQUINA": str(base / "maquina"),
                           "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
                           "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                           "GIT_COMMITTER_EMAIL": "t@t", **extra})


LIB = "def limite(x):\n    if x > 10:\n        return 2\n    return 0\n"
TESTE = ("import unittest\nimport lib\n\n\nclass T(unittest.TestCase):\n"
         "    def test_borda(self):\n        self.assertEqual(lib.limite(11), 2)\n\n"
         "    def test_baixo(self):\n        self.assertEqual(lib.limite(0), 0)\n")


def carregar():
    carregador = importlib.machinery.SourceFileLoader("forge_mutante", str(FERRAMENTA))
    spec = importlib.util.spec_from_loader("forge_mutante", carregador)
    modulo = importlib.util.module_from_spec(spec)
    carregador.exec_module(modulo)
    return modulo


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, env=AMBIENTE, capture_output=True, text=True, check=True).stdout


# O teste que `mutante()` e `spec_trecho()` declaram: o `--conferir --todas` confere que ele existe (E1.1953).
TESTE_DA_LIB = {"tests/test_lib.py": "import unittest\n\n\nclass T(unittest.TestCase):\n    def test_borda(self):\n"
                                     "        pass\n\n    def t(self):\n        pass\n"}


def mutante(ident="M1", de="x > 10", para="x >= 100", testes=("tests.test_lib.T.test_borda",), arquivo="lib.py"):
    return {"id": ident, "guarda": "limite", "arquivo": arquivo, "de": de, "para": para, "testes": list(testes)}


class Veredito(unittest.TestCase):
    """O veredito sai do resultado por teste, nunca do código de saída do processo (V10)."""

    @classmethod
    def setUpClass(cls):
        cls.f = carregar()

    def test_falha_por_asserção_mata_e_tudo_verde_sobrevive(self):
        D = ["tests.m.T.t"]
        self.assertEqual(self.f.veredito(D, [{"id": "tests.m.T.t", "res": "falha"}])[0], "morreu")
        self.assertEqual(self.f.veredito(D, [{"id": "tests.m.T.t", "res": "ok"}])[0], "sobreviveu")

    def test_erro_de_carga_e_teste_que_nao_rodou_sao_invalidos_e_nunca_morreu(self):  # CA-10 e CA-11
        D = ["tests.m.T.t"]
        self.assertEqual(self.f.veredito(D, [{"id": "tests.m", "res": "erro"}])[0], "inválido")
        self.assertEqual(self.f.veredito(D, [])[0], "inválido")
        self.assertEqual(self.f.veredito(D, [{"id": "tests.m.T.outro", "res": "falha"}])[0], "inválido")

    def test_id_de_classe_ou_modulo_cobre_os_testes_dele(self):
        self.assertEqual(self.f.veredito(["tests.m"], [{"id": "tests.m.T.t", "res": "falha"}])[0], "morreu")
        self.assertEqual(self.f.veredito(["tests.m.T"], [{"id": "tests.m.TT.t", "res": "falha"}])[0], "inválido")

    def test_erro_do_teste_declarado_mata_so_com_o_controle_verde(self):  # MUTANTE-ERRO-INVALIDO
        D, erro = ["tests.m.T.t"], [{"id": "tests.m.T.t", "res": "erro", "carga": False}]
        classe, motivo = self.f.veredito(D, erro, erro_mata=True)
        self.assertEqual((classe, motivo), ("morreu", self.f.MORREU_POR_ERRO))
        self.assertTrue(motivo.startswith("(erro)"))
        self.assertEqual(self.f.veredito(D, erro)[0], "inválido")  # o controle: erro sem o mutante não é verde

    def test_erro_que_nao_e_do_teste_declarado_segue_invalido(self):  # MUTANTE-ERRO-INVALIDO
        carga = [{"id": "tests.m", "res": "erro", "carga": True}]
        self.assertEqual(self.f.veredito(["tests.m"], carga, erro_mata=True)[0], "inválido")
        fixture = [{"id": "tests.m.T.t", "res": "ok"}, {"id": "setUpClass (tests.m.T)", "res": "erro"}]
        self.assertEqual(self.f.veredito(["tests.m.T.t"], fixture, erro_mata=True)[0], "inválido")
        faltou = [{"id": "tests.m.T.t", "res": "erro"}]
        self.assertEqual(self.f.veredito(["tests.m.T.t", "tests.m.T.u"], faltou, erro_mata=True)[0], "inválido")

    def test_falha_com_erro_e_morte_por_assercao(self):  # MUTANTE-ERRO-INVALIDO
        D = ["tests.m.T"]
        registro = [{"id": "tests.m.T.t", "res": "erro"}, {"id": "tests.m.T.u", "res": "falha"}]
        self.assertEqual(self.f.veredito(D, registro, erro_mata=True), ("morreu", ""))
        self.assertEqual(self.f.veredito(D, [{"id": "tests.m.T.t", "res": "ok"}], erro_mata=True), ("sobreviveu", ""))

    def test_teste_declarado_pulado_e_sem_veredito_e_nunca_sobreviveu(self):  # DEFEITO-MUTANTE-PULADO-SOBREVIVE
        ok, pulado = {"id": "tests.m.T.t", "res": "ok"}, {"id": "tests.m.T.u", "res": "pulado"}
        for erro_mata in (False, True):
            with self.subTest(erro_mata=erro_mata):
                self.assertEqual(self.f.veredito(["tests.m.T"], [ok, pulado], erro_mata),
                                 ("sem veredito", "teste declarado pulado: tests.m.T.u; os que rodaram não o mataram"))
                self.assertEqual(self.f.veredito(["tests.m.T.u"], [pulado], erro_mata)[0], "sem veredito")
                subteste = [{"id": "tests.m.T.t [x]", "res": "pulado"}]  # o pulo no subTest não anota o teste
                self.assertEqual(self.f.veredito(["tests.m.T.t"], subteste, erro_mata)[0], "sem veredito")

    def test_pulo_nao_esconde_a_morte_nem_o_teste_que_nao_rodou(self):  # DEFEITO-MUTANTE-PULADO-SOBREVIVE
        pulado = {"id": "tests.m.T.u", "res": "pulado"}
        self.assertEqual(self.f.veredito(["tests.m.T"], [{"id": "tests.m.T.t", "res": "falha"}, pulado]), ("morreu", ""))
        self.assertEqual(self.f.veredito(["tests.m.T.t"], [pulado])[0], "inválido")
        self.assertEqual(self.f.veredito(["tests.m.T"], [{"id": "tests.m.T.t", "res": "erro"}, pulado])[0], "inválido")
        self.assertEqual(self.f.veredito(["tests.m.T"], [{"id": "tests.m.T.t", "res": "erro"}, pulado], erro_mata=True),
                         ("morreu", self.f.MORREU_POR_ERRO))

    def test_morte_provada_vale_com_outro_declarado_so_pulado(self):  # v0478 E13.5, A1 do review
        A, B = "tests.m.T.a", "tests.m.T.b"
        pulado = {"id": B, "res": "pulado"}
        self.assertEqual(self.f.veredito([A, B], [{"id": A, "res": "falha"}, pulado]), ("morreu", ""))
        self.assertEqual(self.f.veredito([B, A], [pulado, {"id": A, "res": "falha"}]), ("morreu", ""))
        self.assertEqual(self.f.veredito([A, B], [{"id": A, "res": "erro"}, pulado], erro_mata=True),
                         ("morreu", self.f.MORREU_POR_ERRO))
        self.assertEqual(self.f.veredito([A, B], [{"id": A, "res": "ok"}, pulado]),
                         ("sem veredito", f"teste declarado pulado: {B}"))  # sem morte, o pulo segue sem veredito
        self.assertEqual(self.f.veredito([B], [pulado]), ("sem veredito", f"teste declarado pulado: {B}"))
        self.assertEqual(self.f.veredito([A, B, "tests.m.T.c"], [{"id": A, "res": "falha"}, pulado]),
                         ("inválido", "teste declarado que não rodou: tests.m.T.c"))  # a morte não cobre o que não rodou

    def test_marcado_so_quando_o_declarado_nao_tem_outro_resultado(self):  # E1.4179
        A, B, C = "tests.m.T.a", "tests.m.T.b", "tests.m.T.c"
        ok, marcado = {"id": A, "res": "ok"}, {"id": B, "res": "falha esperada"}
        self.assertEqual(self.f.marcados_de([B], [marcado]), [B])
        self.assertEqual(self.f.marcados_de([A, B], [ok, marcado]), [B])
        self.assertEqual(self.f.marcados_de(["tests.m.T"], [marcado]), ["tests.m.T"])  # a classe em que todos são marcados
        self.assertEqual(self.f.marcados_de([B, C], [marcado, {"id": C, "res": "pulado"}]), [B])
        self.assertEqual(self.f.marcados_de(["tests.m.T"], [ok, marcado]), [])  # outro teste da classe dá o veredito
        self.assertEqual(self.f.marcados_de([A], [ok, marcado]), [])
        for res in ("falha", "erro"):  # o controle vermelho de verdade não se esconde atrás do aviso
            self.assertEqual(self.f.marcados_de([A, B], [{"id": A, "res": res}, marcado]), [], res)
        self.assertEqual(self.f.marcados_de([B, C], [marcado]), [])  # C não rodou: segue controle vermelho

    def test_registro_marca_o_erro_de_carga(self):  # MUTANTE-ERRO-INVALIDO
        class Falso:
            def __init__(self, ident):
                self.ident = ident

            def id(self):
                return self.ident

        registro = self.f.Registro()
        registro.addError(Falso("unittest.loader._FailedTest.tests.m"), None)
        registro.addError(Falso("tests.m.T.t"), None)
        self.assertEqual(registro.por_id["tests.m"], {"id": "tests.m", "res": "erro", "carga": True})
        self.assertEqual(registro.por_id["tests.m.T.t"], {"id": "tests.m.T.t", "res": "erro", "carga": False})


class ValidacaoDaSpec(unittest.TestCase):
    """A spec fecha na dúvida: o que não é o objeto esperado, ou aponta para fora, é inválido."""

    @classmethod
    def setUpClass(cls):
        cls.f = carregar()

    def problemas(self, *mutantes, **extra):
        return self.f.validar_spec({"pedido": "x", "mutantes": list(mutantes), **extra})

    def test_spec_valida(self):
        self.assertEqual(self.problemas(mutante()), [])

    def test_o_que_nao_e_o_objeto_esperado_e_invalido(self):
        for spec in ([], "x", None, {"pedido": "x"}, {"mutantes": []}, {"pedido": "x", "mutantes": [], "extra": 1},
                     {"pedido": 1, "mutantes": [mutante()]}):
            with self.subTest(spec):
                self.assertTrue(self.f.validar_spec(spec))

    def test_de_um_a_dezesseis_mutantes(self):  # VEL-P1P10: o teto por spec sobe de 8 para 16
        self.assertTrue(self.problemas())
        self.assertEqual(self.problemas(*[mutante(f"M{i}") for i in range(1, 17)]), [])
        self.assertTrue(self.problemas(*[mutante(f"M{i}") for i in range(1, 18)]))

    def equivalente(self, justificativa="o ramo morto nunca roda neste commit", ident="E1"):
        m = {k: v for k, v in mutante(ident, de="return 0", para="return 1").items() if k != "testes"}
        return {**m, "equivalente": justificativa}

    def test_equivalente_declarado_com_justificativa_e_valido_sem_testes(self):  # VEL-P1P10
        self.assertEqual(self.problemas(self.equivalente()), [])
        self.assertEqual(self.problemas(mutante(), self.equivalente()), [])

    def test_equivalente_sem_justificativa_ou_com_testes_mal_formados_e_invalido(self):  # COBERTURA-EQUIVALENTE
        for justificativa in ("", "curta demais", " " * 30, None, 7):
            with self.subTest(repr(justificativa)):
                self.assertTrue(self.problemas(self.equivalente(justificativa)))
        self.assertEqual(self.problemas({**self.equivalente(), "testes": ["tests.test_lib.T.test_borda"]}), [])
        for testes in ([], ["lib"], "tests.test_lib"):
            with self.subTest(testes):
                self.assertTrue(self.problemas({**self.equivalente(), "testes": testes}))
        semchave = self.equivalente()
        del semchave["equivalente"]
        self.assertTrue(self.problemas(semchave))

    def test_arquivo_fora_do_padrao_e_invalido(self):  # CA-13
        for arquivo in ("/etc/x", "../fora.py", "a/../../b.py", "./lib.py", "a//b.py", "-lib.py", "a b.py", "a;b",
                        "lib.py\n", "", "tests/test_lib.py", "tests/config.json", "tests/fixtures/a.json"):
            with self.subTest(arquivo):
                self.assertTrue(self.problemas(mutante(arquivo=arquivo)))
        self.assertEqual(self.problemas(mutante(arquivo="bin/ferramenta"), mutante("M2", arquivo="tests/catraca.py")), [])

    def test_id_de_teste_fora_do_padrao_e_invalido(self):  # CA-16
        for teste in ("tests.test_lib.T.test-x", "tests.test lib", "tests.t;rm", "tests.$(x)", "bin.x", "tests..x",
                      "tests.x.", "../tests.x", "tests.x\n"):
            with self.subTest(teste):
                self.assertTrue(self.problemas(mutante(testes=[teste])))
        self.assertTrue(self.problemas(mutante(testes=[])))

    def test_id_de_teste_com_identificador_python_nao_ascii_e_valido(self):  # MUTANTE-ID-ASCII
        for teste in ("tests.test_lib.Vermelho.test_produção_mudada_e_prova_por_asserção", "tests.teste_ção",
                      "tests.test_lib.Ação"):
            with self.subTest(teste):
                self.assertEqual(self.problemas(mutante(testes=[teste])), [])
        for teste in ("tests.ç-x", "tests.x.1a", "tests.x.ç ç", "tests.x\u00a0y", "tests", "testes.x", "tests.x․y"):
            with self.subTest(teste):
                self.assertTrue(self.problemas(mutante(testes=[teste])))

    def test_id_de_teste_que_nao_e_texto_ou_nao_normalizado_e_invalido(self):  # QA A2, A3 e review A2 do lote
        for teste in (1, None, ["tests.x"], {"a": 1}):
            with self.subTest(repr(teste)):
                try:  # a guarda some: AttributeError vira falha de asserção, que o leitor de veredito conta como morreu
                    valido = self.f.id_de_teste_valido(teste)
                except AttributeError as erro:
                    self.fail(f"id que não é texto quebrou em vez de ser recusado: {erro}")
                self.assertFalse(valido)
                self.assertTrue(self.problemas(mutante(testes=[teste])))
        for teste in ("tests.c\u0327", "tests.x.\uff21b", "outro.x", "x.tests.y"):  # fora da NFKC e raiz que não é tests
            with self.subTest(teste):
                self.assertFalse(self.f.id_de_teste_valido(teste))

    def test_troca_vazia_igual_ou_enorme_e_invalida(self):  # CA-14
        self.assertTrue(self.problemas(mutante(de="")))
        self.assertTrue(self.problemas(mutante(de="a", para="a")))
        self.assertTrue(self.problemas(mutante(de="a" * 4001)))

    def test_varias_trocas_em_listas_do_mesmo_tamanho_valem_e_o_resto_e_invalido(self):  # MUTANTE-VARIAS-TROCAS
        self.assertEqual(self.problemas(mutante(de=["x > 10", "x >= 11"], para=["x > 99", "x >= 99"])), [])
        for de, para in ((["a", "b"], ["c"]), (["a"], ["b"]), (["a", "b"], "c"), ("a", ["b", "c"]), ([], []),
                         ([f"a{i}" for i in range(3)], [f"b{i}" for i in range(3)]), (["a", 1], ["b", "c"]),
                         (["a", ""], ["b", "c"]), (["a", "b"], ["c", "b"]), (["a", "a"], ["b", "c"]), (5, "x"), ("x", None)):
            with self.subTest(de=de, para=para):
                self.assertTrue(self.problemas(mutante(de=de, para=para)))

    def test_id_repetido_ou_fora_do_padrao_e_invalido(self):
        self.assertTrue(self.problemas(mutante("M1"), mutante("M1")))
        self.assertTrue(self.problemas(mutante("M 1")))

    def test_executor_sem_leitor_e_invalido(self):  # CA-22
        self.assertTrue(self.problemas(mutante(), executor="outro"))
        self.assertEqual(self.problemas(mutante(), executor="unittest"), [])

    def test_varias_specs_do_pedido_passam_de_oito_sem_subir_o_teto_por_spec(self):  # MUTANTE-TETO
        oito = {"pedido": "x", "mutantes": [mutante(f"A{i}") for i in range(1, 9)]}
        mais = {"pedido": "x", "mutantes": [mutante(f"B{i}") for i in range(1, 7)]}
        self.assertEqual(self.f.validar_specs([oito, mais]), [])
        dezessete = {"pedido": "x", "mutantes": [mutante(f"B{i}") for i in range(1, 18)]}
        self.assertTrue(self.f.validar_specs([oito, dezessete]), "o teto de 16 continua por spec")

    def test_id_repetido_so_e_invalido_no_mesmo_pedido(self):  # MUTANTE-TETO; v049 E1.1206: pedidos diferentes passam
        a = {"pedido": "x", "mutantes": [mutante("M1")]}
        self.assertEqual(self.f.validar_specs([a, {"pedido": "y", "mutantes": [mutante("M2")]}]), [])
        self.assertEqual(self.f.validar_specs([a, {"pedido": "y", "mutantes": [mutante("M1")]}]), [],
                         "cada pedido roda na sua rodada: o mesmo id em pedidos diferentes não colide")
        self.assertEqual(self.f.validar_specs([a, {"pedido": "x", "mutantes": [mutante("M1")]}]),
                         ["id de mutante repetido entre as specs: M1"])
        self.assertTrue(self.f.validar_specs([]))

    def test_spec_dividida_do_pedido_com_sufixo_no_nome_e_no_pedido_e_do_mesmo_pedido(self):  # E14.77
        a = {"pedido": "x", "mutantes": [mutante("M1")]}
        b = {"pedido": "x-2", "mutantes": [mutante("M2")]}
        c = {"pedido": "x-3", "mutantes": [mutante("M3")]}
        self.assertEqual(self.f.validar_specs([a, b, c], ["tests/mutantes/x.json", "tests/mutantes/x-2.json",
                                                         "x-3.json"]), [])
        # o mesmo id só colide no mesmo pedido (E1.1206): a dividida certa repete, a de pedido diferente roda à parte
        repetido = ["id de mutante repetido entre as specs: M1"]
        b1 = {"pedido": "x-2", "mutantes": [mutante("M1")]}
        self.assertEqual(self.f.validar_specs([a, b1], ["x.json", "tests/mutantes/x-2.json"]), repetido)
        # o sufixo do pedido sem o do nome, ou o contrário, ou sufixo diferente do nome: pedidos diferentes
        for nome in ("x.json", "x-3.json", "y-2.json", "x-2.txt"):
            with self.subTest(nome=nome):
                self.assertEqual(self.f.validar_specs([a, b1], ["x.json", nome]), [])
        self.assertEqual(self.f.validar_specs([a, {"pedido": "y-2", "mutantes": [mutante("M1")]}],
                                              ["x.json", "x-2.json"]), [])
        self.assertEqual(self.f.validar_specs([a, {"pedido": "x-a", "mutantes": [mutante("M1")]}],
                                              ["x.json", "x-a.json"]), [], "o sufixo é número")


class Encerramento(unittest.TestCase):
    """L33: depois do sinal ou do erro de um processo, nenhum teste novo começa."""

    @classmethod
    def setUpClass(cls):
        cls.f = carregar()

    def test_rodar_depois_do_encerramento_nao_lanca_processo(self):
        self.addCleanup(self.f.ABORTAR.clear)
        self.f.ABORTAR.set()
        with mock.patch.object(self.f.subprocess, "Popen") as popen:
            self.assertIsNone(self.f.rodar(Path("."), ["tests.m.T.t"], "registro.jsonl", 5))
        popen.assert_not_called()


class ArvoreQueMuda(unittest.TestCase):
    """MUTANTE-ARVORE-MUDOU: a árvore se confere a cada mutante pronto; a primeira mudança para a rodada já."""

    @classmethod
    def setUpClass(cls):
        cls.f = carregar()

    def rodada(self, sujar_depois_de, sujeira=" M lib.py\n?? novo.txt\n"):
        """Dublês do `git status` e do `provar`: o mutante `sujar_depois_de` suja a árvore ao terminar; o M2 espera o
        sinal de parada (no máximo 5 s) e conta se o recebeu, se chegou a sair da fila; o M3 só anota que rodou."""
        estado, chamados, parada = {"status": ""}, [], []

        def git(*args, cwd=None):
            self.assertEqual(args, ("status", "--porcelain"))
            return estado["status"]

        def provar(m, *resto):
            chamados.append(m["id"])
            if m["id"] == "M2":
                parada.append(self.f.ABORTAR.wait(5))
                time.sleep(0.5)  # a parada cancela o M3 antes de ele sair da fila
            if m["id"] == sujar_depois_de:
                estado["status"] = sujeira
            return f"{m['id']} · morreu · lib.py:2", 0, True

        self.addCleanup(self.f.ABORTAR.clear)
        specs = [(b"{}", {"pedido": "x", "mutantes": [mutante("M1"), mutante("M2"), mutante("M3")]})]
        with mock.patch.object(self.f, "git", git), mock.patch.object(self.f, "provar", provar), \
                mock.patch.object(self.f, "anotar") as anotar, \
                mock.patch("sys.stdout", new_callable=io.StringIO) as saida, \
                mock.patch("sys.stderr", new_callable=io.StringIO) as erro:
            codigo = self.f.principal(specs, "a" * 40, 5)
        return codigo, saida.getvalue(), erro.getvalue(), chamados, parada, anotar

    def test_a_primeira_mudanca_para_a_rodada_no_mutante_seguinte_e_diz_o_que_mudou(self):
        codigo, saida, erro, chamados, parada, anotar = self.rodada("M1")
        self.assertEqual(codigo, 2, saida + erro)
        self.assertIn("parei depois do mutante M1 (1 de 3 prontos)", erro)
        self.assertIn("   M lib.py\n  ?? novo.txt\n", erro)
        self.assertIn("a rodada recomeça do zero", erro)
        self.assertTrue(all(parada), "o M2 em curso não recebeu o sinal de parada")  # ou foi cancelado na fila
        self.assertNotIn("M3", chamados, "o mutante da fila rodou depois da mudança")
        self.assertNotIn("morreu", saida, "resultado de rodada com a árvore mudada saiu como prova")
        anotar.assert_not_called()

    def test_arvore_parada_roda_todos_e_nao_avisa(self):
        codigo, saida, erro, chamados, parada, anotar = self.rodada(None)
        self.assertEqual(codigo, 0, saida + erro)
        self.assertEqual(chamados, ["M1", "M2", "M3"])
        self.assertEqual(parada, [False])
        self.assertNotIn("árvore", erro)
        for ident in ("M1", "M2", "M3"):
            self.assertIn(f"{ident} · morreu", saida)

    def na_pasta(self):
        """Uma raiz de brinquedo como pasta atual, com docs/reviews, docs/qa, docs/security e bin/."""
        pasta = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, pasta, True)
        for sub in ("docs/reviews", "docs/qa", "docs/security", "bin"):
            (pasta / sub).mkdir(parents=True)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(pasta)
        return pasta

    def test_parecer_solto_nas_tres_pastas_nao_para_a_rodada(self):
        """I-289: o parecer ainda não commitado em docs/reviews, docs/qa ou docs/security não é mudança da árvore."""
        self.na_pasta()
        for pasta in ("reviews", "qa", "security"):
            with self.subTest(pasta=pasta):
                codigo, saida, erro, chamados, _, _ = self.rodada("M1", f"?? docs/{pasta}/v049.md\n")
                self.assertEqual(codigo, 0, saida + erro)
                self.assertEqual(chamados, ["M1", "M2", "M3"])
                self.assertNotIn("árvore", erro)

    def test_nao_rastreado_fora_do_parecer_ainda_para_a_rodada(self):
        """Código, tests/ e bin/ não rastreados seguem parando a rodada; e os ataques ao filtro do parecer: código com
        extensão .py em docs/reviews, link simbólico em docs/qa para bin/ e nome com ../."""
        pasta = self.na_pasta()
        (pasta / "bin" / "alvo").write_text("print(1)\n")
        os.symlink(pasta / "bin" / "alvo", pasta / "docs" / "qa" / "v049.md")
        for linha in ("?? tests/test_novo.py", "?? bin/novo", "?? novo.py", "?? docs/reviews/v049.py",
                      "?? docs/qa/v049.md", "?? docs/reviews/../../bin/x.md", "?? docs/reviews/sub/v049.md"):
            with self.subTest(linha=linha):
                codigo, saida, erro, chamados, _, _ = self.rodada("M1", linha + "\n")
                self.assertEqual(codigo, 2, saida + erro)
                self.assertIn(f"  {linha}\n", erro)
                self.assertNotIn("M3", chamados)


class Execucao(unittest.TestCase):
    """Roda o script de verdade num repositório de brinquedo, com a spec fora dele."""

    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        base = Path(self._t.name)
        self.dir, self.tmp, self.fora = base / "repo", base / "tmp", base / "fora"
        for pasta in (self.dir, self.tmp, self.fora):
            pasta.mkdir()
        git(self.dir, "init", "-q", "-b", "develop")
        self.gravar("lib.py", LIB)
        self.gravar("tests/test_lib.py", TESTE)
        self.gravar(".gitignore", ".forge\n")
        self.salvar()

    def gravar(self, nome, texto):
        alvo = self.dir / nome
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(texto, encoding="utf-8")

    def salvar(self):
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-qm", "c")

    def spec(self, *mutantes, nome="spec.json", **extra):
        caminho = Path(self._t.name) / nome
        caminho.write_text(json.dumps({"pedido": "x", "mutantes": list(mutantes), **extra}), encoding="utf-8")
        return str(caminho)

    def rodar(self, spec, *args, **env):
        return subprocess.run([sys.executable, str(FERRAMENTA), spec, *args], cwd=self.dir,
                              env=ambiente_isolado(self._t.name, TMPDIR=str(self.tmp), **env), capture_output=True,
                              text=True)

    def test_ambiente_do_filho_nao_herda_o_de_quem_roda_o_teste(self):  # S7, S8, X12 (E1.1792)
        de_fora = {"FORGE_ENTRADA": "push", "FORGE_NPROC": "1", "FORGE_PROC": "/nada", "FORGE_SEMAFORO_ESPERA_S": "0",
                   "PYTHONPATH": "/nada", "CLAUDE_PROJECT_DIR": str(self.dir)}
        with mock.patch.dict(os.environ, de_fora):
            env = ambiente_isolado(self._t.name, TMPDIR=str(self.tmp))
            r = self.rodar(self.spec(mutante()))
        herdadas = sorted(k for k in env if k.startswith(("FORGE_", "PYTHON", "CLAUDE_")) and k != "FORGE_MAQUINA")
        self.assertEqual(herdadas, [])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue((Path(self._t.name) / "maquina").is_dir(), "a vez não passou pela máquina privada")
        self.assertNotIn("semáforo indisponível", r.stderr)
        self.assertNotIn("sem a vez", r.stderr)

    def test_mutante_que_o_teste_derruba_morre_e_sai_0(self):
        spec = self.spec(mutante())
        antes = git(self.dir, "status", "--porcelain")
        r = self.rodar(spec)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("M1 · morreu · lib.py:2", r.stdout)
        self.assertIn(hashlib.sha256(Path(spec).read_bytes()).hexdigest(), r.stdout)
        self.assertIn("rev=" + git(self.dir, "rev-parse", "HEAD")[:12], r.stdout)
        self.assertEqual(git(self.dir, "status", "--porcelain"), antes)  # CA-18
        self.assertEqual((self.dir / "lib.py").read_text(encoding="utf-8"), LIB)
        self.assertEqual(list(self.tmp.iterdir()), [], "sobrou cópia em $TMPDIR")

    def test_dois_mortos_e_um_sobrevivente_saem_1_com_uma_linha_por_mutante(self):  # CA-17
        spec = self.spec(mutante("M1"), mutante("M2", para="x > 99"), mutante("M3", para="x > 9"))
        r = self.rodar(spec)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        for linha in ("M1 · morreu · lib.py:2", "M2 · morreu · lib.py:2", "M3 · sobreviveu · lib.py:2"):
            self.assertIn(linha, r.stdout)  # a troca de um não vaza para a cópia do seguinte

    def test_ids_roda_so_os_mutantes_pedidos(self):  # v0478 E17.1, FORGE-MUTANTE-POR-ID
        spec = self.spec(mutante("M1"), mutante("M2", para="x > 99"), mutante("M3", para="x > 9"))
        r = self.rodar(spec, "--ids", "M2,M1")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("só os ids: M2, M1", r.stdout)
        self.assertEqual([x.split(" · ")[0] for x in r.stdout.splitlines() if " · " in x], ["M1", "M2"])

    def test_id_que_a_spec_nao_declara_recusa_com_a_lista_e_nada_roda(self):  # v0478 E17.1
        spec = self.spec(mutante("M1"), mutante("M3", para="x > 9"))
        for ids, falta in (("M1,M9", "'M9'"), ("", "''"), ("M1,", "''")):
            with self.subTest(ids=ids):
                r = self.rodar(spec, "--ids", ids)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn(f"id que as specs não declaram: {falta}; os ids das specs: M1, M3", r.stderr)
                self.assertNotIn("morreu", r.stdout)
                self.assertNotIn("sobreviveu", r.stdout)
                self.assertEqual(list(self.tmp.iterdir()), [], "rodou mutante com id recusado")

    def test_ids_vem_com_spec_e_aparece_na_ajuda(self):  # v0478 E17.1
        r = self.rodar("--cobertura", "--base", "HEAD", "--ids", "M1")
        self.assertEqual(r.returncode, 2)
        self.assertIn("--ids vem com SPEC", r.stderr)
        ajuda = self.rodar("--help")
        self.assertEqual(ajuda.returncode, 0)
        self.assertIn("--ids", ajuda.stdout)

    def test_guardas_que_se_cobrem_so_morrem_com_as_trocas_juntas(self):  # MUTANTE-VARIAS-TROCAS
        self.gravar("lib.py", "def limite(x):\n    if x > 10:\n        return 2\n    if x >= 11:\n        return 2\n    return 0\n")
        self.salvar()
        juntas = mutante("M3", de=["x > 10", "x >= 11"], para=["x > 99", "x >= 99"])
        r = self.rodar(self.spec(mutante("M1", para="x > 99"), mutante("M2", de="x >= 11", para="x >= 99"), juntas))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        for linha in ("M1 · sobreviveu · lib.py:2", "M2 · sobreviveu · lib.py:4", "M3 · morreu · lib.py:2"):
            self.assertIn(linha, r.stdout)
        self.assertEqual(list(self.tmp.iterdir()), [], "sobrou cópia em $TMPDIR")

    def test_par_isca_que_morre_sozinho_torna_o_mutante_invalido(self):  # MUTANTE-VARIAS-TROCAS, sondas S2 e S3 (#846)
        self.gravar("lib.py", "def limite(x, y=0):\n    if y > 500:\n        return 3\n    if x > 10:\n        return 2\n"
                              "    return 0\n")
        self.salvar()
        iscas = {"S2": (["if y > 500:", "        return 2\n"], ["if y > 5000:", "        return 3\n"], 5),
                 "S3": (["if y > 500:", "if x > 10:"], ["if y > 5000:", "if x > 99:"], 4)}
        for sonda, (de, para, par) in iscas.items():
            with self.subTest(sonda):
                r = self.rodar(self.spec(mutante("M1", de="if y > 500:", para="if y > 5000:"),
                                         mutante("M2", de=de, para=para)))
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("M1 · sobreviveu · lib.py:2", r.stdout)
                self.assertIn(f"M2 · inválido · lib.py:2 (par com lib.py:{par}) · o par 2 morre sozinho: vira mutante próprio",
                              r.stdout)
                self.assertEqual(list(self.tmp.iterdir()), [], "sobrou cópia em $TMPDIR")

    def test_isca_de_tres_pares_e_recusada_antes_de_rodar(self):  # MUTANTE-VARIAS-TROCAS, sonda S4 (#846)
        self.gravar("lib.py", "def limite(x, y=0):\n    if y > 500:\n        return 3\n    if x < 0:\n        return 0\n"
                              "    if x <= -1:\n        return 0\n    return x\n")
        self.gravar("tests/test_lib.py", "import unittest\nimport lib\n\n\nclass T(unittest.TestCase):\n"
                                         "    def test_negativo(self):\n        self.assertEqual(lib.limite(-5), 0)\n")
        self.salvar()
        isca = mutante("M2", de=["if y > 500:", "if x < 0:", "if x <= -1:"],
                       para=["if y > 5000:", "if x < -100:", "if x <= -100:"], testes=("tests.test_lib.T.test_negativo",))
        r = self.rodar(self.spec(isca))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("spec inválida; nada foi executado", r.stderr)
        self.assertIn("M2: guarda, arquivo, de e para são texto (ou de e para em listas do mesmo tamanho, de 2 pares)",
                      r.stderr)
        self.assertNotIn("morreu", r.stdout)
        self.assertEqual(list(self.tmp.iterdir()), [], "rodou o mutante recusado")

    def test_par_escudo_que_morre_nomeia_as_duas_linhas(self):  # MUTANTE-VARIAS-TROCAS, sonda S7 e A3 da segurança (#846)
        self.gravar("lib.py", "def limite(x, y=0):\n    if x < 0:\n        return 0\n    if y > 500:\n        return 3\n"
                              "    return max(x, 0)\n")
        self.gravar("tests/test_lib.py", "import unittest\nimport lib\n\n\nclass T(unittest.TestCase):\n"
                                         "    def test_negativo(self):\n        self.assertEqual(lib.limite(-5), 0)\n")
        self.salvar()
        escudo = mutante("M2", de=["if y > 500:", "if x < 0:"], para=["if y < 500:", "if x < -100:"],
                         testes=("tests.test_lib.T.test_negativo",))
        r = self.rodar(self.spec(escudo))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("M2 · morreu · lib.py:4 (par com lib.py:2)", r.stdout)

    def test_par_que_nao_roda_sozinho_torna_o_mutante_invalido(self):  # MUTANTE-VARIAS-TROCAS
        self.gravar("lib.py", "def limite(x):\n    if (x > 10):\n        return 2\n    return 0\n")
        self.salvar()
        juntas = mutante(de=["(x >", "10)"], para=["[x >", "10]"], testes=("tests.test_lib.T.test_baixo",))
        r = self.rodar(self.spec(juntas))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("M1 · inválido · lib.py:2 (par com lib.py:2) · o par 1 não roda sozinho: a troca quebra a sintaxe",
                      r.stdout)

    def test_varias_trocas_com_um_trecho_ausente_ou_sobreposto_sao_invalidas(self):  # MUTANTE-VARIAS-TROCAS
        casos = {"ausente": (["x > 10", "x > 11"], ["x > 99", "x > 98"], "o trecho aparece 0 vezes no arquivo (precisa "
                             "de exatamente uma): 'x > 11'"),
                 "sobreposto": (["if x > 10", "x > 10:"], ["if x > 99", "x > 98:"], "as trocas se sobrepõem no arquivo")}
        for nome, (de, para, motivo) in casos.items():
            with self.subTest(nome):
                r = self.rodar(self.spec(mutante(de=de, para=para)))
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn(f"M1 · inválido · lib.py · {motivo}", r.stdout)

    def test_de_com_zero_ou_duas_ocorrencias_sai_2(self):  # CA-14
        for de in ("x > 11", "return"):
            with self.subTest(de):
                r = self.rodar(self.spec(mutante(de=de, para="y")))
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("inválido", r.stdout)

    def test_controle_vermelho_sai_2(self):  # CA-12
        self.gravar("tests/test_lib.py", TESTE + "\n    def test_ruim(self):\n        self.fail('x')\n")
        self.salvar()
        r = self.rodar(self.spec(mutante(testes=["tests.test_lib.T.test_borda", "tests.test_lib.T.test_ruim"])))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("controle vermelho", r.stdout)
        self.assertNotIn("fora do commit", r.stdout)  # o teste está no commit e falha de verdade

    def test_controle_vermelho_por_teste_fora_do_commit_diz_qual_teste_falta_commitar(self):
        self.gravar("tests/test_lib.py", TESTE + "\n    def test_novo(self):\n        self.assertTrue(lib.limite(11))\n")
        self.gravar("tests/test_outro.py", TESTE)  # nem o módulo está no commit
        sha = git(self.dir, "rev-parse", "HEAD")[:12]
        for teste in ("tests.test_lib.T.test_novo", "tests.test_outro.T.test_borda"):
            with self.subTest(teste):
                r = self.rodar(self.spec(mutante(testes=["tests.test_lib.T.test_borda", teste])))
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn(f"M1 · controle vermelho · lib.py · teste fora do commit {sha}: {teste} (commite o teste",
                              r.stdout)

    def test_log_que_nao_se_grava_vira_aviso_e_o_veredito_fica(self):  # candidata 8 da retro 0.45.6
        (self.dir / ".forge" / "run" / "testes.log").mkdir(parents=True)  # o root grava em arquivo só leitura; a pasta, não
        r = self.rodar(self.spec(mutante()))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("M1 · morreu · lib.py:2", r.stdout)
        self.assertIn("forge-mutante: aviso: não gravei .forge/run/testes.log", r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    def test_mutante_que_leva_o_teste_a_erro_morre_por_erro_e_sai_0(self):  # MUTANTE-ERRO-INVALIDO
        r = self.rodar(self.spec(mutante(de="return 2", para="return None + 2")))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("M1 · morreu · lib.py:3 · (erro)", r.stdout)

    def test_teste_que_da_erro_tambem_sem_o_mutante_sai_2_e_nunca_morreu(self):  # MUTANTE-ERRO-INVALIDO
        self.gravar("tests/test_lib.py", TESTE + "\n    def test_quebrado(self):\n        raise KeyError('x')\n")
        self.salvar()
        r = self.rodar(self.spec(mutante(de="return 2", para="return None + 2",
                                         testes=["tests.test_lib.T.test_quebrado"])))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("controle vermelho", r.stdout)
        self.assertNotIn("morreu", r.stdout)

    def test_teste_inexistente_sai_2_e_nunca_morreu(self):  # CA-11
        r = self.rodar(self.spec(mutante(testes=["tests.test_lib.T.test_nao_existe"])))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertNotIn("morreu", r.stdout)

    def test_troca_que_quebra_a_sintaxe_sai_2_e_nao_conta_como_morreu(self):  # CA-10
        r = self.rodar(self.spec(mutante(de="return 2", para="return (")))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("sintaxe", r.stdout)
        self.assertNotIn("morreu", r.stdout)

    def test_arquivo_invalido_sai_2_sem_executar_nada(self):  # CA-13
        for arquivo in ("../fora.py", "/etc/passwd", "tests/test_lib.py"):
            with self.subTest(arquivo):
                r = self.rodar(self.spec(mutante(arquivo=arquivo, de="x", para="y")))
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("nada foi executado", r.stderr)

    def test_link_simbolico_para_fora_sai_2_e_o_alvo_fica_intacto(self):  # CA-13
        alvo = self.fora / "alvo.py"
        alvo.write_text("x = 1\n", encoding="utf-8")
        hash_antes = hashlib.sha256(alvo.read_bytes()).hexdigest()
        (self.dir / "link.py").symlink_to(alvo)
        (self.dir / "pasta").symlink_to(self.fora)
        self.salvar()
        for arquivo in ("link.py", "pasta/alvo.py"):
            with self.subTest(arquivo):
                r = self.rodar(self.spec(mutante(arquivo=arquivo, de="x = 1", para="x = 2")))
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("link simbólico", r.stdout)
                self.assertEqual(hashlib.sha256(alvo.read_bytes()).hexdigest(), hash_antes)

    def equivalente(self, **troca):
        return {"id": "E1", "guarda": "limite", "arquivo": "lib.py", "de": "return 0", "para": "return 1",
                "equivalente": "o retorno padrão não muda o resultado observável", **troca}

    def test_equivalente_declarado_nao_roda_nao_da_rc_1_e_sai_na_linha_propria(self):  # VEL-P1P10
        r = self.rodar(self.spec(mutante(), self.equivalente()))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("equivalente: E1 · o retorno padrão não muda o resultado observável\n", r.stdout)
        self.assertNotIn("E1 · sobreviveu", r.stdout)

    def test_equivalente_com_o_trecho_ausente_ou_repetido_sai_2(self):  # VEL-P1P10
        for de in ("return 9", "return"):
            with self.subTest(de):
                r = self.rodar(self.spec(self.equivalente(de=de)))
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("E1 · inválido", r.stdout)
                r = self.rodar(self.spec(mutante(), self.equivalente(de=de)))  # com um mutante que morre, só o equivalente inválido dá o 2
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("E1 · inválido", r.stdout)

    def test_spec_so_de_equivalentes_sem_testes_nao_sai_0(self):  # COBERTURA-EQUIVALENTE (b)
        r = self.rodar(self.spec(self.equivalente()))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("nenhum teste rodou", r.stderr)

    def test_equivalente_com_testes_roda_e_o_que_eles_matam_e_invalido(self):  # COBERTURA-EQUIVALENTE (c)
        r = self.rodar(self.spec(mutante(), self.equivalente(testes=["tests.test_lib.T.test_baixo"])))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("E1 · inválido · lib.py:4 · declarado equivalente, mas os testes listados o matam", r.stdout)
        r = self.rodar(self.spec(self.equivalente(testes=["tests.test_lib.T.test_borda"])))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("E1 · equivalente · lib.py:4\n", r.stdout)

    def test_equivalente_sem_justificativa_barra_a_spec_antes_de_rodar(self):  # VEL-P1P10
        r = self.rodar(self.spec(mutante(), self.equivalente(equivalente="curta")))
        self.assertEqual(r.returncode, 2)
        self.assertIn("nada foi executado", r.stderr)

    def test_mais_de_dezesseis_mutantes_sai_2(self):
        r = self.rodar(self.spec(*[mutante(f"M{i}") for i in range(1, 18)]))
        self.assertEqual(r.returncode, 2)
        self.assertIn("nada foi executado", r.stderr)

    def test_duas_specs_do_mesmo_pedido_rodam_juntas_com_o_hash_de_cada_uma(self):  # MUTANTE-TETO
        a = self.spec(mutante("M1"), nome="x-1.json")
        b = self.spec(mutante("M2", para="x > 9"), nome="x-2.json")
        r = self.rodar(a, b)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("M1 · morreu · lib.py:2", r.stdout)
        self.assertIn("M2 · sobreviveu · lib.py:2", r.stdout)
        for caminho in (a, b):
            self.assertIn("spec=" + hashlib.sha256(Path(caminho).read_bytes()).hexdigest(), r.stdout)

    def test_segunda_spec_invalida_barra_tudo_antes_de_rodar(self):  # MUTANTE-TETO
        a = self.spec(mutante("M1"), nome="x-1.json")
        b = self.spec(*[mutante(f"B{i}") for i in range(1, 18)], nome="x-2.json")
        r = self.rodar(a, b)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("nada foi executado", r.stderr)
        self.assertNotIn("morreu", r.stdout)

    def test_specs_de_pedidos_diferentes_rodam_uma_rodada_por_pedido_num_log_so(self):  # v049 E1.1206
        a = self.spec(mutante("M1"), nome="x-1.json")
        b = self.spec(mutante("M1", para="x > 9"), nome="y 1.json", pedido="y")
        c = self.spec(mutante("M3"), nome="x-2.json")
        r = self.rodar(a, b, c, "--log")
        self.assertEqual(r.returncode, 1, "o rc é o pior das rodadas: " + r.stdout + r.stderr)
        self.assertEqual([linha.split(" rev=")[0] for linha in r.stdout.splitlines()
                          if linha.startswith("forge-mutante: pedido=")],
                         ["forge-mutante: pedido=x", "forge-mutante: pedido=y"], "uma rodada por pedido, na ordem")
        self.assertIn("M1 · morreu · lib.py:2", r.stdout)
        self.assertIn("M3 · morreu · lib.py:2", r.stdout)
        self.assertIn("M1 · sobreviveu · lib.py:2", r.stdout)
        linhas = (self.tmp / "forge-mutantes-develop.log").read_text(encoding="utf-8").splitlines()
        self.assertEqual(linhas[0], "head=" + git(self.dir, "rev-parse", "HEAD").strip())
        self.assertEqual(linhas[-1], "rc=1")
        self.assertEqual(sum(linha.startswith("forge-mutante: pedido=") for linha in linhas), 2, "um log só, com as duas")
        for caminho in (a, b, c):
            self.assertIn("spec=" + hashlib.sha256(Path(caminho).read_bytes()).hexdigest(), "\n".join(linhas))

    def test_sobrevivente_no_primeiro_pedido_da_rc_1_mesmo_com_o_ultimo_limpo(self):  # v049 E1.1211
        y = self.spec(mutante("M1", para="x > 9"), nome="y.json", pedido="y")
        x = self.spec(mutante("M1"), nome="x.json")
        r = self.rodar(y, x, "--log")
        self.assertEqual(r.returncode, 1, "o rc combina todas as rodadas, não só a última: " + r.stdout + r.stderr)
        self.assertEqual([linha.split(" rev=")[0] for linha in r.stdout.splitlines()
                          if linha.startswith("forge-mutante: pedido=")],
                         ["forge-mutante: pedido=y", "forge-mutante: pedido=x"], "o pedido com sobrevivente vem antes")
        self.assertIn("M1 · sobreviveu · lib.py:2", r.stdout)
        self.assertIn("M1 · morreu · lib.py:2", r.stdout)
        linhas = (self.tmp / "forge-mutantes-develop.log").read_text(encoding="utf-8").splitlines()
        self.assertEqual(linhas[-1], "rc=1")

    def test_pedido_sem_mutante_escolhido_nao_roda_rodada_vazia(self):  # v049 E1.1206
        a = self.spec(mutante("M1"), nome="x.json")
        b = self.spec(mutante("M2"), nome="y.json", pedido="y")
        r = self.rodar(a, b, "--ids", "M1")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("pedido=y", r.stdout)
        self.assertNotIn("nenhum teste rodou", r.stderr)

    def test_arvore_suja_com_spec_diferente_da_do_commit_recusa_antes_de_rodar(self):  # v047 E1.283
        self.gravar("tests/mutantes/x.json", json.dumps({"pedido": "x", "mutantes": [mutante()]}))
        self.salvar()
        spec = str(self.dir / "tests" / "mutantes" / "x.json")
        self.gravar("notas.txt", "árvore suja, spec igual à do commit\n")
        r = self.rodar(spec)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("M1 · morreu", r.stdout)
        for nome, texto in {"tests/mutantes/x.json": json.dumps({"pedido": "x", "mutantes": [mutante(para="x > 11")]}),
                            "tests/mutantes/nova.json": json.dumps({"pedido": "x", "mutantes": [mutante("M2")]})}.items():
            with self.subTest(nome):
                self.gravar(nome, texto)
                r = self.rodar(str(self.dir / nome))
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn(f"árvore suja e spec diferente da do commit {git(self.dir, 'rev-parse', 'HEAD')[:12]} "
                              f"({nome})", r.stderr)
                self.assertNotIn("morreu", r.stdout)
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-qm", "spec nova")
        r = self.rodar(str(self.dir / "tests" / "mutantes" / "nova.json"), "--rev", "HEAD~1")
        self.assertEqual(r.returncode, 0, "árvore limpa: a spec de fora do --rev roda " + r.stdout + r.stderr)

    def test_teste_com_nome_nao_ascii_roda_e_mata(self):  # MUTANTE-ID-ASCII
        self.gravar("tests/test_lib.py", TESTE + "\n    def test_borda_ação(self):\n        self.assertEqual(lib.limite(11), 2)\n")
        self.salvar()
        r = self.rodar(self.spec(mutante(testes=["tests.test_lib.T.test_borda_ação"])))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("M1 · morreu · lib.py:2", r.stdout)

    def test_modulo_com_metacaractere_sai_2_e_nada_roda(self):  # CA-16
        marca = self.fora / "marca"
        for teste in (f"tests.x;touch {marca}", f"tests.$(touch {marca})", "tests.x y"):
            with self.subTest(teste):
                r = self.rodar(self.spec(mutante(testes=[teste])))
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertFalse(marca.exists())

    # ---- L33 (M4): k processos, um clone cada ----
    def com_testes_de_pid(self, *nomes, corpo="__import__('time').sleep(60)"):
        """Acrescenta ao teste um método por nome: grava o pid e o cwd em `fora/` e roda `corpo`."""
        extra = "".join(f"\n    def {n}(self):\n        d = {str(self.fora)!r}\n        os = __import__('os')\n"
                        f"        open(d + '/pid-' + str(os.getpid()), 'w').write(os.getcwd())\n        {corpo}\n" for n in nomes)
        self.gravar("tests/test_lib.py", TESTE + extra)
        self.salvar()

    def test_k_processos_dao_o_mesmo_veredito_que_em_serie(self):  # L33, C-33a
        casos = {"1 sobrevive": [mutante("M1"), mutante("M2", para="x > 99"), mutante("M3", para="x > 9")],
                 "todos morrem": [mutante("M1"), mutante("M2", para="x > 99"), mutante("M3", para="x > 90")],
                 "um inválido": [mutante("M1"), mutante("M2", de="x > 11"), mutante("M3", para="x > 9")]}
        for nome, mutantes in casos.items():
            with self.subTest(nome):
                spec = self.spec(*mutantes)
                serie, paralelo = self.rodar(spec, "--processos", "1"), self.rodar(spec, "--processos", "3")
                self.assertEqual((paralelo.returncode, paralelo.stdout), (serie.returncode, serie.stdout), paralelo.stderr)
                self.assertEqual(serie.returncode, {"1 sobrevive": 1, "todos morrem": 0, "um inválido": 2}[nome], serie.stdout)
                self.assertEqual(list(self.tmp.iterdir()), [], "sobrou cópia em $TMPDIR")

    def test_cada_processo_roda_na_sua_copia(self):  # L33, T-33
        self.com_testes_de_pid("test_copia", corpo="pass")
        spec = self.spec(*[mutante(f"M{i}", para=f"x > 9{i}", testes=["tests.test_lib.T.test_copia"]) for i in range(1, 4)])
        r = self.rodar(spec, "--processos", "3")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)  # os três sobrevivem: o teste não olha a lib
        copias = {p.read_text(encoding="utf-8") for p in self.fora.glob("pid-*")}
        self.assertEqual(len(copias), 3, copias)  # o controle e cada mutante ficam na pasta de um mutante, três pastas
        self.assertTrue(all(str(self.tmp) in c for c in copias), copias)

    def test_processos_fora_da_faixa_sai_2(self):  # L33, C-33b
        for k in ("0", "5", "-1"):
            with self.subTest(k):
                r = self.rodar(self.spec(mutante()), "--processos", k)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("--processos vai de 1 a 4", r.stderr)

    def test_processo_que_cai_e_sem_veredito_nunca_morreu_e_os_outros_seguem(self):  # L33, T-33
        self.com_testes_de_pid("test_cai", corpo="__import__('os').kill(__import__('os').getpid(), 9)")
        cai = mutante("M4", de="return 2", para="return __import__('os').kill(__import__('os').getpid(), 9)")
        spec = self.spec(mutante("M1"), mutante("M2", testes=["tests.test_lib.T.test_cai"]), mutante("M3", para="x > 90"),
                         cai)
        r = self.rodar(spec, "--processos", "3")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("M1 · morreu · lib.py:2", r.stdout)
        self.assertIn("M2 · sem veredito", r.stdout)
        self.assertIn("M4 · sem veredito · lib.py:3\n", r.stdout)  # o executor do mutante cai sem registro
        self.assertNotIn("prazo", r.stdout)  # sem registro não vira estouro de prazo (MUTANTE-PRAZO-SEM-MOTIVO)
        self.assertNotIn("M2 · morreu", r.stdout)
        self.assertIn("M3 · morreu · lib.py:2", r.stdout)

    def test_sigterm_no_meio_mata_todos_os_processos_e_apaga_as_copias(self):  # L33, C-33a
        self.com_testes_de_pid("test_a", "test_b", "test_c")
        spec = self.spec(*[mutante(f"M{i}", testes=[f"tests.test_lib.T.test_{c}"]) for i, c in zip((1, 2, 3), "abc")])
        p = subprocess.Popen([sys.executable, str(FERRAMENTA), spec, "--processos", "3"], cwd=self.dir,
                             env=ambiente_isolado(self._t.name, TMPDIR=str(self.tmp)), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            limite = time.monotonic() + 60
            while len(list(self.fora.glob("pid-*"))) < 3:
                self.assertLess(time.monotonic(), limite, "os três processos de teste não subiram")
                time.sleep(0.1)
            pids = [int(x.name[4:]) for x in self.fora.glob("pid-*")]
            p.send_signal(signal.SIGTERM)
            try:
                codigo = p.wait(timeout=20)  # os testes dormem 60 s: sair antes disso é o sinal que os matou
            except subprocess.TimeoutExpired:
                self.fail("o forge-mutante não saiu em 20 s depois do SIGTERM")
            self.assertEqual(codigo, 143)
        finally:
            if p.poll() is None:
                p.kill()
            p.communicate()
        self.assertEqual(list(self.tmp.iterdir()), [], "sobrou cópia em $TMPDIR")
        for pid in pids:
            for _ in range(50):
                try:
                    os.kill(pid, 0)
                except ProcessLookupError:
                    break
                time.sleep(0.1)
            else:
                self.fail(f"o processo de teste {pid} segue vivo")

    def test_sinal_no_segundo_plano_sai_sem_veredito_com_motivo_e_fecha_o_log(self):  # E1.1282, I-260
        self.com_testes_de_pid("test_a")
        # o M2 fica na fila (em série) e o sinal o cancela: cancelado não conta como pronto
        spec = self.spec(mutante("M1", testes=["tests.test_lib.T.test_a"]),
                         mutante("M2", para="x > 99", testes=["tests.test_lib.T.test_a"]))
        log = self.tmp / "forge-mutantes-develop.log"
        # E1.1306: a vez é de quem roda este teste (a mutação, a suíte, o CI); sem isto, o forge-mutante de dentro pede a
        # vez ao semáforo da máquina ou mede a carga e, com a máquina cheia, sai 2 antes de o teste subir (controle vermelho)
        ambiente = ambiente_isolado(self._t.name, TMPDIR=str(self.tmp), FORGE_ENTRADA="push")
        # E1.1604: o SIGINT (Ctrl-C ou kill -INT no segundo plano) saía com traceback e o log fechava com rc=2; o filho
        # nasce com o SIGINT padrão, porque quem roda este teste em segundo plano pode tê-lo ignorado (o filho herdaria)
        for sinal in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
            with self.subTest(sinal.name):
                for pid in self.fora.glob("pid-*"):
                    pid.unlink()
                p = subprocess.Popen([sys.executable, "-I", str(FERRAMENTA), spec, "--log"], cwd=self.dir,
                                     env=ambiente, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                     preexec_fn=lambda: signal.signal(signal.SIGINT, signal.SIG_DFL))
                try:
                    limite = time.monotonic() + 60
                    while not list(self.fora.glob("pid-*")):
                        self.assertIsNone(p.poll(), "o forge-mutante saiu antes do teste subir")
                        self.assertLess(time.monotonic(), limite, "o processo de teste não subiu")
                        time.sleep(0.1)
                    p.send_signal(sinal)
                    saida, erros = p.communicate(timeout=20)
                finally:
                    if p.poll() is None:
                        p.kill()
                        p.communicate()
                self.assertNotIn("Traceback", erros)
                self.assertEqual(p.returncode, 128 + sinal)
                motivo = (f"forge-mutante: sem veredito · a rodada parou pelo sinal (saída {128 + sinal}) com 0 de 2 "
                          "mutantes prontos; nada foi provado.")
                self.assertIn(motivo, saida)
                linhas = log.read_text(encoding="utf-8").splitlines()
                self.assertTrue(linhas[-2].startswith(motivo), linhas)
                self.assertEqual(linhas[-1], f"rc={128 + sinal}")
                self.assertEqual([x.name for x in self.tmp.iterdir()], [log.name], "sobrou cópia em $TMPDIR")

    def test_expected_failure_sai_2_com_aviso_proprio_e_o_sucesso_inesperado_segue_falha(self):  # E1.4179
        marca = "\n    @unittest.expectedFailure\n    def "
        self.gravar("tests/test_lib.py", TESTE + marca + "test_marcado(self):\n        self.assertEqual(lib.limite(11), 0)\n"
                    + marca + "test_passa(self):\n        self.assertEqual(lib.limite(11), 2)\n")
        self.salvar()
        nome = "tests.test_lib.T.test_marcado"
        aviso = f"M1 · sem veredito · lib.py · teste declarado marcado expectedFailure: {nome} (a falha é esperada"
        equivalente = {**mutante(testes=[nome]), "equivalente": "o teste marcado não confirma isto"}
        # com x >= 100, o marcado passaria (sucesso inesperado): nem assim conta como morte
        for m in (mutante(testes=[nome]), mutante(testes=["tests.test_lib.T.test_borda", nome]), equivalente):
            with self.subTest(m=m):
                r = self.rodar(self.spec(m))
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn(aviso, r.stdout)
                self.assertNotIn("controle vermelho", r.stdout)
        r = self.rodar(self.spec(mutante(testes=[nome]), mutante("M2")))  # a morte do outro não vira saída 0
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn(aviso, r.stdout)
        self.assertIn("M2 · morreu · lib.py:2", r.stdout)
        r = self.rodar(self.spec(mutante(testes=["tests.test_lib.T.test_passa"])))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("M1 · controle vermelho · lib.py", r.stdout)
        self.assertNotIn("expectedFailure", r.stdout)

    def test_teste_pulado_sai_2_sem_veredito_e_o_sobrevivente_segue_1(self):  # DEFEITO-MUTANTE-PULADO-SOBREVIVE
        self.gravar("tests/test_lib.py", TESTE + "\n    def test_pula(self):\n        self.skipTest('sandbox')\n")
        self.salvar()
        fraco = {"de": "return 0", "para": "return 0 if x < 99 else 1"}  # nenhum teste o mata
        for testes in (["tests.test_lib.T"], ["tests.test_lib.T.test_pula"]):
            with self.subTest(testes=testes):
                r = self.rodar(self.spec(mutante(testes=testes, **fraco)))
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("M1 · sem veredito · lib.py:4 · teste declarado pulado: tests.test_lib.T.test_pula", r.stdout)
        equivalente = {**mutante(testes=["tests.test_lib.T"], **fraco), "equivalente": "o teste pulado não confirma isto"}
        r = self.rodar(self.spec(equivalente))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("M1 · sem veredito · lib.py:4", r.stdout)
        r = self.rodar(self.spec(mutante(testes=["tests.test_lib.T.test_baixo"], **fraco)))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("M1 · sobreviveu · lib.py:4", r.stdout)
        r = self.rodar(self.spec(mutante(testes=["tests.test_lib.T"])))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("M1 · morreu · lib.py:2", r.stdout)

    def test_teste_que_estoura_o_prazo_sai_2_sem_veredito(self):  # CA-9
        self.gravar("tests/test_lib.py", TESTE + "\n    def test_lento(self):\n        __import__('time').sleep(60)\n")
        self.salvar()
        r = self.rodar(self.spec(mutante(testes=["tests.test_lib.T.test_lento"])), "--prazo", "2")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("M1 · sem veredito · lib.py · prazo de 2 s estourado", r.stdout)  # no controle
        lento = mutante(de="return 2", para="return __import__('time').sleep(60)")  # controle verde, mutante lento
        r = self.rodar(self.spec(lento), "--prazo", "2")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("M1 · sem veredito · lib.py:3 · prazo de 2 s estourado", r.stdout)  # MUTANTE-PRAZO-SEM-MOTIVO
        self.assertEqual(list(self.tmp.iterdir()), [])

    def test_ambiente_da_copia_nao_herda_git_nem_forge(self):
        corpo = "self.assertEqual([k for k in os.environ if k.startswith(('GIT_DIR', 'GIT_WORK_TREE', 'FORGE_'))], [])"
        self.gravar("tests/test_lib.py", "import os\n" + TESTE + f"\n    def test_ambiente(self):\n        {corpo}\n")
        self.salvar()
        r = self.rodar(self.spec(mutante(testes=["tests.test_lib.T.test_borda", "tests.test_lib.T.test_ambiente"])),
                       GIT_DIR=str(self.dir / ".git"), GIT_WORK_TREE=str(self.dir), FORGE_X="1")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_bytecode_fora_da_copia_e_o_mutante_nao_le_o_do_controle(self):
        """O teste que mede CPU de um script grande não paga a compilação a cada subprocesso (controle vermelho do
        `test_doutor`): o bytecode vai para uma pasta fora da cópia, e a do mutante não é a do controle (a troca do
        mesmo tamanho no mesmo segundo leria o `.pyc` velho e o mutante sobreviveria)."""
        corpo = ("assert 'PYTHONDONTWRITEBYTECODE' not in os.environ\n"
                 "        prefixo = os.environ.get('PYTHONPYCACHEPREFIX', os.getcwd())\n"
                 "        self.assertFalse(os.path.realpath(prefixo).startswith(os.path.realpath(os.getcwd())))\n"
                 "        r = subprocess.run([sys.executable, '-c', 'import lib; assert lib.limite(11) == 2'])\n"
                 "        self.assertEqual(r.returncode, 0)")
        self.gravar("tests/test_lib.py", "import os, subprocess, sys\n" + TESTE
                    + f"\n    def test_filho(self):\n        {corpo}\n")
        self.salvar()
        r = self.rodar(self.spec(mutante(de="x > 10", para="x > 99", testes=["tests.test_lib.T.test_filho"])),
                       PYTHONDONTWRITEBYTECODE="1")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("M1 · morreu", r.stdout)

    def test_spec_ilegivel_ou_grande_demais_sai_2(self):
        caminho = Path(self._t.name) / "ruim.json"
        for conteudo in ("{", "[]", "x" * 70000):
            with self.subTest(len(conteudo)):
                caminho.write_text(conteudo, encoding="utf-8")
                self.assertEqual(self.rodar(str(caminho)).returncode, 2)
        self.assertEqual(self.rodar(str(self.fora / "nao-existe.json")).returncode, 2)

    def test_sem_leitor_de_veredito_sai_2(self):  # CA-22
        r = self.rodar(self.spec(mutante(), executor="outro"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("sem leitor de veredito", r.stderr)

    def test_sem_executor_e_sem_testes_unittest_sai_2_em_qualquer_spec_do_conjunto(self):  # QA A1 do lote
        git(self.dir, "rm", "-q", "tests/test_lib.py")
        self.salvar()
        sem = self.spec(mutante("M1"), nome="x-1.json")
        com = self.spec(mutante("M2"), nome="x-2.json", executor="unittest")
        for specs in ((sem,), (com, sem), (sem, com)):
            with self.subTest(len(specs)):
                r = self.rodar(*specs)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("sem leitor de veredito", r.stderr)

    def test_spec_com_testes_que_nao_sao_texto_sai_2_como_spec_invalida(self):  # QA A2 do lote
        r = self.rodar(self.spec(mutante(testes=[1])))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("nada foi executado", r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    def test_rev_invalido_sai_2_sem_criar_arquivo(self):
        r = self.rodar(self.spec(mutante()), "--rev=--output=gravado.txt")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertFalse((self.dir / "gravado.txt").exists())


class TextoQueMandaUsarAFerramenta(unittest.TestCase):
    """O que a skill e o agente mandam rodar é o contrato da ferramenta (SPEC, não o nome do pedido) e a conferência da V14 (a)."""

    @classmethod
    def setUpClass(cls):
        cls.textos = {c: (RAIZ / c).read_text(encoding="utf-8") for c in ("skills/qa-testing/SKILL.md", "agents/qa-engineer.md")}

    def test_manda_passar_o_caminho_da_spec_e_nunca_o_nome_do_pedido(self):  # A2 do review
        for caminho, texto in self.textos.items():
            with self.subTest(caminho):
                self.assertIn("bin/forge-mutante tests/mutantes/<pedido>.json", texto)
                self.assertNotIn("forge-mutante <pedido>", texto)

    def test_exige_um_mutante_por_linha_de_guarda_mudada_e_manda_conferir(self):  # A1 da segurança, V14 (a)
        for caminho, texto in self.textos.items():
            with self.subTest(caminho):
                self.assertRegex(texto, r"(um mutante|\*\*um) por linha de guarda mudada")
                self.assertIn("linha de guarda", texto)
                self.assertRegex(texto, r"sem mutante é achado")

    def test_a_linha_do_item_65_nao_cola_na_do_item_34_no_agente(self):  # A1 do review
        linhas = self.textos["agents/qa-engineer.md"].splitlines()
        vermelho = [i for i, l in enumerate(linhas) if "forge-testes --vermelho" in l]
        mutante_ = [i for i, l in enumerate(linhas) if "bin/forge-mutante" in l]
        passo5 = next(i for i, l in enumerate(linhas) if l.startswith("5. "))  # o passo 5, pelo número: a redação dele muda
        self.assertEqual(len(mutante_), 1, "a linha do forge-mutante falta ou se repete")
        mutante_ = mutante_[0]
        if vermelho:  # sem a linha do `--vermelho` (item 34 revertido), não há com o que colar
            self.assertGreater(mutante_ - vermelho[0], 1)
        self.assertEqual(mutante_, passo5 - 1, "a linha do forge-mutante vem depois do fim do passo 4")


class Cobertura(unittest.TestCase):
    """`--cobertura --base`: a condição Python mudada no diff sem mutante declarado (GUARDA-SEM-MUTANTE)."""
    COND = "x = 1\nif x > 100:\n    x = 2\n"

    @classmethod
    def setUpClass(cls):
        cls.f = carregar()

    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.dir = Path(self._t.name)
        git(self.dir, "init", "-q", "-b", "develop")
        self.salvar({"lib.py": "x = 1\n"}, base=True)

    def cabeca(self):
        return git(self.dir, "rev-parse", "HEAD").strip()

    def salvar(self, arquivos, base=False):
        for nome, texto in arquivos.items():
            alvo = self.dir / nome
            alvo.parent.mkdir(parents=True, exist_ok=True)
            if texto is None:
                alvo.unlink()
            else:
                alvo.write_bytes(texto if isinstance(texto, bytes) else texto.encode("utf-8"))
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-qm", "c")
        if base:
            self.base = self.cabeca()

    def rodar(self, *args):
        fora = tempfile.TemporaryDirectory()  # a máquina privada e o HOME fora do repositório (git status limpo)
        self.addCleanup(fora.cleanup)
        return subprocess.run([sys.executable, str(FERRAMENTA), *args], cwd=self.dir, env=ambiente_isolado(fora.name),
                              capture_output=True, text=True)

    def cobertura(self, *args):
        return self.rodar("--cobertura", "--base", self.base, *args)

    def spec(self, de, para, nome="x", arquivo="lib.py"):
        mutantes = [mutante(de=de, para=para, arquivo=arquivo)]
        return {f"tests/mutantes/{nome}.json": json.dumps({"pedido": "x", "mutantes": mutantes})}

    def test_condicao_nova_sem_mutante_sai_1_e_com_mutante_declarado_sai_0(self):
        self.salvar({"lib.py": self.COND, **self.spec("if x > 100:", "if x > 1000:", arquivo="outro.py")})
        r = self.cobertura()
        self.assertEqual((r.returncode, r.stdout.splitlines()[0]), (1, f"base={self.base} mb={self.base} rev={self.cabeca()}"))
        self.assertIn("sem mutante · lib.py:2 · x > 100", r.stdout)
        self.salvar(self.spec("if x > 100:", "if x > 1000:"))
        r = self.cobertura()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("coberta · lib.py:2 · tests/mutantes/x.json:M1 · declarado, não provado", r.stdout)

    def test_cada_troca_do_mutante_de_varias_cobre_a_sua_condicao(self):  # MUTANTE-VARIAS-TROCAS
        duas = "x = 1\nif x > 100:\n    x = 2\nif x >= 101:\n    x = 2\n"
        varias = mutante(de=["if x > 100:", "if x >= 101:"], para=["if x > 1000:", "if x >= 1000:"])
        self.salvar({"lib.py": duas, "tests/mutantes/x.json": json.dumps({"pedido": "x", "mutantes": [varias]})})
        r = self.cobertura()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for linha in ("coberta · lib.py:2 · tests/mutantes/x.json:M1 (par com lib.py:4) · ",
                      "coberta · lib.py:4 · tests/mutantes/x.json:M1 (par com lib.py:2) · "):
            self.assertIn(linha, r.stdout)

    def test_par_com_nomeia_so_o_trecho_presente_e_some_sem_nenhum(self):  # MUTANTE-VARIAS-TROCAS, A3 da segurança (#846)
        self.assertEqual(self.f.par_com("a\nb\nc\n", "lib.py", ["c", "zz"]), " (par com lib.py:3)")
        self.assertEqual(self.f.par_com("a\nb\n", "lib.py", ["zz"]), "")
        self.assertEqual(self.f.par_com("a\nb\n", "lib.py", []), "")

    def test_sem_mutante_diz_por_que_o_mutante_que_toca_o_no_nao_cobre(self):  # v047 E1.283
        repetido = "y = 'x > 100'\nif x > 100:\n    x = 2\n"  # a 1.ª ocorrência do `de` fica fora do nó
        casos = {"troca fora do nó": (self.COND, "if x > 100:", "while x > 100:", "a troca sai do nó da condição"),
                 "de repetido": (repetido, "x > 100", "x > 1000", "o `de` aparece 2 vezes no arquivo (precisa de uma)"),
                 "de curto": (self.COND, "x > 1", "x > 2", "o `de` tem menos de 8 caracteres não brancos")}
        for nome, (texto, de, para, motivo) in casos.items():
            with self.subTest(nome):
                git(self.dir, "reset", "-q", "--hard", self.base)
                self.salvar({"lib.py": texto, **self.spec(de, para)})
                r = self.cobertura()
                self.assertEqual((r.returncode, r.stdout.splitlines()[1:3]), (1, [
                    "sem mutante · lib.py:2 · x > 100", f"por quê · lib.py:2 · tests/mutantes/x.json:M1 · {motivo}"]))
        for nome, (de, arquivo) in {"fora do nó": ("x = 1\nif", "lib.py"), "outro arquivo": ("if x > 100:", "o.py")}.items():
            with self.subTest(nome):
                git(self.dir, "reset", "-q", "--hard", self.base)
                self.salvar({"lib.py": self.COND, **self.spec(de, "x = 2\nif", arquivo=arquivo)})
                r = self.cobertura()
                self.assertEqual((r.returncode, r.stdout.splitlines()[1:]), (1, ["sem mutante · lib.py:2 · x > 100"]))

    def test_condicao_coberta_so_por_equivalente_sai_em_linha_propria_e_1(self):  # COBERTURA-EQUIVALENTE (a)
        equivalente = {k: v for k, v in mutante("E1", de="if x > 100:", para="if x > 1000:").items() if k != "testes"}
        equivalente["equivalente"] = "o limite maior não muda nada observável aqui"
        spec = {"tests/mutantes/x.json": json.dumps({"pedido": "x", "mutantes": [equivalente]})}
        self.salvar({"lib.py": self.COND, **spec})
        r = self.cobertura()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("só equivalente · lib.py:2 · tests/mutantes/x.json:E1 · não provado", r.stdout)
        self.assertNotIn("coberta", r.stdout)
        comum = mutante(de="if x > 100:", para="if x > 1000:")
        self.salvar({"tests/mutantes/x.json": json.dumps({"pedido": "x", "mutantes": [equivalente, comum]})})
        r = self.cobertura()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("coberta · lib.py:2 · tests/mutantes/x.json:M1 · declarado, não provado", r.stdout)

    def test_linha_mudada_sozinha_conta(self):  # o hunk `@@ -1,0 +2 @@` não traz a contagem
        self.salvar({"lib.py": "x = 1\nif x > 100: x = 2\n"})
        self.assertEqual(self.cobertura().returncode, 1)

    def test_reformatar_nao_conta_e_copiar_ou_apagar_conta(self):  # multiconjunto
        self.salvar({"lib.py": self.COND}, base=True)
        self.salvar({"lib.py": "x = 1\nif (x  >  100):\n    x = 2\n"})
        r = self.cobertura()
        self.assertEqual((r.returncode, len(r.stdout.splitlines())), (0, 1), r.stdout)
        self.salvar({"lib.py": self.COND + "if x > 100:\n    x = 3\n"})
        r = self.cobertura()
        self.assertEqual(r.returncode, 1)
        self.assertIn("sem mutante · lib.py:4", r.stdout)
        self.assertNotIn("lib.py:2", r.stdout)
        self.salvar({"lib.py": "x = 1\n"})
        r = self.cobertura()
        self.assertEqual(r.returncode, 1)
        self.assertIn("apagada · lib.py:2(base) · x > 100", r.stdout)

    def test_arquivo_python_removido_sai_como_apagada_e_o_que_nao_e_python_nao_coberto(self):  # A2 do review
        self.salvar({"lib.py": self.COND, "Makefile": "all:\n\ttrue\n",
                     "bin/run": "#!/bin/sh\nif [ -f x ]; then :; fi\n",
                     "bin/py": "#!/usr/bin/env python3\nif y:\n    pass\n"}, base=True)
        self.salvar({"lib.py": None, "Makefile": None, "bin/run": None, "bin/py": None})
        r = self.cobertura()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("apagada · lib.py:2(base) · x > 100", r.stdout)
        self.assertIn("não coberto: Makefile", r.stdout)
        self.assertIn("não coberto: bin/run", r.stdout)
        self.assertIn("apagada · bin/py:2(base) · y", r.stdout)  # removido sem extensão: o tipo vem da base
        self.salvar({"tests/test_a.py": "if 1 > 0:\n    pass\n"}, base=True)
        self.salvar({"tests/test_a.py": None})
        self.assertEqual(self.cobertura().returncode, 0)

    def test_condicao_editada_e_coberta_pela_nova_e_so_a_tirada_sem_troca_e_apagada(self):  # A2 do QA
        self.salvar({"lib.py": "if y:\n    pass\n" + self.COND}, base=True)
        self.salvar({"lib.py": "if y:\n    pass\nx = 1\nif x >= 100:\n    x = 2\n", **self.spec("if x >= 100:", "if x > 9:")})
        r = self.cobertura()
        self.assertEqual((r.returncode, r.stdout.splitlines()[1:]), (0, ["coberta · lib.py:4 · tests/mutantes/x.json:M1 · "
                         "declarado, não provado"]))
        self.salvar({"lib.py": "x = 1\nif x >= 100:\n    x = 2\n"})
        self.assertEqual(self.cobertura().stdout.splitlines()[2:], ["apagada · lib.py:1(base) · y"])

    # MUTANTE-CONDICAO-MOVIDA (v0457 E13.1): a condição que sai de um arquivo e entra coberta noutro é movida.
    MOVIDA = "def f(x, y):\n    if x > 100 and y:\n        return 1\n    return 0\n"

    def test_condicao_movida_coberta_noutro_arquivo_sai_movida_e_0_e_a_so_apagada_sai_1(self):
        self.salvar({"lib.py": "x = 1\n" + self.MOVIDA + "if z < 3:\n    pass\n"}, base=True)
        novo = trocar(self.MOVIDA, "x > 100 and y", "(x  >  100) and y")  # espaços e parênteses: o mesmo texto
        um_por_operando = [mutante("M1", "(x  >  100) and y", "(x  >  101) and y", arquivo="mod.py"),
                           mutante("M2", "100) and y:", "100) and not y:", arquivo="mod.py")]  # v049 E1.1418
        self.salvar({"lib.py": "x = 1\n", "mod.py": novo,
                     "tests/mutantes/x.json": json.dumps({"pedido": "x", "mutantes": um_por_operando})})
        coberta = "coberta · mod.py:2 · tests/mutantes/x.json:M1, tests/mutantes/x.json:M2 · declarado, não provado"
        r = self.cobertura()
        self.assertEqual((r.returncode, r.stdout.splitlines()[1:]), (1, [
            "apagada · lib.py:6(base) · z < 3", "movida · lib.py:3(base) · mod.py:2", coberta]), r.stderr)
        self.salvar({"lib.py": "x = 1\nif z < 3:\n    pass\n"})
        r = self.cobertura()
        self.assertEqual((r.returncode, r.stdout.splitlines()[1:3]), (0, ["movida · lib.py:3(base) · mod.py:2", coberta]))

    def test_movida_exige_coberta_e_uma_coberta_por_apagada(self):
        dupla = self.MOVIDA + trocar(self.MOVIDA, "def f", "def g")
        self.salvar({"lib.py": "x = 1\n" + dupla}, base=True)
        self.salvar({"lib.py": "x = 1\n", "mod.py": self.MOVIDA})  # sem mutante: segue apagada
        r = self.cobertura()
        self.assertEqual((r.returncode, r.stdout.splitlines()[1:]), (1, [
            "apagada · lib.py:3(base) · x > 100 and y", "sem mutante · mod.py:2 · x > 100 and y"]))
        self.salvar(self.spec("if x > 100 and y:", "if x > 101 and y:", arquivo="mod.py"))  # 1 coberta, 2 apagadas
        r = self.cobertura()
        self.assertEqual((r.returncode, r.stdout.splitlines()[1]), (1, "apagada · lib.py:3(base) · x > 100 and y"))

    def test_movidas_consome_o_destino_e_nao_casa_texto_diferente(self):
        cob = ["coberta · b.py:2 · s:M1 · declarado, não provado"]
        apag = ["apagada · a.py:1(base) · p", "apagada · c.py:1(base) · p", "apagada · d.py:1(base) · q"]
        saida = self.f.movidas([(apag, {0: ("p", 1), 1: ("p", 1), 2: ("q", 1)}), (cob, {0: ("p", 1)})])
        self.assertEqual(saida[:3], ["movida · a.py:1(base) · b.py:2", "apagada · c.py:1(base) · p",
                                     "apagada · d.py:1(base) · q"])

    def test_binario_e_fora_do_utf8_so_param_no_python_e_o_cr_solto_e_2(self):  # A1 do review, A2 da segurança
        for nome, dados, rc in (("tests/fixtures/a.txt", b"caf\xe9", 0), ("logo.png", b"\x89PNG\0\xff", 0),
                                ("c.py", b"x = '\xe9'\n", 2), ("d.py", b"x = 1\rif y:\n    pass\n", 2),
                                ("e.py", b"x = 1\r\nif y:\r\n    pass\r\n", 1)):
            with self.subTest(nome):
                self.salvar({nome: dados})
                r = self.cobertura()
                git(self.dir, "reset", "-q", "--hard", self.base)
                self.assertEqual(r.returncode, rc, r.stdout + r.stderr)
                self.assertIn(f"{nome}: " if rc == 2 else "e.py:2" if rc else "", r.stderr + r.stdout)

    def test_atributo_do_git_nao_esconde_o_hunk(self):  # A1 da segurança
        git(self.dir, "config", "diff.t.textconv", "true")
        git(self.dir, "config", "diff.b.binary", "true")
        for atributo in ("-diff", "binary", "diff=t", "diff=b"):
            with self.subTest(atributo):
                self.salvar({".gitattributes": f"lib.py {atributo}\n", "lib.py": "x = 1\n"}, base=True)
                self.salvar({"lib.py": self.COND})
                self.assertIn("sem mutante · lib.py:2", self.cobertura().stdout)

    def test_condicao_apagada_e_outra_nova_sem_relacao_no_mesmo_hunk_sai_apagada_e_a_editada_nao(self):  # A5 da segurança
        self.salvar({"lib.py": "x = 1\nif aaa > 100:\n    x = 2\nif b > 1:\n    x = 3\n"}, base=True)
        self.salvar({"lib.py": "x = 1\nif bbb == 777:\n    x = 2\nif b > 2:\n    x = 3\n",
                     **self.spec("if bbb == 777:", "if bbb == 778:")})
        r = self.cobertura()
        self.assertEqual((r.returncode, r.stdout.splitlines()[1:]), (1, [
            "coberta · lib.py:2 · tests/mutantes/x.json:M1 · declarado, não provado", "sem mutante · lib.py:4 · b > 2",
            "apagada · lib.py:2(base) · aaa > 100"]))

    def test_condicao_so_reformatada_no_hunk_nao_toma_o_lugar_da_editada(self):
        self.salvar({"lib.py": "a = 1\nif (p): a = 2\nif aaa > 1: a = 3\n"}, base=True)
        self.salvar({"lib.py": "a = 1\nif p: a = 2\nif aaa > 2: a = 3\n", **self.spec("if aaa > 2:", "if aaa > 3:")})
        r = self.cobertura()
        self.assertEqual((r.returncode, len(r.stdout.splitlines())), (0, 2), r.stdout)

    # MUTANTE-PAREIA-CONDICOES-POR-ORDEM (v049 E1.839): a velha do hunk pareia com a nova que a substitui, não por ordem.
    def pares(self, base, head, trocas):
        """Base `base`, head `head` com um mutante por troca (de, para); devolve (rc, linhas sem o cabeçalho)."""
        self.salvar({"lib.py": base}, base=True)
        mutantes = [mutante(f"M{n}", de=de, para=para) for n, (de, para) in enumerate(trocas, 1)]
        self.salvar({"lib.py": head, "tests/mutantes/x.json": json.dumps({"pedido": "x", "mutantes": mutantes})})
        r = self.cobertura()
        return r.returncode, r.stdout.splitlines()[1:]

    def coberta(self, linha, ident):
        return f"coberta · lib.py:{linha} · tests/mutantes/x.json:{ident} · declarado, não provado"

    def test_nova_sem_relacao_antes_da_editada_no_mesmo_hunk_nao_deixa_a_velha_apagada(self):  # o caso do cartão
        self.assertEqual(self.pares("x = 1\nif x > 100:\n    x = 2\n",
                                    "x = 1\nif novo_flag:\n    x = 3\nif x >= 100:\n    x = 2\n",
                                    [("if novo_flag:", "if not novo_flag:"), ("if x >= 100:", "if x >= 101:")]),
                         (0, [self.coberta(2, "M1"), self.coberta(4, "M2")]))

    def test_a_velha_pareia_primeiro_com_a_nova_mais_parecida_em_ordem_trocada(self):
        self.assertEqual(self.pares("if aaa > lim: x = 1\nif bbb > 1: x = 2\n", "if bbb or lim: x = 3\nif aaa >= lim: x = 4\n",
                                    [("if bbb or lim:", "if bbb and lim:"), ("if aaa >= lim:", "if aaa <= lim:")]),
                         (0, [self.coberta(1, "M1"), self.coberta(2, "M2")]))

    def test_nova_sem_relacao_deixa_a_velha_apagada(self):
        self.assertEqual(self.pares("if aaa > 100:\n    pass\n", "if zzz == 7:\n    pass\n", [("if zzz == 7:", "if zzz == 8:")]),
                         (1, [self.coberta(1, "M1"), "apagada · lib.py:1(base) · aaa > 100"]))

    def test_velhas_identicas_repetidas_nao_descontam_a_falta_duas_vezes(self):
        self.assertEqual(self.pares("if a > 1: x = 1\nif a > 1: x = 2\n", "if a > 1: x = 9\nif a > 2: x = 8\nif a > 3: x = 7\n",
                                    [("if a > 2: x = 8", "if a > 9: x = 8"), ("if a > 3: x = 7", "if a > 9: x = 7")]),
                         (0, [self.coberta(2, "M1"), self.coberta(3, "M2")]))

    def test_cada_velha_pareia_com_uma_nova_so_e_a_outra_copia_apagada_segue_apagada(self):
        self.assertEqual(self.pares("if aaa > 1: x = 1\nx = 2\nx = 3\nx = 4\nif aaa > 1: x = 5\n",
                                    "if aaa > 2: x = 1\nif aaa > 3: x = 6\nx = 2\nx = 3\nx = 4\n",
                                    [("if aaa > 2: x = 1", "if aaa > 9: x = 1"), ("if aaa > 3: x = 6", "if aaa > 9: x = 6")]),
                         (1, [self.coberta(1, "M1"), self.coberta(2, "M2"), "apagada · lib.py:5(base) · aaa > 1"]))  # a 1 foi editada

    def test_a_nova_parecida_de_outro_hunk_nao_pareia_e_a_velha_segue_apagada(self):
        self.assertEqual(self.pares("if aaa > 1: x = 1\nx = 2\nx = 3\n", "x = 2\nx = 3\nif aaa > 2: x = 9\n",
                                    [("if aaa > 2: x = 9", "if aaa > 7: x = 9")]),
                         (1, [self.coberta(3, "M1"), "apagada · lib.py:1(base) · aaa > 1"]))

    def test_cada_nova_pareia_com_uma_velha_so(self):
        self.assertEqual(self.pares("if aaa > 1: x = 1\nif aaa < 9: x = 2\n", "if aaa > 2: x = 3\n",
                                    [("if aaa > 2: x = 3", "if aaa > 7: x = 3")]),
                         (1, [self.coberta(1, "M1"), "apagada · lib.py:2(base) · aaa < 9"]))

    def test_arquivo_de_shell_sai_nao_coberto_uma_vez_sem_olhar_a_linha(self):  # v049 E1.890: o nome é da base; sai por hunk, fora do rc
        casos = {"run.sh": ("#!/bin/sh\nif [ -f /etc/x ]; then exit 1; fi\n", "if [ -f /etc/x ]; then exit 1; fi"),
                 ".githooks/pre-x": ("#!/bin/sh\nif [ -f /etc/x ]; then exit 1; fi\nif [ -n a ]; then :; fi\n",
                                     "if [ -f /etc/x ]; then exit 1; fi"),
                 "bin/run": ("#!/usr/bin/env bash\ncat <<EOF\nit's\n  EOF\nit's\nEOF\nif [ -f /etc/x ]; then exit 1; fi\n",
                             "cat <<EOF"),
                 "sonda.sh": ("#!/bin/sh\nbash -c 'echo a\n'\nif [ -f /etc/x ]; then exit 1; fi\nx=$[1]; cat <<\"$f\"\n",
                              "bash -c 'echo a")}
        for nome, (texto, primeira) in casos.items():
            with self.subTest(nome):
                self.salvar({nome: texto})
                r = self.cobertura()
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertEqual(r.stdout.splitlines()[1:], [f"texto sem mutante · {nome}:2 · {primeira}"])
                self.salvar({nome: None})

    def test_isenta_para_arquivo_de_shell_e_velha_e_sai_1(self):  # v0478 E17.1: era rc 2 e escondia a cobertura
        self.salvar({"run.sh": "#!/bin/sh\nif [ -f /etc/x ]; then exit 1; fi\n",
                     **self.isentas([{"arquivo": "run.sh", "trecho": "[ -f /etc/x ]", "motivo": self.MOTIVO}])})
        r = self.cobertura()
        self.assertEqual((r.returncode, r.stdout.splitlines()[1:]), (1, ["texto sem mutante · run.sh:2 · if [ -f /etc/x ]; then exit 1; fi",
                         "isenta velha · tests/mutantes/i.json: run.sh · não cruza condição listada: '[ -f /etc/x ]'"]), r.stderr)

    SH = "#!/bin/sh\necho antigo; echo fim\n"
    SE = "if [ -f /etc/x ]; then exit 1; fi"

    def texto(self, novo, *specs, base=None, arquivo="bin/x.sh"):
        """O rc e as linhas de `--cobertura` com o `arquivo` de `base` (SH) para `novo` (None apaga), mais as specs."""
        velhas = {f"tests/mutantes/{p.name}": None for p in (self.dir / "tests" / "mutantes").glob("*.json")}
        self.salvar({arquivo: base or self.SH, **velhas}, base=True)  # a spec da rodada anterior sai do diff
        self.salvar({arquivo: novo, **{k: v for s in specs for k, v in s.items()}})
        r = self.cobertura()
        return r.returncode, r.stdout.splitlines()[1:]

    def test_texto_com_mutante_na_linha_nova_sai_coberta_por_hunk(self):  # v049 E1.890, ataque 1
        spec = self.spec("[ -f /etc/x ]", "[ ! -f /etc/x ]", arquivo="bin/x.sh")
        self.assertEqual(self.texto(self.SH + self.SE + "\n", spec), (0, ["coberta · bin/x.sh:3 · tests/mutantes/x.json:M1"]))
        dois = self.spec("echo a; echo b", "echo a", nome="y", arquivo="bin/x.sh")  # um hunk, dois mutantes
        self.assertEqual(self.texto(self.SH + self.SE + "\necho a; echo b\n", spec, dois),
                         (0, ["coberta · bin/x.sh:3 · tests/mutantes/x.json:M1", "coberta · bin/x.sh:4 · tests/mutantes/y.json:M1"]))

    def test_texto_sem_mutante_lista_a_linha_de_cada_hunk_e_o_rc_nao_muda(self):  # ataque 2 (o rc é o A3)
        novo = "#!/bin/sh\n" + self.SE + "\necho antigo; echo fim\n\n# nota\nset -e\n"
        self.assertEqual(self.texto(novo), (0, [f"texto sem mutante · bin/x.sh:2 · {self.SE}", "texto sem mutante · bin/x.sh:6 · set -e"]))
        outro = self.spec("[ -f /etc/x ]", "[ ! -f /etc/x ]", arquivo="bin/y.sh")  # mutante de outro arquivo não cobre
        self.assertEqual(self.texto(self.SH + "  " + "x" * 70 + "\n" + self.SE + "\n", outro),
                         (0, [f"texto sem mutante · bin/x.sh:3 · {'x' * 60}"]))

    def test_texto_com_de_fora_das_linhas_novas_nao_cobre(self):  # ataque 3
        spec = self.spec("echo antigo; echo fim", "echo antigo", arquivo="bin/x.sh")
        self.assertEqual(self.texto(self.SH + self.SE + "\n", spec), (0, [f"texto sem mutante · bin/x.sh:3 · {self.SE}"]))
        em_comentario = self.spec("# [ -f /etc/x ]", "# [ ! -f /etc/x ]", arquivo="bin/x.sh")
        self.assertEqual(self.texto(self.SH + "# [ -f /etc/x ]\n" + self.SE + "\n", em_comentario),
                         (0, [f"texto sem mutante · bin/x.sh:4 · {self.SE}"]))

    def test_texto_hunk_so_de_comentario_ou_branco_nao_lista_nada(self):  # ataque 4
        self.assertEqual(self.texto(self.SH + "\n  # nota\n\t\n"), (0, []))
        self.assertEqual(self.texto("#!/bin/sh\n", base=self.SH), (0, []))  # hunk que só apaga

    def test_python_e_md_saem_como_antes_ao_lado_do_texto(self):  # ataque 5
        self.salvar({"lib.py": self.COND, "doc.md": self.SE + "\n", "bin/x.sh": self.SE + "\n"})
        r = self.cobertura()
        self.assertEqual((r.returncode, r.stdout.splitlines()[1:]),
                         (1, [f"texto sem mutante · bin/x.sh:1 · {self.SE}", "sem mutante · lib.py:2 · x > 100"]))

    def test_binario_fora_do_utf8_e_removido_seguem_nao_coberto(self):  # ataque 6
        self.salvar({"bin/b.dat": b"#!/bin/sh\n\x00if x\n", "bin/c.sh": b"\xff\xfeif x\n", "bin/d.sh": "if a\r b\n"})
        r = self.cobertura()
        self.assertEqual((r.returncode, r.stdout.splitlines()[1:]),
                         (0, ["não coberto: bin/b.dat", "não coberto: bin/c.sh", "não coberto: bin/d.sh"]), r.stderr)
        self.assertEqual(self.texto(None), (0, ["não coberto: bin/x.sh"]))

    def test_caminho_e_linha_com_controle_saem_sem_controle(self):  # ataque 7
        self.salvar({"bin/a\nb.sh": "if [ -f x ]; then echo \x1b[31m; fi\n", "bin/\x1b]8;;c.sh": b"\x00"})
        r = self.cobertura()
        self.assertEqual((r.returncode, r.stdout.splitlines()[1:]),
                         (0, ["não coberto: bin/?]8;;c.sh", "texto sem mutante · bin/a?b.sh:1 · if [ -f x ]; then echo ?[31m; fi"]),
                         r.stdout + r.stderr)

    def test_texto_com_muitos_hunks_e_mutantes_sai_em_tempo(self):  # v049 E1.890, A1 da segurança: a faixa sai uma vez por arquivo
        texto = "".join(f"echo {i}\n" for i in range(20000)) + "fim de tudo; exit 0\n"
        hunks = [([], [n]) for n in range(1, 20001, 2)]  # 10 mil hunks: antes, uns 20 s
        mutantes = [("tests/mutantes/x.json", mutante(f"M{i}", de="fim de tudo", arquivo="bin/x.sh")) for i in range(16)]
        inicio = time.monotonic()
        saida = self.f.analisar_texto("bin/x.sh", hunks, texto.encode(), mutantes)
        self.assertLess(time.monotonic() - inicio, 3)
        self.assertEqual((len(saida), saida[0]), (10000, "texto sem mutante · bin/x.sh:1 · echo 0"))

    def test_texto_com_de_repetido_nao_cobre(self):  # A3 da segurança: cobrir pede `de` único, como no `mutar`
        spec = self.spec("[ -f /etc/x ]", "[ ! -f /etc/x ]", arquivo="bin/x.sh")
        self.assertEqual(self.texto(self.SH + self.SE + "\n" + self.SE + "\n", spec),
                         (0, [f"texto sem mutante · bin/x.sh:3 · {self.SE}"]))

    def test_separador_de_linha_e_de_paragrafo_saem_como_controle(self):  # A2 da segurança: o `splitlines` parte em U+2028/9
        self.salvar({"bin/a\u2028b\u2029c.sh": "echo a\u2029coberta · x\n"})  # na linha, o `split` já os troca por espaço
        r = self.cobertura()
        self.assertEqual((r.returncode, r.stdout.splitlines()[1:]), (0, ["texto sem mutante · bin/a?b?c.sh:1 · echo a coberta · x"]),
                         r.stdout + r.stderr)

    WF = ".github/workflows/x.yml"
    YML = "on: push\njobs:\n  t:\n    runs-on: ubuntu-latest\n    steps:\n      - name: a\n        run: echo a\n"
    IF = "        if: github.ref == 'refs/heads/main'\n"

    def yaml(self, novo, *specs, arquivo=WF, base=YML):
        return self.texto(novo, *specs, base=base, arquivo=arquivo)

    def test_yaml_if_novo_sem_mutante_sai_1_e_com_mutante_sai_coberta(self):  # v049 E1.955, ataques 1 e 2
        novo = self.YML.replace("        run:", self.IF + "        run:")
        self.assertEqual(self.yaml(novo), (1, [f"sem mutante · {self.WF}:7 · if: github.ref == 'refs/heads/main'"]))
        spec = self.spec("github.ref == 'refs/heads/main'", "github.ref != 'refs/heads/main'", arquivo=self.WF)
        self.assertEqual(self.yaml(novo, spec), (0, [f"coberta · {self.WF}:7 · tests/mutantes/x.json:M1"]))
        self.assertEqual(self.yaml(novo.replace("        if", "      - if"), arquivo="ci.yaml"),
                         (1, ["sem mutante · ci.yaml:7 · - if: github.ref == 'refs/heads/main'"]))

    def test_yaml_bloco_de_run_sai_uma_vez_pela_primeira_linha_nova(self):  # ataque 3
        tres = self.YML.replace("run: echo a", "run: |\n          echo a\n          echo b\n          echo c")
        self.assertEqual(self.yaml(tres), (1, [f"sem mutante · {self.WF}:7 · run: |"]))
        corpo = trocar(self.YML, "run: echo a", "run: |\n          echo a")
        self.assertEqual(self.yaml(tres, base=corpo), (1, [f"sem mutante · {self.WF}:9 · echo b"]))
        dois = self.YML.replace("        run:", self.IF + "\n        run: |\n          echo b\n        run:")
        self.assertEqual(self.yaml(dois), (1, [f"sem mutante · {self.WF}:7 · if: github.ref == 'refs/heads/main'",
                                               f"sem mutante · {self.WF}:9 · run: |"]))

    def test_yaml_outra_chave_e_comentario_saem_como_texto(self):  # ataques 4 e 5
        com = self.YML + "        with:\n          x: 1\n"
        self.assertEqual(self.yaml(com), (0, [f"texto sem mutante · {self.WF}:8 · with:"]))
        depois = trocar(self.YML, "run: echo a", "run: |\n          echo a") + "      - name: b\n"
        self.assertEqual(self.yaml(depois, base=trocar(self.YML, "run: echo a", "run: |\n          echo a")),
                         (0, [f"texto sem mutante · {self.WF}:9 · - name: b"]))
        self.assertEqual(self.yaml(self.YML + "        # if: x\n#run: y\n"), (0, []))
        self.assertEqual(self.yaml(self.YML + "        ifx: 1\n"), (0, [f"texto sem mutante · {self.WF}:8 · ifx: 1"]))

    def test_yaml_com_tabulacao_ou_invalido_nao_quebra(self):  # ataque 6
        self.assertEqual(self.yaml(self.YML + "\tif: x\n"), (0, [f"não coberto: {self.WF}"]))
        self.assertEqual(self.yaml(self.YML + "if: [\n: : :\n  - ]\n"),
                         (1, [f"sem mutante · {self.WF}:8 · if: [", f"texto sem mutante · {self.WF}:9 · : : :"]))
        self.assertEqual(self.texto(self.SH + "run: x\n"), (0, ["texto sem mutante · bin/x.sh:3 · run: x"]))  # shell segue A2

    def test_yaml_chave_entre_aspas_em_fluxo_com_tag_ou_complexa_e_guarda(self):  # volta 1: review A1/A3, segurança A1/A3, QA A1
        x = "github.ref == 'x'"
        for chave, linha in (('"if"', 7), ("'if'", 7), ("'run'", 7), ("!!str if", 7), ("&a if", 7), ("? if", 7)):
            with self.subTest(chave):
                novo = self.YML.replace("        run:", f"        {chave}: {x}\n        run:")
                self.assertEqual(self.yaml(novo), (1, [f"sem mutante · {self.WF}:{linha} · {chave}: {x}"]))
        rc, linhas = self.yaml(self.YML.replace("        run:", f"        ? if\n        : {x}\n        run:"))
        self.assertEqual((rc, linhas[0]), (1, f"sem mutante · {self.WF}:7 · ? if"))  # o `: x` abaixo segue texto (docstring)
        for passo in (f"- {{name: b, if: {x}, run: echo b}}", f"- &a {{if: {x}}}", f"- {{'run': echo b}}"):
            with self.subTest(passo):
                self.assertEqual(self.yaml(self.YML + f"      {passo}\n"), (1, [f"sem mutante · {self.WF}:8 · {passo}"]))
        self.assertEqual(self.yaml(self.YML + "      # {if: 'x'}\n        name: y\n"),
                         (0, [f"texto sem mutante · {self.WF}:9 · name: y"]))  # fluxo em comentário (com aspas) não abre bloco
        for passo in ("- {name: b, with: {x: 1}}", "- {name: b, ifx: 1}", "- name: \"{if}\""):
            with self.subTest(passo):
                self.assertEqual(self.yaml(self.YML + f"      {passo}\n"), (0, [f"texto sem mutante · {self.WF}:8 · {passo}"]))

    def test_yaml_posicao_da_chave_cruzada_com_decoracao_e_guarda(self):  # volta 2: segurança A4/A5 (S4 a S6), gerado
        decoracoes = ("{k}", "'{k}'", '"{k}"', "!!str {k}", "&a {k}", '!!str &a "{k}"')
        posicoes = {"bloco": (trocar(self.YML, "        run:", "        {d}: v\n        run:"), 7),
                    "mapa em fluxo": (self.YML + "      - {{name: b, {d}: v}}\n", 8),
                    "sequência em fluxo": (self.YML + "  u:\n    runs-on: x\n    steps: [{d}: v]\n", 10),
                    "sequência em fluxo, 2.º item": (self.YML + "      - [b, {d}: v]\n", 8),
                    "chave complexa": (trocar(self.YML, "        run:", "        ? {d}\n        : v\n        run:"), 7),
                    "chave complexa em fluxo": (self.YML + "      - {{? {d} : v}}\n", 8)}
        chaves = [(d.format(k=k), True) for d in decoracoes for k in ("if", "run")] + [('"\\x69f"', True), ('"\\x72un"', True)]
        chaves += [(d.format(k="ifx"), False) for d in decoracoes]  # a chave que não é guarda segue texto, em toda posição
        self.assertGreaterEqual(len(posicoes) * len(chaves), 6 * 20)
        for (posicao, (modelo, linha)), (chave, guarda) in itertools.product(posicoes.items(), chaves):
            with self.subTest(posicao=posicao, chave=chave):
                rc, linhas = self.yaml(modelo.format(d=chave))
                achou = [x for x in linhas if x.startswith(f"sem mutante · {self.WF}:{linha} · ")]
                self.assertEqual((rc, len(achou)), (1, 1) if guarda else (0, 0), linhas)

    def test_yaml_sondas_da_seguranca_d3db935_saem_sem_mutante(self):  # volta 2: S4 a S6, a entrada literal do parecer
        sondas = ((r"linhas novas `  u:` / `    runs-on: x` / `    steps: [run: echo evil]` no fim do workflow",
                   self.YML + "  u:\n    runs-on: x\n    steps: [run: echo evil]\n", 10),
                  (r"linha nova `      - {name: b, !!str if: github.ref == 'x'}`",
                   self.YML + "      - {name: b, !!str if: github.ref == 'x'}\n", 8),
                  (r"""linha nova `        "\x69f": github.ref == 'x'` antes de `run:`""",
                   self.YML.replace("        run:", "        \"\\x69f\": github.ref == 'x'\n        run:"), 7))
        for entrada, novo, linha in sondas:
            with self.subTest(entrada):
                rc, linhas = self.yaml(novo)
                self.assertEqual((rc, [x for x in linhas if x.startswith(f"sem mutante · {self.WF}:{linha} · ")] != []), (1, True), linhas)

    def test_yaml_chave_explicita_em_mais_de_uma_linha_e_guarda(self):  # volta 3: segurança A6 (S7 e S8)
        x = "github.ref == 'x'"
        for chave in ('? "i\\\n          f"', "? |-\n          if", "? >-\n          if", '? !!str "i\\\n          f"',
                      '? "\\x69\n          f"'):
            with self.subTest(chave):
                novo = trocar(self.YML, "        run:", f"        {chave}\n        : {x}\n        run:")
                rc, linhas = self.yaml(novo)
                self.assertEqual((rc, [y for y in linhas if y.startswith(f"sem mutante · {self.WF}:7 · ")] != []), (1, True), linhas)
        rc, linhas = self.yaml(self.YML + '      - {? "i\\\n          f" : v}\n')  # no fluxo, só as aspas duplas
        self.assertEqual((rc, linhas[0]), (1, f'sem mutante · {self.WF}:8 · - {{? "i\\'))
        for chave in ('? "nome"', "? 'i\n          f'", '? nome |'):  # fechada, aspas simples (a quebra vira espaço), `|` no meio
            with self.subTest(chave):
                novo = trocar(self.YML, "        run:", f"        {chave}\n        : {x}\n        run:")
                self.assertEqual(self.yaml(novo)[0], 0)

    def test_yaml_chave_explicita_na_linha_de_baixo_ou_com_comentario_e_guarda(self):  # volta 4: review A8 (S2), segurança A7
        x = "github.ref == 'x'"
        for topo in ("? # c", "?", "? ", "? !!str", "? &a", "? &a !!str # c"):  # S2, S9 a S11: o `if` abaixo
            for chave in ("if", "'run'", '"if"'):
                with self.subTest(topo=topo, chave=chave):
                    novo = trocar(self.YML, "        run:", f"        {topo}\n          {chave}\n        : {x}\n        run:")
                    rc, linhas = self.yaml(novo)
                    self.assertEqual((rc, [y for y in linhas if y.startswith(f"sem mutante · {self.WF}:7 · ")] != []), (1, True), linhas)
        rc, linhas = self.yaml(self.YML + "      - ? # c\n          if\n        : v\n")  # no item: abaixo do `?`, não do `-`
        self.assertEqual((rc, linhas[0]), (1, f"sem mutante · {self.WF}:8 · - ? # c"))  # o `: v` segue texto (docstring)
        so_a_chave = trocar(self.YML, "        run:", f"        ? # c\n          if\n        : {x}\n        run:")
        rc, linhas = self.yaml(so_a_chave, base=trocar(self.YML, "        run:", f"        ? # c\n          ifx\n        : {x}\n        run:"))
        self.assertEqual((rc, linhas), (1, [f"sem mutante · {self.WF}:8 · if"]))  # só a chave abaixo nova: o `?` abre o bloco
        for chave in ("? if # c", '? "if" #c', "? 'if'#c", "? run #: v"):  # S2: o comentário depois da chave
            with self.subTest(chave):
                novo = trocar(self.YML, "        run:", f"        {chave}\n        : {x}\n        run:")
                self.assertEqual(self.yaml(novo)[0], 1)
        for chave in ("? ifx # c", "? if#c", "? x: y"):  # outra chave, o `#` colado (é texto) e a chave mapa
            with self.subTest(chave):
                novo = trocar(self.YML, "        run:", f"        {chave}\n        : {x}\n        run:")
                self.assertEqual(self.yaml(novo)[0], 0)

    def test_yaml_tag_lida_pelas_duas_regras_do_fluxo_e_em_tempo_linear(self):  # volta 3: review A6 (S1)
        for passo in ("- {!a,b if: v}", "- [!a,!b,c run: v]", "- {!a,if: v}", "- {x!y,!a,b if: v}",  # a tag que passa
                      "- {k: &q, !a,b if: v}", "- {k: &q,!a,b if: v}",  # volta 4: review A7 (S1), a âncora para na `,`
                      "- {&a,b !a,&b !a,b run: v}"):  # volta 5: segurança A9 (S14), o `!` de escalar antes da `,&b`
            with self.subTest(passo):  # pela `,` (como o PyYAML lê) e a que acaba nela (YAML 1.2)
                self.assertEqual(self.yaml(self.YML + f"      {passo}\n"), (1, [f"sem mutante · {self.WF}:8 · {passo}"]))
        for linha in ("      - [" + ", !a" * 30000, "      - [" + ",!a" * 30000, "      - {" + ", &a !b,c" * 15000,
                      "      - [" + ", ? !a" * 20000, "?" + " " * 30000 + "x", "? &a" + " " * 30000 + "x",  # volta 5:
                      "- ? &a" + " " * 30000 + "x", "? !a" + " " * 30000 + "x",  # review A9 (S3), segurança A8 (S13)
                      "? &a" + " " * 30000 + "&b" + " " * 30000 + "y"):
            with self.subTest(linha[:16]):
                inicio = time.monotonic()
                self.assertEqual(self.f.guardas_do_yaml([linha], {1}), [])
                self.assertLess(time.monotonic() - inicio, 1)

    def test_yaml_fluxo_em_comentario_depois_do_conteudo_nao_abre_guarda(self):  # volta 2: review A5
        self.assertEqual(self.yaml(self.YML + "      - name: a # {if: x}\n"),
                         (0, [f"texto sem mutante · {self.WF}:8 · - name: a # {{if: x}}"]))
        self.assertEqual(self.yaml(self.YML + "      - name: a\t# [run: x]\n")[0], 0)
        for passo in ("- {n: a 'b, m: ' #', if: x}", '- {n: "a #", if: x}'):  # com aspas, o `#` não corta: segue guarda
            with self.subTest(passo):
                self.assertEqual(self.yaml(self.YML + f"      {passo}\n"), (1, [f"sem mutante · {self.WF}:8 · {passo}"]))

    def test_yaml_comentario_com_tabulacao_nao_esconde_a_guarda(self):  # volta 1: segurança A2
        novo = self.YML.replace("        run:", self.IF + "        run:") + "\t# nota\n\t\n"
        self.assertEqual(self.yaml(novo), (1, [f"sem mutante · {self.WF}:7 · if: github.ref == 'refs/heads/main'"]))

    def test_yaml_guarda_sem_mutante_aceita_isenta_como_a_condicao_python(self):  # volta 1: review A2 (S3)
        novo = self.YML.replace("        run:", self.IF + "        run:")
        isenta = {"arquivo": self.WF, "trecho": "github.ref == 'refs/heads/main'", "motivo": self.MOTIVO}
        self.assertEqual(self.yaml(novo, self.isentas([isenta])), (0, [f"isenta · {self.WF}:7 · {self.MOTIVO}"]))
        velha = "isenta velha · tests/mutantes/i.json: " + self.WF
        duas = novo + "      - name: github.ref == 'refs/heads/main'\n"  # o trecho fora da guarda: não cruza
        rc, linhas = self.yaml(duas, self.isentas([isenta]))
        self.assertEqual((rc, linhas[0], linhas[-1][:len(velha)]), (1, f"sem mutante · {self.WF}:7 · if: github.ref == 'refs/heads/main'", velha))
        rc, linhas = self.yaml(self.YML + "      - name: github.ref == 'refs/heads/main'\n", self.isentas([isenta]))
        self.assertEqual((rc, linhas[-1][:len(velha)]), (1, velha))  # isenta de linha que não é guarda segue velha

    MOTIVO = "mensagem de erro sem efeito"
    ISENTA = {"arquivo": "lib.py", "trecho": "x > 100 and y", "motivo": MOTIVO}
    COND2 = "x = 1\nif x > 100 and y:\n    x = 2\n"

    def isentas(self, lista, nome="i", mutantes=None):
        mutantes = mutantes or [mutante(de="if x > 100:", para="if x > 1000:", arquivo="outro.py")]
        return {f"tests/mutantes/{nome}.json": json.dumps({"pedido": "x", "mutantes": mutantes, "isentas": lista})}

    def test_isenta_libera_a_condicao_sem_mutante_e_a_apagada_e_impressa(self):
        self.salvar({"lib.py": self.COND2, **self.isentas([self.ISENTA])})
        r = self.cobertura()
        self.assertEqual((r.returncode, r.stdout.splitlines()[1:]), (0, [f"isenta · lib.py:2 · {self.MOTIVO}"]), r.stderr)
        git(self.dir, "reset", "-q", "--hard", self.base)
        self.salvar({"lib.py": self.COND2}, base=True)
        self.salvar({"lib.py": "x = 1\n", **self.isentas([self.ISENTA])})
        r = self.cobertura()
        self.assertEqual((r.returncode, r.stdout.splitlines()[1:]), (0, [f"isenta · lib.py:2(base) · {self.MOTIVO}"]), r.stderr)

    def test_na_volta_a_isenta_da_spec_da_base_fica_fora_do_rc_e_a_nova_velha_conta(self):  # v0478 E17.1
        self.salvar({"lib.py": self.COND2, **self.isentas([self.ISENTA])}, base=True)  # o head que o QA aprovou
        nova = mutante(de="if w > 500:", para="if w > 5000:")
        self.salvar({"lib.py": self.COND2 + "if w > 500:\n    x = 4\n", **self.isentas([self.ISENTA], mutantes=[nova])})
        r = self.cobertura()
        fora = "isenta fora do diff · tests/mutantes/i.json: lib.py · já estava na spec da base; ignorada"
        coberta = "coberta · lib.py:4 · tests/mutantes/i.json:M1 · declarado, não provado"
        self.assertEqual((r.returncode, r.stdout.splitlines()[1:]), (0, ["spec editada · tests/mutantes/i.json", coberta, fora]),
                         r.stderr)
        self.assertNotIn("velha", r.stderr)
        self.salvar(self.isentas([self.ISENTA, {**self.ISENTA, "trecho": "w > 500 and q"}], mutantes=[nova]))
        r = self.cobertura()  # a isenta que a volta acrescenta e não casa segue velha
        self.assertEqual((r.returncode, r.stdout.splitlines()[2:]),
                         (1, [coberta, fora, "isenta velha · tests/mutantes/i.json: lib.py · não cruza condição listada: 'w > 500 and q'"]))
        self.assertIn("1 isenta(s) velha(s)", r.stderr)

    def test_isenta_velha_sai_a_parte_depois_da_cobertura_inteira_e_1(self):  # v0478 E17.1: era rc 2 sem listar nada
        casos = {"coberta por mutante": ({"lib.py": self.COND2, "tests/mutantes/i.json": json.dumps({"pedido": "x", "mutantes": [
                     mutante(de="if x > 100 and", para="if x > 101 and"),  # v049 E1.1418: um mutante por operando
                     mutante("M2", "100 and y:", "100 and not y:")], "isentas": [self.ISENTA]})}),
                 "trecho fora do nó": {"lib.py": self.COND2, **self.isentas([{**self.ISENTA, "trecho": "x = 1\nif x > 100"}])},
                 "outro arquivo": {"lib.py": self.COND2, **self.isentas([{**self.ISENTA, "arquivo": "outro.py"}])},
                 "trecho além do nó": {"lib.py": self.COND2, **self.isentas([{**self.ISENTA, "trecho": "x > 100 and y:\n    x = 2"}])},
                 "trecho que não existe": {"lib.py": self.COND2, **self.isentas([{**self.ISENTA, "trecho": "x > 100 and z"}])}}
        for nome, arquivos in casos.items():
            with self.subTest(nome):
                self.salvar(arquivos)
                r = self.cobertura()
                git(self.dir, "reset", "-q", "--hard", self.base)
                linhas = r.stdout.splitlines()[1:]
                self.assertEqual((r.returncode, len(linhas)), (1, 2), r.stdout + r.stderr)
                self.assertRegex(linhas[0], r"^(coberta|sem mutante) · lib\.py:2 · ", "a cobertura sumiu")
                self.assertTrue(linhas[1].startswith("isenta velha · tests/mutantes/i.json: "), linhas)
                self.assertIn("1 isenta(s) velha(s) no fim da lista", r.stderr)

    def test_isenta_vale_para_cada_condicao_nova_com_o_mesmo_trecho(self):  # v0478 E17.1: era rc 2
        self.salvar({"lib.py": self.COND2 + self.COND2, **self.isentas([self.ISENTA])})
        r = self.cobertura()
        self.assertEqual((r.returncode, r.stdout.splitlines()[1:]), (0, [f"isenta · lib.py:2 · {self.MOTIVO}",
                         f"isenta · lib.py:5 · {self.MOTIVO}"]), r.stderr)
        git(self.dir, "reset", "-q", "--hard", self.base)
        self.salvar({"lib.py": self.COND2 + "if x > 100 and y:\n    x = 2\n    x = 3\n" + "if x > 100 and y: pass\n",
                     **self.isentas([{**self.ISENTA, "trecho": "x > 100 and y:\n    x = 2\n    x = 3"}])})
        r = self.cobertura()  # o trecho além do nó da 1.ª ocorrência não casa a 2.ª, que o contém por inteiro só fora do nó
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(sorted(x.split(" · ")[0] for x in r.stdout.splitlines()[1:]), ["isenta velha"] + ["sem mutante"] * 3)

    def test_isenta_de_trecho_comum_nao_libera_outra_condicao_copia_fora_do_hunk_nem_comentario(self):  # v0478 E17.5, S1
        duas = "def f(x, y):\n    if x.startswith('adm'):\n        return 1\n    if y.startswith('../') or y.startswith('/'):\n        return 2\n"
        casos = {"outra condição": ({}, duas, 2), "comentário": ({}, "# x > 100 and y\n" + self.COND2, 1),
                 "cópia fora do hunk": ({"lib.py": self.COND2}, self.COND2 + self.COND2, 1)}  # muda a base: por último
        trechos = {"outra condição": ".startswith(", "cópia fora do hunk": "x > 100 and y", "comentário": "x > 100 and y"}
        for nome, (base, texto, condicoes) in casos.items():
            with self.subTest(nome):
                if base:
                    self.salvar(base, base=True)
                self.salvar({"lib.py": texto, **self.isentas([{**self.ISENTA, "trecho": trechos[nome]}])})
                r = self.cobertura()
                git(self.dir, "reset", "-q", "--hard", self.base)
                tipos = [x.split(" · ")[0] for x in r.stdout.splitlines()[1:] if not x.startswith("por quê")]
                self.assertEqual((r.returncode, tipos), (1, ["sem mutante"] * condicoes + ["isenta velha"]), r.stdout + r.stderr)

    def test_isenta_invalida_e_mais_de_oito_somadas_sao_2(self):
        ruins = [{**self.ISENTA, "trecho": "x > 100"}, {**self.ISENTA, "motivo": "n/a"}, {**self.ISENTA, "arquivo": "tests/test_a.py"},
                 {**self.ISENTA, "extra": "x"}, {**self.ISENTA, "motivo": 20}, "x"]
        for ruim in ruins:
            with self.subTest(ruim):
                self.salvar({"lib.py": self.COND2, **self.isentas([ruim])})
                r = self.cobertura()
                git(self.dir, "reset", "-q", "--hard", self.base)
                self.assertEqual(r.returncode, 2, r.stdout)
                self.assertIn("isenta 1: arquivo, trecho", r.stderr)
        self.salvar({"lib.py": self.COND2, **self.isentas([self.ISENTA] * 5), **self.isentas([self.ISENTA] * 4, "j")})
        r = self.cobertura()
        self.assertEqual(r.returncode, 2)
        self.assertIn("mais de 8 isentas somadas", r.stderr)
        self.salvar(self.isentas([self.ISENTA] * 9))
        self.assertIn("isentas é uma lista de até 8", self.cobertura().stderr)

    def test_tetos_do_diff_e_das_condicoes_dizem_qual_e_sao_2(self):
        self.salvar({"lib.py": self.COND2})
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.dir)
        with mock.patch.object(self.f, "MAXIMO_DO_DIFF", 10), self.assertRaisesRegex(ValueError, "o diff passa de 10 bytes"):
            self.f.mudancas(self.base, self.cabeca())
        com_duas = "if a:\n    pass\nif b:\n    pass\n"
        with mock.patch.object(self.f, "MAXIMO_DE_CONDICOES", 1):
            with self.assertRaisesRegex(ValueError, "lib.py: mais de 1 condições"):
                self.f.analisar("lib.py", [], "", com_duas, [], [], set())
            self.assertEqual(len(self.f.analisar("lib.py", [], "", "if a:\n    pass\n", [], [], set())), 0)
        self.assertEqual(len(self.f.analisar("lib.py", [], "", com_duas, [], [], set())), 0)

    def test_spec_acima_do_teto_de_64_kib_e_entrada_invalida(self):
        spec = {"pedido": "x", "mutantes": [mutante(de="if x > 100:", para="if x > 1000:")], "pad": "a" * 70000}
        self.salvar({"lib.py": self.COND, "tests/mutantes/x.json": json.dumps(spec)})
        r = self.cobertura()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("com mais de 65536 bytes", r.stderr)

    def test_cada_tipo_de_condicao_conta_pelo_no_mais_externo(self):
        casos = {"if a > 1:\n    pass\nelif b:\n    pass\n": ["a > 1", "b"], "while x < 3:\n    pass\n": ["x < 3"],
                 "y = 1 if c else 2\n": ["c"], "z = [i for i in r if i % 2]\n": ["i % 2"], "assert a == b\n": ["a == b"],
                 "match x:\n    case 1 if x > 5:\n        pass\n": ["x > 5"], "def f():\n    return a > b\n": ["a > b"],
                 "k = not p\n": ["not p"], "if a and b > 1:\n    pass\n": ["a and b > 1"], "k = -p + 1\n": []}
        for texto, esperado in casos.items():
            with self.subTest(texto):
                self.assertEqual([c[0] for c in self.f.condicoes(texto)], esperado)

    def casa(self, de, para, texto, arquivo="lib.py"):
        ini, fim = self.f.condicoes(texto)[0][3:]
        return self.f.casa(mutante(de=de, para=para, arquivo=arquivo), "lib.py", texto, ini, fim)

    def test_casamento_pelo_intervalo_do_no_e_as_travas_do_de(self):
        texto = "k = 1\nif x > 1000:\n    pass\n"
        self.assertTrue(self.casa("\nif x > 1000:", "\nif x > 2000:", texto))
        self.assertFalse(self.casa("\nif x > 100", "\nif x > 200", texto), "o de tem 7 caracteres não brancos")
        self.assertFalse(self.casa("k = 1\nif x > 1000", "k = 2\nif x > 1000", texto), "a troca fica antes do nó")
        self.assertFalse(self.casa("if x > 1000:\n    pass", "if x > 1000:\n    fail", texto), "a troca fica depois do nó")
        self.assertFalse(self.casa("if x > 1000:", "if x > 2000:", texto, arquivo="outro.py"))
        repetido = "if x > 1000:\n    pass  # if x > 1000:\n"
        self.assertFalse(self.casa("if x > 1000:", "if x > 2000:", repetido), "o de aparece duas vezes")
        self.assertTrue(self.casa("t = x > 1000", "t = x > 2000", 's = "éé"; t = x > 1000\n'), "deslocamento em bytes")

    def test_de_e_para_que_dividem_o_espaco_junto_da_condicao_casam(self):
        """MUTANTE-CASA-ESPACO: o prefixo comum engole o espaço junto da condição e o sufixo comum começa nele."""
        self.assertTrue(self.casa("x if f() else y", "x if f() and False else y", "k = x if f() else y\n"), "ternário")
        texto = "k = any(p and q(l) for l in r)\n"
        self.assertTrue(self.casa("p and q(l) for l in", "p and q(l) and False for l in", texto), "fim do nó")
        self.assertFalse(self.casa("else yyyy", "else yyyyy", "k = 1 if a > b else yyyy\n"), "desliza fora do nó")
        try:
            removido = self.casa("k = q if aa e", "k = q if e", "k = q if aa else aa\n")
        except SyntaxError as erro:
            self.fail(f"remove mais que o nó: o casa aplicou a troca fora do nó ({erro})")
        self.assertFalse(removido, "remove mais que o nó")

    def test_troca_que_nao_muda_o_ast_e_mutante_de_fachada(self):
        with self.assertRaises(ValueError):
            self.casa("\nif x > 1000:", "\nif (x > 1000):", "k = 1\nif x > 1000:\n    pass\n")

    LISTA = "k = 1\nif x > 1000:\n    pass\ny = 2\n"

    def nao_cobre(self, de, para, texto=LISTA, arquivo="lib.py"):
        ini, fim = self.f.condicoes(texto)[0][3:]
        return self.f.por_que_nao_cobre(mutante(de=de, para=para, arquivo=arquivo), "lib.py", texto, ini, fim)

    def test_varias_trocas_em_lista_cobrem_quando_alguma_troca_cobre_o_no(self):  # E14.1506 (v048)
        """MUTANTE-VARIAS-TROCAS: `de` e `para` em lista (a spec que a catraca passa sem desdobrar) não quebram com
        AttributeError; cobre quando alguma troca cobre o nó, e cada troca é conferida como a de texto."""
        cobre, longe = ["\nif x > 1000:", "y = 2\n"], ["\nif x > 2000:", "y = 3\n"]
        self.assertIsNone(self.nao_cobre(cobre, longe))
        self.assertTrue(self.casa(cobre, longe, self.LISTA))
        self.assertIsNone(self.nao_cobre(["y = 2\n", "\nif x > 1000:"], ["y = 3\n", "\nif x > 2000:"]), "a ordem não conta")
        fora = (["k = 1\nif x > 1000", "y = 2\n"], ["k = 2\nif x > 1000", "y = 3\n"])
        self.assertEqual(self.nao_cobre(*fora), "a troca sai do nó da condição", "o motivo da troca que toca o nó")
        self.assertFalse(self.casa(*fora, self.LISTA))
        self.assertEqual(self.nao_cobre(["pass\ny = 2", "y = 2\n"], ["fail\ny = 2", "y = 3\n"]), "", "nenhuma toca")
        self.assertEqual(self.nao_cobre(cobre, longe, arquivo="outro.py"), "", "outro arquivo")
        self.assertFalse(self.casa(cobre, longe, self.LISTA, arquivo="outro.py"))
        with self.assertRaises(ValueError, msg="a troca que cobre e não muda o ast"):
            self.casa(["\nif x > 1000:", "y = 2\n"], ["\nif (x > 1000):", "y = 3\n"], self.LISTA)

    def test_forma_texto_segue_com_o_mesmo_motivo(self):  # E14.1506 (v048)
        self.assertIsNone(self.nao_cobre("\nif x > 1000:", "\nif x > 2000:"))
        self.assertEqual(self.nao_cobre("k = 1\nif x > 1000", "k = 2\nif x > 1000"), "a troca sai do nó da condição")
        self.assertEqual(self.nao_cobre("\nif x > 100", "\nif x > 200"), "o `de` tem menos de 8 caracteres não brancos")
        self.assertEqual(self.nao_cobre("y = 2\n", "y = 3\n"), "")
        self.assertEqual(self.nao_cobre("\nif x > 1000:", "\nif x > 2000:", arquivo="outro.py"), "")

    def test_analise_com_mutante_em_lista_sem_desdobrar_cobre_a_guarda(self):  # E14.1506 (v048): o caminho da catraca
        antes, depois = "k = 1\npass\ny = 2\n", self.LISTA
        hunks = [(range(2, 3), range(2, 4))]
        m = mutante(de=["\nif x > 1000:", "y = 2\n"], para=["\nif x > 2000:", "y = 3\n"])
        saida, _ = self.f.analisar_com_textos("lib.py", hunks, antes, depois, [("tests/mutantes/x.json", m)], [], set())
        self.assertEqual(saida, ["coberta · lib.py:2 · tests/mutantes/x.json:M1 · declarado, não provado"])
        m = mutante(de=["k = 1\nif x > 1000", "y = 2\n"], para=["k = 2\nif x > 1000", "y = 3\n"])
        saida, _ = self.f.analisar_com_textos("lib.py", hunks, antes, depois, [("tests/mutantes/x.json", m)], [], set())
        self.assertEqual(saida, ["sem mutante · lib.py:2 · x > 1000",
                                 "por quê · lib.py:2 · tests/mutantes/x.json:M1 · a troca sai do nó da condição"])

    def test_so_a_spec_que_o_diff_adiciona_ou_edita_cobre_e_a_removida_ou_editada_e_listada(self):
        self.salvar(self.spec("if x > 100:", "if x > 1000:"), base=True)
        self.salvar({"lib.py": self.COND})
        self.assertEqual(self.cobertura().returncode, 1, "a spec que já estava na base não cobre")
        self.salvar(self.spec("if x > 100:", "if x > 2000:"))
        r = self.cobertura()
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("spec editada · tests/mutantes/x.json", r.stdout)
        self.salvar({"tests/mutantes/x.json": None})
        r = self.cobertura()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("spec removida · tests/mutantes/x.json", r.stdout)
        self.salvar({"tests/mutantes/y.json": json.dumps({"pedido": "x", "mutantes": []})})
        r = self.cobertura()
        self.assertEqual(r.returncode, 2)
        self.assertIn("spec inválida", r.stderr)

    def test_base_que_nao_resolve_e_diff_vazio_sao_2_e_a_arvore_suja_so_avisa(self):
        self.salvar({"lib.py": self.COND})
        for args in (("--base", "nao-existe"), ("--base", self.base, "--rev=-x")):
            r = self.rodar("--cobertura", *args)
            self.assertEqual(r.returncode, 2)
            self.assertIn("precisam resolver", r.stderr)
        r = self.rodar("--cobertura", "--base", "HEAD")
        self.assertEqual(r.returncode, 2)
        self.assertIn("diff é vazio", r.stderr)
        (self.dir / "lib.py").write_text("x = 1\nwhile y:\n    pass\n", encoding="utf-8")
        r = self.cobertura()
        self.assertEqual(r.returncode, 1)
        self.assertIn("x > 100", r.stdout)
        self.assertNotIn("while", r.stdout)
        self.assertIn("árvore de trabalho suja", r.stderr)

    def test_nao_coberto_aparece_e_teste_doc_e_arquivo_removido_ficam_fora(self):
        self.salvar({"run.sh": "#!/bin/sh\nif [ -f x ]; then :; fi\n", ".github/workflows/ci.yml": "on: push\n",
                     "tools/notas": "python = 1\nif x:\n    pass\n", "tools/ferramenta": "#!/usr/bin/env python3\nif y:\n    pass\n",
                     "docs/a.md": "# t\n", "changelog.d/x.md": "t\n", "tests/test_x.py": "if x:\n    pass\n",
                     "novo.py": "if z:\n    pass\n"})
        self.salvar({"lib.py": None})
        r = self.cobertura()
        self.assertEqual(r.stdout.splitlines()[1:], ["texto sem mutante · .github/workflows/ci.yml:1 · on: push",
                         "sem mutante · novo.py:1 · z", "texto sem mutante · run.sh:2 · if [ -f x ]; then :; fi",
                         "sem mutante · tools/ferramenta:2 · y", "texto sem mutante · tools/notas:1 · python = 1"])
        self.assertEqual(r.returncode, 1)

    def test_limites_e_nomes_de_arquivo_hostis(self):
        for nome, texto in {"a.py": "if :\n", "b.py": "x = 1\n" * 200000}.items():
            with self.subTest(nome):
                self.salvar({nome: texto})
                self.assertEqual(self.cobertura().returncode, 2)
                git(self.dir, "reset", "-q", "--hard", self.base)
        self.salvar({f"f{i}.txt": "" for i in range(300)})
        self.assertEqual(self.cobertura().returncode, 0)
        self.salvar({"mais.txt": ""})
        self.assertEqual(self.cobertura().returncode, 2)
        git(self.dir, "reset", "-q", "--hard", self.base)
        self.salvar({"-x.py": "if y:\n    pass\n", "a b.py": "if z:\n    pass\n"})
        r = self.cobertura()
        self.assertEqual((r.returncode, r.stdout.splitlines()[1:]), (1, ["sem mutante · -x.py:1 · y", "sem mutante · a b.py:1 · z"]))
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.dir)
        with self.assertRaises(ValueError):
            self.f.ler_no_commit(self.base, "nao_existe.py")

    def test_cobertura_e_base_vem_juntos_e_sem_spec(self):
        for args in (("--cobertura",), ("--base", self.base), ("--cobertura", "--base", self.base, "spec.json")):
            with self.subTest(args):
                r = self.rodar(*args)
                self.assertEqual(r.returncode, 2)
                self.assertIn("vêm juntos", r.stderr)

    # E4-IL e ISENTA-POR-TEXTO: a apagada uma vez casa pelo texto do nó; `linha_base` (de specs antigas) é ignorada.
    REPETIDA = "x = 1\nif x > 100 and y:\n    x = 2\nif x > 100 and y:\n    x = 3\n"
    SEM_A_PRIMEIRA = "x = 1\nx = 2\nif x > 100 and y:\n    x = 3\n"
    POR_LINHA = {**ISENTA, "linha_base": 2}

    def por_linha(self, lista, base=REPETIDA, ponta=SEM_A_PRIMEIRA):
        """Cobertura da `ponta` sobre a `base` com as `isentas` da spec `i`, a partir do commit inicial."""
        git(self.dir, "reset", "-q", "--hard", git(self.dir, "rev-list", "--max-parents=0", "HEAD").strip())
        self.salvar({"lib.py": base}, base=True)
        self.salvar({"lib.py": ponta, **self.isentas(lista)})
        return self.cobertura()

    def test_isenta_pelo_texto_libera_a_apagada_repetida_e_sobrevive_a_base_deslocada(self):  # ISENTA-POR-TEXTO
        for antes in ("", 's = "ção"\n', "# linha nova da base\n" * 9):  # bytes e linhas deslocados antes da condição
            linha, base, ponta = 2 + antes.count("\n"), antes + self.REPETIDA, antes + self.SEM_A_PRIMEIRA
            for lista in ([self.ISENTA], [self.POR_LINHA], [{**self.POR_LINHA, "linha_base": 99}]):  # a linha não conta
                with self.subTest(antes=antes, lista=lista):
                    r = self.por_linha(lista, base, ponta)
                    self.assertEqual((r.returncode, r.stdout.splitlines()[1:]),
                                     (0, [f"isenta · lib.py:{linha}(base) · {self.MOTIVO}"]), r.stderr)
        nova = self.SEM_A_PRIMEIRA + "if w > 500 and v:\n    x = 4\n"
        r = self.por_linha([self.POR_LINHA, {**self.ISENTA, "trecho": "w > 500 and v"}], ponta=nova)
        self.assertEqual((r.returncode, r.stdout.splitlines()[1:]), (0, [f"isenta · lib.py:5 · {self.MOTIVO}",
                         f"isenta · lib.py:2(base) · {self.MOTIVO}"]), r.stderr)

    def test_isenta_pelo_texto_que_nao_casa_o_no_fica_solta(self):
        duas = "x = 1\nif x > 100 and y:\n    x = 2\nif z > 300 and w:\n    x = 3\n"
        casos = {"outro arquivo": ([{**self.ISENTA, "arquivo": "outro.py"}], {}),
                 "trecho fora do nó": ([{**self.POR_LINHA, "trecho": "x = 1\nif x > 100"}], {}),
                 "trecho que não está no arquivo": ([{**self.ISENTA, "trecho": "q > 700 and r"}], {}),
                 "isenta repetida": ([self.ISENTA, self.ISENTA], {}),
                 "condição que ficou": ([{**self.ISENTA, "trecho": "z > 300 and w"}, self.ISENTA],
                                        {"base": duas, "ponta": "x = 1\nx = 2\nif z > 300 and w:\n    x = 3\n"})}
        for nome, (lista, arquivos) in casos.items():
            with self.subTest(nome):
                r = self.por_linha(lista, **arquivos)
                self.assertEqual(r.returncode, 1, r.stdout)  # v0478 E17.1: era rc 2, sem a cobertura
                self.assertTrue(r.stdout.splitlines()[-1].startswith("isenta velha · tests/mutantes/i.json: "), r.stdout)
        r = self.por_linha([self.ISENTA], base=duas, ponta="x = 1\nx = 2\nx = 3\n")
        self.assertEqual((r.returncode, r.stdout.splitlines()[1:]), (1, ["apagada · lib.py:4(base) · z > 300 and w",
                         f"isenta · lib.py:2(base) · {self.MOTIVO}"]), "a isenta não solta a outra apagada")

    def test_isenta_por_linha_cobre_uma_condicao_so(self):  # C-4: duas condições externas na mesma linha da base
        base = "obj = 1\nif obj.ready > 100 and ok: y = 1 if obj.ready > 100 or z else 2\n"
        uma = {**self.POR_LINHA, "trecho": "obj.ready > 100"}
        r = self.por_linha([uma], base, "obj = 1\n")
        self.assertEqual((r.returncode, sorted(x.split(" · ")[0] for x in r.stdout.splitlines()[1:])), (1, ["apagada", "isenta"]))
        duas = [{**uma, "trecho": "obj.ready > 100 and ok"}, {**uma, "trecho": "obj.ready > 100 or z"}]
        self.assertEqual(self.por_linha(duas, base, "obj = 1\n").returncode, 0)

    def test_isenta_por_linha_nao_casa_texto_apagado_duas_vezes(self):  # C-4: A1 e sonda S1 da segurança g6
        ponta, usadas = "x = 1\nx = 2\nx = 3\n", set()
        saida = self.f.analisar("lib.py", [([2, 3, 4, 5], [2, 3])], self.REPETIDA, ponta, [], [self.POR_LINHA], usadas)
        self.assertEqual((saida, usadas), (["apagada · lib.py:2(base) · x > 100 and y"], set()))
        for lista in ([self.POR_LINHA], [self.POR_LINHA, {**self.POR_LINHA, "linha_base": 4}]):
            with self.subTest(len(lista)):
                self.assertNotEqual(self.por_linha(lista, ponta=ponta).returncode, 0)

    def test_isenta_da_apagada_repetida_com_trecho_alem_do_no_e_velha(self):  # v0478 E17.1: o caminho sem `nova`
        for trecho in ("x > 100 and y:\n    x = 2", "x = 1\nif x > 100"):  # passa do nó; começa antes dele
            with self.subTest(trecho=trecho):
                r = self.por_linha([{**self.ISENTA, "trecho": trecho}], ponta="x = 1\nx = 2\nx = 3\n")
                self.assertEqual((r.returncode, [x.split(" · ")[0] for x in r.stdout.splitlines()[1:]]),
                                 (1, ["apagada", "isenta velha"]), r.stdout + r.stderr)

    def test_isenta_por_linha_invalida_e_o_teto_conta_as_duas_formas(self):
        maximo = self.f.MAXIMO_DO_ARQUIVO
        ruins = [{**self.POR_LINHA, "linha_base": v} for v in ("2", True, False, 0, -1, maximo + 1, 2.0, None)]
        ruins += [{**self.POR_LINHA, "motivo": "m" * 19}, {**self.POR_LINHA, "trecho": "x > 100 an"},
                  {**self.POR_LINHA, "extra": "x"}, {k: v for k, v in self.POR_LINHA.items() if k != "trecho"}]
        for ruim in ruins:
            with self.subTest(ruim):
                self.assertRegex(" ".join(self.f.validar_isentas([ruim])), r"^isenta 1: .*linha_base")
        self.assertEqual(self.f.validar_isentas([{**self.POR_LINHA, "linha_base": maximo}, self.POR_LINHA, self.ISENTA]), [])
        r = self.por_linha([{**self.POR_LINHA, "linha_base": True}])
        self.assertEqual(r.returncode, 2)
        self.assertRegex(r.stderr, r"isenta 1: .*linha_base")
        self.salvar({**self.isentas([self.POR_LINHA] * 5), **self.isentas([self.ISENTA] * 4, "j")})
        r = self.cobertura()
        self.assertEqual(r.returncode, 2)
        self.assertIn("mais de 8 isentas somadas", r.stderr)



class Conferir(unittest.TestCase):
    """`--conferir --base` (E1.140 da v047): o `de` e a `linha_base` das specs do diff no lugar, sem rodar teste."""
    MOTIVO = "condição apagada de propósito no teste"

    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.dir = Path(self._t.name)
        git(self.dir, "init", "-q", "-b", "develop")
        self.salvar({"lib.py": "x = 1\nif x > 100000:\n    x = 2\n"})
        self.base = git(self.dir, "rev-parse", "HEAD").strip()

    def salvar(self, arquivos):
        for nome, texto in arquivos.items():
            (self.dir / nome).parent.mkdir(parents=True, exist_ok=True)
            (self.dir / nome).write_text(texto, encoding="utf-8")
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-qm", "c")

    def conferir(self, *args):
        return subprocess.run([sys.executable, "-I", str(FERRAMENTA), "--conferir", *args], cwd=self.dir, env=AMBIENTE,
                              capture_output=True, text=True)

    def spec(self, isentas=(), de="if x > 100000:"):
        dados = {"pedido": "x", "mutantes": [mutante(de=de, para="if x > 1000:")], "isentas": list(isentas)}
        return {"tests/mutantes/x.json": json.dumps(dados)}

    def test_de_no_lugar_sai_0_e_de_que_sumiu_depois_da_spec_sai_1_com_a_spec_e_o_trecho(self):
        self.salvar(self.spec())
        r = self.conferir("--base", self.base)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("conferidas: o trecho de cada spec do diff está no lugar", r.stdout)
        self.salvar({"lib.py": "x = 1\nif x > 100001:\n    x = 2\n"})  # a spec não muda; a linha vigiada, sim
        r = self.conferir("--base", self.base)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("tests/mutantes/x.json: M1 · o trecho aparece 0 vezes em lib.py (precisa de uma) · 'if x > 100000:'",
                      r.stdout)

    def test_varias_trocas_confere_cada_trecho(self):  # MUTANTE-VARIAS-TROCAS
        varias = mutante(de=["x = 1\n", "if x > 100000:"], para=["x = 3\n", "if x > 1000:"])
        self.salvar({"tests/mutantes/x.json": json.dumps({"pedido": "x", "mutantes": [varias]})})
        self.assertEqual(self.conferir("--base", self.base).returncode, 0)
        self.salvar({"lib.py": "x = 1\nif x > 100001:\n    x = 2\n"})  # só o 2.º trecho sai do lugar
        r = self.conferir("--base", self.base)
        self.assertEqual((r.returncode, r.stdout.splitlines()[1:]),
                         (1, ["tests/mutantes/x.json: M1 · o trecho aparece 0 vezes em lib.py (precisa de uma) · 'if x > 100000:'"]))

    def test_arquivo_vigiado_que_sumiu_sai_1_sem_cair(self):
        self.salvar({"tests/mutantes/x.json": json.dumps({"pedido": "x", "mutantes": [mutante(arquivo="sumiu.py")]})})
        r = self.conferir("--base", self.base)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("M1 · o trecho aparece 0 vezes em sumiu.py", r.stdout)

    def test_linha_base_que_bate_sai_0_e_a_deslocada_sai_1(self):
        isenta = {"arquivo": "lib.py", "trecho": "x > 100000", "motivo": self.MOTIVO, "linha_base": 2}
        self.salvar({"lib.py": "x = 1\nif x > 200:\n    x = 2\n", **self.spec([isenta], de="if x > 200:")})
        r = self.conferir("--base", self.base)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.salvar(self.spec([{**isenta, "linha_base": 3}], de="if x > 200:"))
        r = self.conferir("--base", self.base)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("tests/mutantes/x.json: isenta 1 · linha_base 3 de lib.py sem condição com o trecho na base", r.stdout)

    def test_isenta_em_arquivo_sem_parse_nao_bate(self):
        isenta = {"arquivo": "run.sh", "trecho": "[ -f /etc/x ]", "motivo": self.MOTIVO, "linha_base": 1}
        self.salvar({"run.sh": "if [ -f /etc/x ]; then :; fi\n"})
        self.base = git(self.dir, "rev-parse", "HEAD").strip()
        self.salvar(self.spec([isenta]))
        r = self.conferir("--base", self.base)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("isenta 1 · linha_base 1 de run.sh", r.stdout)

    def test_sem_spec_no_diff_sai_0_e_spec_invalida_ou_base_ilegivel_saem_2(self):
        self.salvar({"lib.py": "x = 2\n"})
        self.assertEqual(self.conferir("--base", self.base).returncode, 0)
        self.salvar({"tests/mutantes/x.json": json.dumps({"pedido": "x", "mutantes": []})})
        r = self.conferir("--base", self.base)
        self.assertEqual(r.returncode, 2)
        self.assertIn("tests/mutantes/x.json: spec inválida", r.stderr)
        self.assertEqual(self.conferir("--base", "nao-existe").returncode, 2)

    def test_spec_nova_ainda_nao_versionada_entra_e_o_rev_explicito_le_o_commit(self):  # I-074
        self.salvar({"lib.py": "x = 1\nif x > 200:\n    x = 2\n"})
        (self.dir / "tests" / "mutantes").mkdir(parents=True)
        (self.dir / "tests" / "mutantes" / "x.json").write_text(json.dumps(
            {"pedido": "x", "mutantes": [mutante(de="if x > 100000:", para="if x > 1:")]}), encoding="utf-8")
        r = self.conferir("--base", self.base)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("tests/mutantes/x.json: M1 · o trecho aparece 0 vezes em lib.py", r.stdout)
        self.assertIn("árvore de trabalho suja; conferi a árvore", r.stderr)
        r = self.conferir("--base", self.base, "--rev", "HEAD")  # o commit não tem a spec: nada a conferir
        self.assertEqual((r.returncode, r.stderr), (0, ""), r.stdout)
        r = self.conferir("--base", "HEAD")  # só a spec é nova: nenhum arquivo tocado a traz, só a lista da árvore
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("tests/mutantes/x.json: M1 · o trecho aparece 0 vezes em lib.py", r.stdout)

    def test_rev_head_le_a_spec_quebrada_do_commit_mesmo_corrigida_ou_apagada_na_arvore(self):  # sondas S1 a S3, v049
        self.salvar(self.spec(de="if x > 99:"))
        spec = self.dir / "tests" / "mutantes" / "x.json"
        casos = {"S1: árvore limpa": lambda: None,
                 "S2: corrigida só na árvore": lambda: spec.write_text(self.spec()["tests/mutantes/x.json"], encoding="utf-8"),
                 "S3: apagada só na árvore": spec.unlink}
        for nome, mexer in casos.items():
            with self.subTest(nome):
                git(self.dir, "checkout", "--", "tests")
                mexer()
                r = self.conferir("--base", self.base, "--rev", "HEAD")
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn("tests/mutantes/x.json: M1 · o trecho aparece 0 vezes em lib.py", r.stdout)

    def test_spec_da_base_fora_do_diff_fica_fora_tambem_na_arvore(self):  # o arquivo dela o diff não toca: é do --todas
        self.salvar({**self.spec(de="if x > 99:"), "outro.py": "y = 1\n"})  # já velha na base
        base = git(self.dir, "rev-parse", "HEAD").strip()
        self.salvar({"outro.py": "y = 2\n"})
        for modo in ((), ("--rev", "HEAD")):
            with self.subTest(modo):
                r = self.conferir("--base", base, *modo)
                self.assertEqual((r.returncode, r.stderr), (0, ""), r.stdout)
                self.assertIn("conferidas: o trecho de cada spec do diff está no lugar", r.stdout)

    def base_com(self, arquivos):
        """O commit-base com as specs alheias, que nenhum teste abaixo põe no diff (MUTANTE-CONFERIR-SPECS-DO-ARQUIVO)."""
        self.salvar(arquivos)
        return git(self.dir, "rev-parse", "HEAD").strip()

    def test_ataque_1_trecho_reescrito_por_commit_sem_spec_no_diff_sai_1(self):
        base = self.base_com(self.spec())
        self.salvar({"lib.py": "x = 1\nif x > 100000:\n    x = 3\n"})  # toca o arquivo, não o trecho
        for texto, rc in (("x = 1\nif x > 100000:\n    x = 3\n# fim\n", 0), ("x = 1\nif x > 100001:\n    x = 2\n", 1)):
            self.salvar({"lib.py": texto})
            for modo in ((), ("--rev", "HEAD")):
                with self.subTest(rc=rc, modo=modo):
                    r = self.conferir("--base", base, *modo)
                    self.assertEqual((r.returncode, r.stderr), (rc, ""), r.stdout)
                    self.assertEqual(r.stdout.splitlines()[1:], [
                        "tests/mutantes/x.json: M1 · o trecho aparece 0 vezes em lib.py (precisa de uma) · 'if x > 100000:'"
                        if rc else "conferidas: o trecho de cada spec do diff está no lugar"])

    def test_ataque_2_arquivo_apagado_ou_renomeado_sai_1(self):
        base = self.base_com(self.spec())
        for args in (("rm", "-q", "lib.py"), ("mv", "lib.py", "nova.py")):
            git(self.dir, "reset", "-q", "--hard", base)
            git(self.dir, *args)
            git(self.dir, "commit", "-qm", "c")
            for modo in ((), ("--rev", "HEAD")):
                with self.subTest(args=args, modo=modo):
                    r = self.conferir("--base", base, *modo)
                    self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                    self.assertIn("tests/mutantes/x.json: M1 · o trecho aparece 0 vezes em lib.py", r.stdout)

    def test_ataque_3_sem_rev_le_a_arvore_e_com_rev_o_commit(self):
        base = self.base_com(self.spec())
        (self.dir / "lib.py").write_text("x = 1\nif x > 100001:\n    x = 2\n", encoding="utf-8")  # sem commit
        r = self.conferir("--base", base)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("tests/mutantes/x.json: M1 · o trecho aparece 0 vezes em lib.py", r.stdout)
        self.assertEqual(self.conferir("--base", base, "--rev", "HEAD").returncode, 0)
        (self.dir / "tests/mutantes/x.json").unlink()  # a alheia apagada só na árvore
        self.assertEqual(self.conferir("--base", base).returncode, 0)
        git(self.dir, "commit", "-qm", "c", "lib.py")
        git(self.dir, "checkout", "-q", base, "--", "lib.py")  # o commit reescreveu; a árvore voltou ao texto da base
        r = self.conferir("--base", base, "--rev", "HEAD")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("tests/mutantes/x.json: M1 · o trecho aparece 0 vezes em lib.py", r.stdout)

    def test_ataque_4_spec_alheia_invalida_ou_ilegivel_sai_2_com_o_nome(self):
        for texto in ("{nao e json", "[]", json.dumps({"pedido": "x"}), json.dumps({"pedido": "x", "mutantes": []})):
            git(self.dir, "reset", "-q", "--hard", self.base)
            base = self.base_com({"tests/mutantes/y.json": texto})
            self.salvar({"lib.py": "x = 2\n"})
            for modo in ((), ("--rev", "HEAD")):
                with self.subTest(texto=texto, modo=modo):
                    r = self.conferir("--base", base, *modo)
                    self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                    self.assertIn("tests/mutantes/y.json", r.stderr)

    def test_da_spec_alheia_so_o_de_sem_a_isenta_nem_o_id_repetido(self):
        isenta = {"arquivo": "lib.py", "trecho": "x > 100000", "motivo": self.MOTIVO, "linha_base": 9}
        alheia = self.spec([isenta])["tests/mutantes/x.json"]
        base = self.base_com({"tests/mutantes/x.json": alheia, "tests/mutantes/w.json": alheia})  # o M1 em duas
        self.salvar({"lib.py": "x = 1\nif x > 100000:\n    x = 3\n"})
        r = self.conferir("--base", base)
        self.assertEqual((r.returncode, r.stderr), (0, ""), r.stdout)

    def test_conferir_exige_base_e_recusa_spec_e_cobertura(self):
        for args in ((), ("--base", "HEAD", "spec.json"), ("--base", "HEAD", "--cobertura")):
            with self.subTest(args):
                r = self.conferir(*args)
                self.assertEqual(r.returncode, 2)
                self.assertIn("--conferir vem com --base", r.stderr)


PENDENTES = RAIZ / "tests" / "fixtures" / "mutantes-pendentes.txt"


class ConferirTodas(unittest.TestCase):
    """`--conferir --todas` (AR-12, E2.215 da v047): o `de` de cada mutante de todas as specs, com ou sem diff, sem rodar teste."""

    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.dir = Path(self._t.name)
        self.env = sem_manutencao({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.dir), "LANG": "C.UTF-8",
                                        "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null", "GIT_AUTHOR_NAME": "t",
                                        "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"})
        subprocess.run(["git", "init", "-q", "-b", "develop"], cwd=self.dir, env=self.env, capture_output=True, check=True)
        self.salvar({"lib.py": "x = 1\nif x > 100000:\n    x = 2\n", **TESTE_DA_LIB})

    def salvar(self, arquivos):
        for nome, texto in arquivos.items():
            (self.dir / nome).parent.mkdir(parents=True, exist_ok=True)
            (self.dir / nome).write_text(texto, encoding="utf-8")
        for args in (("add", "-A"), ("commit", "-qm", "c")):
            subprocess.run(["git", *args], cwd=self.dir, env=self.env, capture_output=True, check=True)

    def todas(self, *args, cwd=None):
        return subprocess.run([sys.executable, "-I", str(FERRAMENTA), *args], cwd=cwd or self.dir, env=self.env,
                              capture_output=True, text=True, timeout=120)

    def test_spec_antiga_fora_do_diff_que_envelheceu_sai_1_e_a_alinhada_sai_0(self):
        isenta = {"arquivo": "lib.py", "trecho": "x > 100000", "motivo": "a linha_base é do --base, não do --todas", "linha_base": 9}
        self.salvar({"tests/mutantes/x.json": json.dumps({"pedido": "x", "mutantes": [mutante(de="if x > 100000:", para="if x > 1:")],
                                                          "isentas": [isenta]})})
        r = self.todas("--conferir", "--todas")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("conferidas: 1 specs, o trecho de cada mutante no lugar", r.stdout)
        self.salvar({"lib.py": "x = 1\nif x > 100001:\n    x = 2\n"})  # outro commit muda a linha; a spec não está no diff
        r = self.todas("--conferir", "--todas")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(r.stdout, "tests/mutantes/x.json: M1 · o trecho aparece 0 vezes em lib.py (precisa de uma) · 'if x > 100000:'\n")
        self.salvar({"lib.py": "if x > 100000:\nif x > 100000:\n"})
        self.assertIn("M1 · o trecho aparece 2 vezes em lib.py", self.todas("--conferir", "--todas").stdout)

    def test_sem_spec_rev_que_nao_e_commit_ou_spec_invalida_saem_2(self):
        r = self.todas("--conferir", "--todas")
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertIn("nenhuma spec em tests/mutantes/", r.stderr)
        r = self.todas("--conferir", "--todas", "--rev", "nao-existe")
        self.assertEqual(r.returncode, 2)
        self.assertIn("--rev precisa resolver a um commit", r.stderr)
        self.salvar({"tests/mutantes/x.json": json.dumps({"pedido": "x", "mutantes": []})})
        r = self.todas("--conferir", "--todas")
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertIn("tests/mutantes/x.json: spec inválida", r.stderr)

    def test_spec_que_aponta_para_arquivo_de_teste_sai_2_com_a_mensagem_da_execucao_em_todas_e_em_base(self):
        # E14.129: o --conferir recusa o que a execução recusa (arquivo de teste não se muta), nos dois modos
        self.salvar({"tests/test_a.py": "x = 1\n"})
        self.salvar({"tests/mutantes/x.json": json.dumps({"pedido": "x", "mutantes": [
            mutante(arquivo="tests/test_a.py", de="x = 1", para="x = 2", testes=["tests.test_a"])]})})
        esperado = "tests/mutantes/x.json: spec inválida (M1: arquivo de teste não se muta)"
        for args in (("--conferir", "--todas"), ("--conferir", "--base", "HEAD~1")):
            with self.subTest(args):
                r = self.todas(*args)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertNotIn("conferidas:", r.stdout)
                self.assertIn(esperado, r.stderr)
        r = self.todas("tests/mutantes/x.json")  # a execução diz o mesmo
        self.assertEqual(r.returncode, 2)
        self.assertIn("M1: arquivo de teste não se muta", r.stderr)

    def test_todas_vem_so_com_conferir_e_sem_base_spec_nem_cobertura(self):
        self.salvar({"tests/mutantes/x.json": json.dumps({"pedido": "x", "mutantes": [mutante(de="if x > 100000:")]})})
        for args in (("--todas",), ("--conferir", "--todas", "--base", "HEAD"), ("--conferir", "--todas", "spec.json"),
                     ("--conferir", "--todas", "--cobertura")):
            with self.subTest(args):
                r = self.todas(*args)
                self.assertEqual((r.returncode, r.stdout), (2, ""))
                self.assertIn("--todas vem com --conferir, sem --base, SPEC nem --cobertura", r.stderr)

    def gravar(self, nome, texto):  # na árvore, sem commit
        (self.dir / nome).write_text(texto, encoding="utf-8")

    def test_correcao_ainda_nao_commitada_confere_na_arvore_e_o_rev_head_le_o_commit(self):  # I-074
        self.salvar({"tests/mutantes/x.json": json.dumps({"pedido": "x", "mutantes": [mutante(de="if x > 100000:", para="if x > 1:")]})})
        self.salvar({"lib.py": "x = 1\nif x > 100001:\n    x = 2\n"})  # a spec envelheceu no commit
        self.assertEqual(self.todas("--conferir", "--todas").returncode, 1)
        self.gravar("tests/mutantes/x.json", json.dumps({"pedido": "x", "mutantes": [mutante(de="if x > 100001:", para="if x > 1:")]}))
        r = self.todas("--conferir", "--todas")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("conferidas: 1 specs", r.stdout)
        self.assertIn("árvore de trabalho suja; conferi a árvore, não o commit", r.stderr)
        r = self.todas("--conferir", "--todas", "--rev", "HEAD")  # o HEAD de propósito: o commit, sem aviso
        self.assertEqual((r.returncode, r.stderr), (1, ""), r.stdout)
        self.assertIn("M1 · o trecho aparece 0 vezes em lib.py", r.stdout)

    def test_arvore_limpa_nao_avisa_e_trecho_so_na_arvore_conta(self):  # I-074: o caso do CI fica igual
        self.salvar({"tests/mutantes/x.json": json.dumps({"pedido": "x", "mutantes": [mutante(de="if x > 100000:", para="if x > 1:")]})})
        r = self.todas("--conferir", "--todas")
        self.assertEqual((r.returncode, r.stderr), (0, ""), r.stdout)
        self.gravar("lib.py", "x = 1\nif x > 7:\n    x = 2\n")  # o trecho sai só da árvore
        self.assertIn("M1 · o trecho aparece 0 vezes em lib.py", self.todas("--conferir", "--todas").stdout)

    def test_arquivo_ou_spec_apagados_na_arvore_valem_como_apagados(self):  # I-074
        self.salvar({"tests/mutantes/x.json": json.dumps({"pedido": "x", "mutantes": [mutante(de="if x > 100000:", para="if x > 1:")]})})
        (self.dir / "lib.py").unlink()
        r = self.todas("--conferir", "--todas")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("M1 · o trecho aparece 0 vezes em lib.py", r.stdout)
        (self.dir / "tests" / "mutantes" / "x.json").unlink()
        r = self.todas("--conferir", "--todas")
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn("nenhuma spec em tests/mutantes/ da árvore de trabalho", r.stderr)

    def test_link_simbolico_para_fora_nao_se_segue(self):  # I-074
        fora = tempfile.TemporaryDirectory()
        self.addCleanup(fora.cleanup)
        alvo = Path(fora.name) / "lib.py"
        alvo.write_text("x = 1\nif x > 100000:\n    x = 2\n", encoding="utf-8")
        spec = json.dumps({"pedido": "x", "mutantes": [mutante(de="if x > 100000:", para="if x > 1:")]})
        self.salvar({"tests/mutantes/x.json": spec})
        (self.dir / "lib.py").unlink()
        (self.dir / "lib.py").symlink_to(alvo)
        r = self.todas("--conferir", "--todas")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("M1 · o trecho aparece 0 vezes em lib.py", r.stdout)
        (Path(fora.name) / "x.json").write_text(spec, encoding="utf-8")
        (self.dir / "tests" / "mutantes" / "x.json").unlink()
        (self.dir / "tests" / "mutantes" / "x.json").symlink_to(Path(fora.name) / "x.json")
        r = self.todas("--conferir", "--todas")
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertIn("tests/mutantes/x.json: ilegível na árvore (o caminho passa por link simbólico)", r.stderr)

    def test_teste_declarado_que_nao_resolve_sai_1_com_spec_id_e_nome(self):  # E1.1953: o controle vermelho do diário
        base = ("import unittest\nfrom fora import Mistura, Outra as Apelido\n\n\nclass Base(unittest.TestCase):\n    def test_herdado(self):\n"
                "        pass\n\n\nclass Filha(Base):\n    pass\n\n\nclass DeFora(Mistura, unittest.TestCase):\n    pass\n\n\n"
                "class Cond(unittest.TestCase):\n    if True:\n        def test_cond(self):\n            pass\n    else:\n"
                "        test_outro = None\n")
        self.salvar({"tests/test_b.py": base, "tests/evals/test_c.py": "x = 1\n", "tests/test_quebrado.py": "def (:\n",
                     "tests/test_dinamico.py": "def load_tests(loader, testes, padrao):\n    return testes\n",
                     "tests/test_ciclo.py": "class P(Q):\n    pass\n\n\nclass Q(P):\n    pass\n"})
        bons = ["tests.test_b.Filha.test_herdado", "tests.test_b.DeFora.test_da_mistura", "tests.test_b.Cond.test_cond",
                "tests.test_b.Cond.test_outro", "tests.test_b", "tests.evals.test_c", "tests.test_dinamico.Qualquer.test_x",
                "tests.test_b.Mistura.test_z", "tests.test_b.Apelido.test_q"]
        ruins = {"tests.test_b.Base.test_sumiu": "Base sem test_sumiu", "tests.test_b.Sumiu.test_x": "tests/test_b.py sem Sumiu",
                 "tests.test_nao_existe.T.test_x": "módulo ausente", "tests.test_quebrado.T.test_x": "tests/test_quebrado.py não faz parse",
                 "tests.test_b.Base.test_herdado.mais": "Base.test_herdado sem mais",
                 "tests.test_b.Filha.test_sumiu": "Filha sem test_sumiu", "tests.test_ciclo.P.test_x": "P sem test_x"}
        equivalente = {**mutante("M20", de="if x > 100000:"), "equivalente": "a justificativa do equivalente com teste"}
        equivalente["testes"] = ["tests.test_b.Base.test_sumiu"]
        self.salvar({"tests/mutantes/x.json": json.dumps({"pedido": "x", "mutantes": [
            mutante("M1", de="if x > 100000:", testes=bons), equivalente,
            *(mutante(f"M{i}", de="if x > 100000:", testes=[t]) for i, t in enumerate(ruins, 2))]})})
        r = self.todas("--conferir", "--todas")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        esperado = [f"tests/mutantes/x.json: M{i} · teste declarado não resolve: {t} ({ruins[t]})"
                    for i, t in enumerate(ruins, 2)]
        esperado.append("tests/mutantes/x.json: M20 · teste declarado não resolve: tests.test_b.Base.test_sumiu (Base sem test_sumiu)")
        self.assertEqual(sorted(r.stdout.splitlines()), sorted(esperado))

    def test_teste_renomeado_so_na_arvore_reprova_a_arvore_e_o_rev_head_le_o_commit(self):  # E1.1953 com I-074
        self.salvar({"tests/mutantes/x.json": json.dumps({"pedido": "x", "mutantes": [mutante(de="if x > 100000:")]})})
        self.gravar("tests/test_lib.py", "import unittest\n\n\nclass T(unittest.TestCase):\n    def test_borda_nova(self):\n        pass\n")
        r = self.todas("--conferir", "--todas")
        self.assertEqual((r.returncode, r.stdout), (1, "tests/mutantes/x.json: M1 · teste declarado não resolve: "
                                                       "tests.test_lib.T.test_borda (T sem test_borda)\n"))
        self.assertEqual(self.todas("--conferir", "--todas", "--rev", "HEAD").returncode, 0)
        fora = tempfile.TemporaryDirectory()
        self.addCleanup(fora.cleanup)
        (Path(fora.name) / "test_lib.py").write_text("class T:\n    def test_borda(self):\n        pass\n", encoding="utf-8")
        (self.dir / "tests" / "test_lib.py").unlink()
        (self.dir / "tests" / "test_lib.py").symlink_to(Path(fora.name) / "test_lib.py")  # link não se segue: ausente
        self.assertIn("tests.test_lib.T.test_borda (módulo ausente)", self.todas("--conferir", "--todas").stdout)

    def test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes(self):  # AR-12: a catraca só encolhe
        r = self.todas("--conferir", "--todas", cwd=RAIZ)
        self.assertIn(r.returncode, (0, 1), r.stderr)
        achados = {linha.split(" · ")[0] for linha in r.stdout.splitlines() if " · o trecho aparece " in linha}
        pendentes = {l.strip() for l in PENDENTES.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")}
        self.assertGreaterEqual(len(list((RAIZ / "tests" / "mutantes").glob("*.json"))), 400)
        self.assertEqual(sorted(achados - pendentes), [], "spec com o `de` fora da fonte atual: alinhe-a no mesmo commit que muda a linha")
        self.assertEqual(sorted(pendentes - achados), [], "a spec já confere: tire-a de tests/fixtures/mutantes-pendentes.txt")

    def test_os_ids_da_spec_do_f6_nao_repetem_os_de_outra_spec_do_pedido(self):  # S1 do review 7cb7879 (v0481 E32.1)
        """`forge-mutante <spec do F6> <outra spec do v0481>` recusava `id de mutante repetido entre as specs` (rc 2)."""
        ids = {}
        for spec in sorted((RAIZ / "tests" / "mutantes").glob("v0481-*.json")):
            ids[spec.name] = {m["id"] for m in json.loads(spec.read_text(encoding="utf-8"))["mutantes"]}
        proprios = ids.pop("v0481-f6-ci-uma-vez.json")
        self.assertLessEqual(len(proprios), 8)  # V2: acima de 8, abre um -2.json
        for nome, outros in ids.items():
            with self.subTest(nome):
                self.assertEqual(sorted(proprios & outros), [])


class ConferirIdRepetido(unittest.TestCase):
    """MUTANTE-ID-REPETIDO-SO-NO-CI (v049 E1.878): o `--conferir` acusa o id que duas specs do mesmo pedido repetem (a
    rodada, uma por pedido, recusa o repetido com rc 2), antes do QA e do CI."""
    REPETIDO = "tests/mutantes/{}.json: id de mutante repetido: M1 (também em tests/mutantes/{}.json)\n"

    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.dir = Path(self._t.name)
        self.env = sem_manutencao({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.dir), "LANG": "C.UTF-8",
                                   "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null", "GIT_AUTHOR_NAME": "t",
                                   "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"})
        subprocess.run(["git", "init", "-q", "-b", "develop"], cwd=self.dir, env=self.env, capture_output=True, check=True)
        self.salvar({"lib.py": "x = 1\nif x > 100000:\n    x = 2\n", **TESTE_DA_LIB})
        self.base = self.rodar_git("rev-parse", "HEAD").strip()

    def rodar_git(self, *args):
        return subprocess.run(["git", *args], cwd=self.dir, env=self.env, capture_output=True, text=True, check=True).stdout

    def escrever(self, arquivos):
        for nome, texto in arquivos.items():
            (self.dir / nome).parent.mkdir(parents=True, exist_ok=True)
            (self.dir / nome).write_text(texto, encoding="utf-8")

    def salvar(self, arquivos):
        self.escrever(arquivos)
        self.rodar_git("add", "-A")
        self.rodar_git("commit", "-qm", "c")

    @staticmethod
    def spec(nome, pedido="x", ident="M1"):
        dados = {"pedido": pedido, "mutantes": [mutante(ident=ident, de="if x > 100000:", para="if x > 1:")]}
        return {f"tests/mutantes/{nome}.json": json.dumps(dados)}

    def conferir(self, *args):
        return subprocess.run([sys.executable, "-I", str(FERRAMENTA), "--conferir", *args], cwd=self.dir, env=self.env,
                              capture_output=True, text=True, timeout=120)

    def test_ataque_1_todas_com_m1_em_duas_specs_do_pedido_sai_1_com_as_duas_specs(self):  # v052 E900.1223: só as que rodam juntas
        self.salvar({**self.spec("a"), **self.spec("a-2")})
        r = self.conferir("--todas", "--rev", "HEAD")
        self.assertEqual((r.returncode, r.stderr), (1, ""), r.stdout)
        self.assertEqual(r.stdout, self.REPETIDO.format("a-2", "a") + self.REPETIDO.format("a", "a-2"))

    def test_spec_dividida_conta_como_o_mesmo_pedido(self):  # `x-2.json` com pedido `x-2` é do pedido `x`
        self.salvar({**self.spec("x"), **self.spec("x-2", pedido="x-2")})
        r = self.conferir("--todas", "--rev", "HEAD")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn(self.REPETIDO.format("x-2", "x"), r.stdout)

    def test_ataque_2_base_acusa_a_spec_do_diff_contra_a_que_ja_esta_no_rev(self):
        self.salvar(self.spec("a"))
        base = self.rodar_git("rev-parse", "HEAD").strip()
        self.salvar(self.spec("a-2"))
        r = self.conferir("--base", base, "--rev", "HEAD")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(r.stdout.splitlines()[1:], [self.REPETIDO.format("a-2", "a").strip()])

    def test_base_na_arvore_acusa_a_spec_nova_ainda_sem_commit(self):
        self.salvar(self.spec("a"))
        self.escrever(self.spec("b"))
        r = self.conferir("--base", self.base)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn(self.REPETIDO.format("b", "a"), r.stdout)

    def test_spec_fora_do_diff_invalida_so_sai_da_comparacao(self):
        self.salvar({"tests/mutantes/a.json": "{nao e json", "tests/mutantes/c.json": json.dumps({"pedido": "x"})})
        base = self.rodar_git("rev-parse", "HEAD").strip()
        self.salvar(self.spec("b"))
        r = self.conferir("--base", base, "--rev", "HEAD")
        self.assertEqual((r.returncode, r.stderr), (0, ""), r.stdout)
        self.assertIn("conferidas: o trecho de cada spec do diff está no lugar", r.stdout)

    def test_base_compara_com_a_arvore_sem_rev_e_com_o_commit_com_rev(self):
        self.salvar(self.spec("a"))
        base = self.rodar_git("rev-parse", "HEAD").strip()
        self.salvar(self.spec("a-2"))
        (self.dir / "tests" / "mutantes" / "a.json").unlink()  # apagada só na árvore
        self.assertEqual(self.conferir("--base", base).returncode, 0)
        r = self.conferir("--base", base, "--rev", "HEAD")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn(self.REPETIDO.format("a-2", "a"), r.stdout)

    def test_ataque_3_pedidos_diferentes_nao_acusam(self):
        self.salvar({**self.spec("a"), **self.spec("b", pedido="y")})
        r = self.conferir("--todas", "--rev", "HEAD")
        self.assertEqual((r.returncode, r.stdout), (0, "conferidas: 2 specs, o trecho de cada mutante no lugar\n"), r.stderr)

    def test_ataque_4_ids_que_so_diferem_na_caixa_nao_contam(self):
        self.salvar({**self.spec("a"), **self.spec("b", ident="m1")})
        r = self.conferir("--todas", "--rev", "HEAD")
        self.assertEqual((r.returncode, r.stdout), (0, "conferidas: 2 specs, o trecho de cada mutante no lugar\n"), r.stderr)

    def test_ataque_5_spec_invalida_segue_rc_2_pela_mensagem_de_hoje(self):
        self.salvar({**self.spec("a"), **self.spec("b"), "tests/mutantes/c.json": json.dumps({"pedido": "x", "mutantes": []})})
        r = self.conferir("--todas", "--rev", "HEAD")
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertIn("tests/mutantes/c.json: spec inválida (de 1 a ", r.stderr)

    def test_ataque_6_sem_repeticao_a_saida_fica_igual(self):
        self.salvar({**self.spec("a"), **self.spec("b", ident="M2")})
        r = self.conferir("--todas", "--rev", "HEAD")
        self.assertEqual((r.returncode, r.stdout), (0, "conferidas: 2 specs, o trecho de cada mutante no lugar\n"), r.stderr)
        base = self.rodar_git("rev-parse", "HEAD").strip()
        self.salvar(self.spec("c", ident="M3"))
        r = self.conferir("--base", base, "--rev", "HEAD")
        self.assertEqual((r.returncode, r.stdout.splitlines()[1:]), (0, ["conferidas: o trecho de cada spec do diff está no lugar"]))


PLACAR = RAIZ / "scripts" / "placar-mutacao.py"
# `forge-mutante` falso: anota a chamada, recusa sem `--` e pedido misto (como o de verdade) e imprime uma linha por classe.
FALSO = ("import json, sys\na = sys.argv[1:]\nopen('.git/chamadas', 'a').write(json.dumps(a) + '\\n')\n"
         "specs = [json.load(open(s)) for s in a[1:]] if a[:1] == ['--'] else []\n"
         "if len({s['pedido'] for s in specs}) != 1:\n    sys.exit(2)\n"
         "for n, c in enumerate([c for s in specs for c in s['classes']]):\n"
         "    c = 'sem veredito · x.py:1 · teste declarado pulado: t' if c == 'pulado' else c + ' · x.py:1'\n"
         "    print(f'equivalente: M{n} · razão' if c.startswith('equivalente') else f'M{n} · {c}')\n"
         "print('M99 · morreu')\n"
         "sys.exit(1 if any('falha' in s['pedido'] for s in specs) else 0)\n")


class PlacarDaRelease(unittest.TestCase):
    """M-5: o placar roda o `forge-mutante` uma vez por spec da amostra (fixa mais as novas desde a tag); não é portão."""

    def commit(self, arquivos):
        for nome, classes in arquivos.items():
            dados = FALSO if nome == "bin/forge-mutante" else json.dumps({"pedido": nome, "classes": classes})
            (self.dir / nome).parent.mkdir(parents=True, exist_ok=True)
            (self.dir / nome).write_text(dados, encoding="utf-8")
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-qm", "c")

    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.dir, self.m = Path(pasta.name), "tests/mutantes/"
        git(self.dir, "init", "-q")
        (self.dir / ".git" / "chamadas").touch()
        self.commit({"bin/forge-mutante": None, self.m + "antiga.json": ["morreu"]})
        git(self.dir, "tag", "v1")
        self.commit({self.m + "placar.json": ["morreu", "morreu"], self.m + "antiga.json": ["sobreviveu"],
                     self.m + "nova-a.json": ["morreu", "sobreviveu"],
                     self.m + "nova-b.json": ["equivalente", "inválido", "sem veredito", "pulado"]})

    def placar(self, *args):
        r = subprocess.run([sys.executable, "-I", str(PLACAR), *args], cwd=self.dir, capture_output=True, text=True,
                           env={k: v for k, v in AMBIENTE.items() if k != "CI"})
        chamadas = (self.dir / ".git" / "chamadas").read_text(encoding="utf-8").splitlines()
        return r, [json.loads(c) for c in chamadas]

    def test_uma_rodada_por_spec_soma_as_classes_e_sai_0_com_sobrevivente(self):
        r, chamadas = self.placar("--desde", "v1", "--versao", "0.41.0")
        self.assertEqual(r.returncode, 0, r.stderr)
        amostra = ["placar.json", "nova-a.json", "nova-b.json"]  # a antiga, só editada desde a tag, fica fora
        self.assertEqual(chamadas, [["--", self.m + s] for s in amostra])
        self.assertIn(f"spec: {self.m}nova-a.json rc=0 mortos=1 sobreviveu=1 ", r.stdout)
        self.assertEqual(r.stdout.splitlines()[-1],
                         "placar: 0.41.0 mortos=3 sobreviveu=1 equivalente=1 invalido=1 sem-veredito=1 "
                         "sem-veredito-pulado=1 specs=3")  # A2 do review v0478: o pulo numa conta própria
        self.assertIn(f"spec: {self.m}nova-b.json rc=0 mortos=0 sobreviveu=0 equivalente=1 invalido=1 sem-veredito=1 "
                      "sem-veredito-pulado=1\n", r.stdout)

    def test_nome_que_parece_opcao_e_link_simbolico_ficam_fora(self):
        os.symlink("nova-a.json", self.dir / self.m / "link.json")
        self.commit({self.m + "--executar.json": ["morreu"]})
        r, chamadas = self.placar("--desde", "v1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f"recusada: '{self.m}--executar.json'\nrecusada: '{self.m}link.json'\n", r.stdout)
        self.assertEqual(len(chamadas), 3)
        self.assertTrue(r.stdout.endswith(" specs=3\n"))

    def test_a_nona_spec_nova_sai_fora_da_amostra(self):
        self.commit({f"{self.m}z{n}.json": ["morreu"] for n in range(1, 8)})
        r, chamadas = self.placar("--desde", "v1")
        self.assertEqual(r.stdout.splitlines()[0], f"fora da amostra: {self.m}z7.json")
        self.assertEqual(chamadas[-1], ["--", self.m + "z6.json"])
        self.assertEqual(len(chamadas), 9)

    def test_desde_que_nao_e_commit_sai_2_sem_rodar_nada(self):
        for desde in ("nao-existe", "--all", "-HEAD"):
            with self.subTest(desde):
                r, chamadas = self.placar(f"--desde={desde}")
                self.assertEqual((r.returncode, chamadas), (2, []))
                self.assertIn("não é commit", r.stderr)

    def test_spec_com_rc_diferente_de_zero_aparece_na_linha_placar(self):
        self.commit({self.m + "falha-b.json": ["morreu"]})
        r, _ = self.placar("--desde", "v1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f"spec: {self.m}falha-b.json rc=1 ", r.stdout)
        self.assertTrue(r.stdout.splitlines()[-1].endswith(f" specs=4 falhas=1 ({self.m}falha-b.json)"), r.stdout)

    def test_desde_que_nao_e_a_tag_anterior_ou_nao_e_tag_avisa_sem_mudar_o_rc(self):
        git(self.dir, "tag", "v0.1.0", "HEAD~1")
        git(self.dir, "tag", "v0.2.0")
        git(self.dir, "branch", "ramo", "HEAD~1")
        casos = (("v0.1.0", "0.3.0", "não é a tag da release anterior (v0.2.0)"),
                 ("v0.2.0", "0.3.0", None), ("v0.1.0", "0.2.0", None),
                 ("ramo", "0.3.0", "não é tag neste clone"))
        for desde, versao, esperado in casos:
            with self.subTest(desde=desde, versao=versao):
                r, _ = self.placar("--desde", desde, "--versao", versao)
                self.assertEqual(r.returncode, 0, r.stderr)
                avisos = [x for x in r.stdout.splitlines() if x.startswith("aviso:")]
                self.assertEqual(len(avisos), 1 if esperado else 0, r.stdout)
                if esperado:
                    self.assertIn(esperado, avisos[0])

    def test_marca_anterior_na_develop_vale_como_a_tag_sem_aviso(self):  # PLACAR-DESDE-MARCA (v0478 E138.3)
        git(self.dir, "tag", "v0.1.0", "HEAD~1")  # a tag da release anterior existe, mas não no commit da marca
        (self.dir / ".claude-plugin").mkdir()
        (self.dir / ".claude-plugin" / "plugin.json").write_text('{"version": "0.2.0"}\n', encoding="utf-8")
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-qm", "marca da 0.2.0 na develop")
        marca = git(self.dir, "rev-parse", "HEAD").strip()
        self.commit({self.m + "depois.json": ["morreu"]})
        r, chamadas = self.placar("--desde", marca, "--versao", "0.3.0")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("aviso:", r.stdout)
        self.assertEqual(chamadas, [["--", self.m + "placar.json"], ["--", self.m + "depois.json"]])
        r, _ = self.placar("--desde", "HEAD", "--versao", "0.3.0")  # commit que não é a marca segue avisando
        self.assertIn("aviso: --desde HEAD não é tag neste clone", r.stdout)


class MedidaDaVagaPesada(unittest.TestCase):
    """MAQ-A7: a cópia do contexto no forge-mutante faz o mesmo que a do forge-testes."""
    setUp, gravar, salvar, spec, rodar = Execucao.setUp, Execucao.gravar, Execucao.salvar, Execucao.spec, Execucao.rodar

    def test_a_linha_modo_mutante_traz_entrada_validada_e_load1(self):
        proc = Path(self._t.name) / "proc"  # E1.358: sem a vez (rc 3 no sandbox), a máquina simulada tem folga
        proc.mkdir()
        (proc / "loadavg").write_text("0.0 0.0 0.0 1/1 1\n", encoding="utf-8")
        (proc / "meminfo").write_text("MemTotal: 67108864 kB\nMemAvailable: 33554432 kB\n", encoding="utf-8")
        r = self.rodar(self.spec(mutante()), FORGE_ENTRADA="push\n", FORGE_PROC=str(proc), FORGE_NPROC="4")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        linha = (self.dir / ".forge" / "run" / "testes.log").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(linha), 1)
        self.assertRegex(linha[0], r"^\S+Z modo=mutante modulos=- duracao=[0-9.]+s saida=0 entrada=\? load1=[0-9.]+ "
                                   r"nproc=\d+ outras=(\d+|\?)$")

    def test_outras_e_contexto_toleram_falha_de_leitura(self):
        f, proc = carregar(), self.dir / "proc"
        for pid, pai, linha in ((10, 5, b"bin/forge-mutante"), (5, 1, b"suite-paralela.py"), (40, 1, b"")):  # 40 sumiu
            (proc / str(pid)).mkdir(parents=True)
            (proc / str(pid) / "stat").write_text(f"{pid} (a b) S {pai} 0", encoding="utf-8")
            (proc / str(pid) / ("cmdline" if linha else "outro")).write_bytes(linha)
        (proc / "self").mkdir()
        self.assertEqual(f.outras(proc, eu=10), 0)  # nem a própria, nem o ancestral pesado
        self.assertEqual(f.outras(self.dir / "sem-proc", eu=10), "?")
        with mock.patch("os.getloadavg", side_effect=OSError):
            self.assertIn(" load1=? ", f.contexto())


class DiffDeTextoGrande(unittest.TestCase):
    """MUTANTE-ASSERTEQUAL-TEXTO (versao-071 E2): o `assertEqual` de sequência grande de textos dá veredito no prazo."""

    TESTE_GRANDE = ("import unittest\n\n\n"
                    "def linhas(fim):\n"
                    "    return tuple(f'{i:05d} ' + ''.join(chr(97 + (i * 7 + j * 13) % 26) for j in range(60)) + fim\n"
                    "                 for i in range(400))\n\n\n"
                    "class G(unittest.TestCase):\n"
                    "    def test_tuplas(self):\n"
                    "        self.assertEqual(linhas('a'), linhas('b'))\n\n"
                    "    def test_texto(self):\n"
                    "        self.assertEqual('\\n'.join(linhas('a')), '\\n'.join(linhas('b')))\n\n"
                    "    def test_igual(self):\n"
                    "        self.assertEqual(linhas('a'), linhas('a'))\n")

    def executar(self, *ids):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "test_grande.py").write_text(self.TESTE_GRANDE, encoding="utf-8")
            registro = Path(d, "registro.jsonl")
            try:  # sem a troca, o ndiff passa de 30 s: estourar é falha da asserção, não erro do teste
                r = subprocess.run([sys.executable, str(FERRAMENTA), "--executar", *ids, "--registro", str(registro)],
                                   cwd=d, capture_output=True, text=True, timeout=30)
            except subprocess.TimeoutExpired:
                self.fail("o executor passou de 30 s montando o diff da asserção")
            self.assertEqual(r.returncode, 0, r.stderr)
            return {e["id"]: e["res"] for e in map(json.loads, registro.read_text(encoding="utf-8").splitlines())}

    def test_assertequal_de_textos_grandes_falha_dentro_do_prazo(self):
        ids = ("test_grande.G.test_tuplas", "test_grande.G.test_texto", "test_grande.G.test_igual")
        self.assertEqual(self.executar(*ids), dict(zip(ids, ("falha", "falha", "ok"))))

    def test_o_diff_omitido_e_uma_linha_so(self):
        f = carregar()
        self.assertEqual(list(f.DiffOmitido.ndiff(["a"], ["b"])), [f.DiffOmitido.AVISO])
        self.assertEqual(list(f.DiffOmitido.ndiff([], [], linejunk=None)), [f.DiffOmitido.AVISO])


class MutacaoDirigida(unittest.TestCase):
    """v046 E7 (M-1): `SPEC --base SHA` roda só os mutantes cujo arquivo mudou no diff; o resto sai `fora do diff`."""
    gravar, salvar, spec, rodar = Execucao.gravar, Execucao.salvar, Execucao.spec, Execucao.rodar
    OUTRO = "def f(y):\n    if y > 5:\n        return 1\n    return 0\n"

    def setUp(self):
        Execucao.setUp(self)
        self.gravar("outro.py", self.OUTRO)
        self.salvar()
        self.base = git(self.dir, "rev-parse", "HEAD").strip()
        self.dois = (mutante(), mutante("M2", de="y > 5", para="y >= 50", arquivo="outro.py"))

    def test_so_o_mutante_do_arquivo_mudado_roda(self):
        self.gravar("lib.py", LIB + "# mudou\n")
        self.salvar()
        r = self.rodar(self.spec(*self.dois), "--base", self.base)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(f"base={self.base} mb={self.base}", r.stdout)
        self.assertIn("M1 · morreu · lib.py:2", r.stdout)
        self.assertIn("fora do diff: M2 · outro.py", r.stdout)
        self.assertNotIn("M2 · ", r.stdout.replace("fora do diff: M2 · ", ""))

    def test_nenhum_mutante_no_diff_sai_2_sem_rodar(self):
        self.gravar("outro.py", self.OUTRO + "# mudou\n")
        self.salvar()
        r = self.rodar(self.spec(mutante()), "--base", self.base)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("nenhum mutante da spec cai no diff", r.stderr)
        self.assertNotIn("morreu", r.stdout)

    def test_teste_enfraquecido_entre_base_e_rev_roda_o_mutante_e_sobrevive(self):  # sondas S1 e S2 da v046 E7
        self.gravar("tests/test_lib.py", trocar(TESTE, "lib.limite(11), 2", "lib.limite(11), lib.limite(11)"))
        self.gravar("outro.py", self.OUTRO + "# mudou\n")
        self.salvar()
        r = self.rodar(self.spec(*self.dois), "--base", self.base)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("M1 · sobreviveu", r.stdout)
        self.assertNotIn("fora do diff: M1", r.stdout)

    def test_spec_mudada_entre_base_e_rev_roda_os_mutantes_dela(self):
        caminho = self.dir / "tests" / "mutantes" / "x.json"
        caminho.parent.mkdir(parents=True)
        caminho.write_text(json.dumps({"pedido": "x", "mutantes": [mutante()]}), encoding="utf-8")
        self.salvar()
        base = git(self.dir, "rev-parse", "HEAD").strip()
        caminho.write_text(json.dumps({"pedido": "x", "mutantes": [mutante(para="x >= 11")]}), encoding="utf-8")
        self.salvar()
        r = self.rodar(str(caminho), "--base", base)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("M1 · sobreviveu", r.stdout)
        self.assertNotIn("fora do diff", r.stdout)

    def test_helper_de_tests_enfraquecido_poe_todos_os_mutantes_no_diff(self):  # sonda S2 da v046 E7.7 (A4)
        self.gravar("tests/apoio.py", "def igual(caso, a, b):\n    caso.assertEqual(a, b)\n")
        self.gravar("tests/test_lib.py", trocar(trocar(TESTE, "self.assertEqual(lib.limite(11), 2)",
                                                              "apoio.igual(self, lib.limite(11), 2)"),
                                                       "import lib\n", "import lib\nfrom tests import apoio\n"))
        self.salvar()
        base = git(self.dir, "rev-parse", "HEAD").strip()
        self.gravar("tests/apoio.py", "def igual(caso, a, b):\n    return None\n")
        self.gravar("outro.py", self.OUTRO + "# mudou\n")
        self.salvar()
        r = self.rodar(self.spec(*self.dois), "--base", base)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("apoio de teste no diff: tests/apoio.py · todos os mutantes entram", r.stdout)
        self.assertIn("M1 · sobreviveu", r.stdout)
        self.assertNotIn("fora do diff", r.stdout)

    def enfraquecer_apoio(self, caminho, importacao):
        """Helper em `caminho` que o `tests/test_lib.py` importa; depois ele deixa de afirmar e só o `outro.py` muda."""
        self.gravar(caminho, "def igual(caso, a, b):\n    caso.assertEqual(a, b)\n")
        self.gravar("tests/test_lib.py", trocar(trocar(TESTE, "self.assertEqual(lib.limite(11), 2)", "igual(self, lib.limite(11), 2)"),
                                                       "import lib\n", f"import lib\n{importacao}\n"))
        self.salvar()
        base = git(self.dir, "rev-parse", "HEAD").strip()
        self.gravar(caminho, "def igual(caso, a, b):\n    return None\n")
        self.gravar("outro.py", self.OUTRO + "# mudou\n")
        self.salvar()
        return self.rodar(self.spec(*self.dois), "--base", base)

    def test_helper_em_test_py_importado_por_outro_teste_poe_todos_no_diff(self):  # sonda S5 da v046 E7.11 (A5)
        r = self.enfraquecer_apoio("tests/test_apoio.py", "from tests.test_apoio import igual")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("apoio de teste no diff: tests/test_apoio.py · todos os mutantes entram", r.stdout)
        self.assertIn("M1 · sobreviveu", r.stdout)

    def test_py_de_tests_mutantes_poe_todos_no_diff(self):  # sonda S6 da v046 E7.11 (A5)
        r = self.enfraquecer_apoio("tests/mutantes/apoio.py", "from tests.mutantes.apoio import igual")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("apoio de teste no diff: tests/mutantes/apoio.py · todos os mutantes entram", r.stdout)
        self.assertIn("M1 · sobreviveu", r.stdout)

    def test_test_py_importado_em_qualquer_forma_e_apoio_e_o_grep_que_falha_nao_e_nada_achado(self):
        for nome, linha in (("a", "import test_a as base"), ("b", "    from test_b import X"),
                            ("c", "from tests import (x, test_c)"), ("d", "import os, test_d")):
            self.gravar(f"tests/test_{nome}.py", "import unittest\n")
            self.gravar(f"tests/test_usa_{nome}.py", linha + "\n")
        self.gravar("tests/test_so.py", "import unittest\nNOME = 'tests.test_so.T'\n")
        self.gravar("tests/test_so_nao.py", "import test_soma\n")
        self.salvar()
        anterior = os.getcwd()
        os.chdir(self.dir)
        try:
            mudados = {f"tests/test_{n}.py" for n in "abcd"} | {"tests/test_so.py", "tests/test_usa_a.py", ""}
            self.assertEqual(carregar().apoio_de_teste(mudados, "HEAD"), [f"tests/test_{n}.py" for n in "abcd"])
            with self.assertRaisesRegex(RuntimeError, "git grep"):
                carregar().importado_por_teste("tests/test_lib.py", "0" * 40)
        finally:
            os.chdir(anterior)

    def test_teste_e_spec_de_outro_mutante_nao_poem_todos_no_diff(self):
        self.gravar("tests/test_outro.py", "import unittest\n")
        self.gravar("tests/mutantes/outra.json", "{}\n")
        self.gravar("lib.py", LIB + "# mudou\n")
        self.salvar()
        r = self.rodar(self.spec(*self.dois), "--base", self.base)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("fora do diff: M2 · outro.py", r.stdout)
        self.assertNotIn("apoio de teste", r.stdout)

    def test_modulos_do_teste_cobrem_o_arquivo_do_teste(self):
        self.assertIn("tests/test_lib.py", carregar().modulos_do_teste("tests.test_lib.T.test_borda"))

    def test_base_que_nao_e_commit_ou_sem_ancestral_sai_2(self):
        git(self.dir, "switch", "-q", "--orphan", "solta")
        self.gravar("solta.txt", "x\n")
        git(self.dir, "add", "solta.txt")
        git(self.dir, "commit", "-qm", "solta")
        solta = git(self.dir, "rev-parse", "HEAD").strip()
        git(self.dir, "switch", "-q", "-f", "develop")
        for base, texto in (("nao-existe", "--base ilegível"), (solta, "merge-base")):
            with self.subTest(base):
                r = self.rodar(self.spec(mutante()), "--base", base)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn(texto, r.stderr)
                self.assertNotIn("Traceback", r.stderr)


class LimiteDosModulos(unittest.TestCase):
    """H5 (E2.642 da v047): com --base, os `testes` de cada mutante ficam só os dos módulos que `forge-testes --listar`
    aponta para o diff; sem plano dirigido ou sem teste do mutante nele, rodam inteiros, como antes."""
    LIMITE = ("import runpy\nimport unittest\nfrom pathlib import Path\n\n"
              "limite = runpy.run_path(str(Path(__file__).resolve().parent.parent / 'bin' / 'forge-lib'))['limite']\n\n\n"
              "class T(unittest.TestCase):\n    def test_borda(self):\n        self.assertEqual(limite(11), 2)\n")
    VERMELHO = "import unittest\n\n\nclass T(unittest.TestCase):\n    def test_falha(self):\n        self.fail('fora')\n"
    TESTES = ("tests.test_forge_lib.T.test_borda", "tests.test_vermelho.T.test_falha")

    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        base = Path(self._t.name)
        self.dir, self.tmp = base / "repo", base / "tmp"
        self.tmp.mkdir()
        self.dir.mkdir()
        git(self.dir, "init", "-q", "-b", "develop")
        for nome, texto in (("bin/forge-lib", LIB), ("tests/test_forge_lib.py", self.LIMITE),
                            ("tests/test_forge.py", "import unittest\n"), ("tests/test_vermelho.py", self.VERMELHO),
                            (".gitignore", ".forge\n")):
            Execucao.gravar(self, nome, texto)
        Execucao.salvar(self)
        self.base = git(self.dir, "rev-parse", "HEAD").strip()
        self.spec = Path(self._t.name) / "spec.json"
        self.spec.write_text(json.dumps({"pedido": "x", "mutantes": [
            mutante(testes=self.TESTES, arquivo="bin/forge-lib")]}), encoding="utf-8")

    def rodar(self):
        """Ambiente limpo (sem o herdado de quem roda a suíte) e Python com -I."""
        env = sem_manutencao({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.tmp),
                              "TMPDIR": str(self.tmp), "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"})
        return subprocess.run([sys.executable, "-I", str(FERRAMENTA), str(self.spec), "--base", self.base],
                              cwd=self.dir, env=env, capture_output=True, text=True)

    def mudar_o_bin(self):
        Execucao.gravar(self, "bin/forge-lib", LIB + "# mudou\n")
        Execucao.salvar(self)

    def test_teste_fora_dos_modulos_do_diff_nao_roda(self):
        self.mudar_o_bin()
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("testes fora dos módulos do diff: M1 · tests.test_vermelho.T.test_falha", r.stdout)
        self.assertIn("M1 · morreu · bin/forge-lib:2", r.stdout)

    def test_sem_plano_dirigido_roda_os_testes_declarados_inteiros(self):
        git(self.dir, "rm", "-q", "tests/test_forge.py")  # o forge-testes cai na suíte completa (módulo sem arquivo)
        self.mudar_o_bin()
        r = self.rodar()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)  # o test_vermelho roda e o controle fica vermelho
        self.assertNotIn("testes fora dos módulos do diff", r.stdout)
        self.assertNotIn("Traceback", r.stderr)

    def test_mutante_sem_teste_nos_modulos_ou_com_todos_fica_como_esta(self):
        f, m = carregar(), mutante(testes=self.TESTES)
        for modulos in (set(), {"test_outro"}, {"test_forge_lib", "test_vermelho"}, {"test_forge_lib.T", "test_vermelho"}):
            with self.subTest(modulos), mock.patch("sys.stdout", new_callable=io.StringIO) as saida:
                self.assertIs(f.limitar(m, modulos), m)
                self.assertEqual(saida.getvalue(), "")
        with mock.patch("sys.stdout", new_callable=io.StringIO):
            self.assertEqual(f.limitar(m, {"test_forge_lib"})["testes"], [self.TESTES[0]])

    def test_listar_que_falha_ou_estoura_o_prazo_nao_limita(self):
        f = carregar()
        for erro in (subprocess.TimeoutExpired("forge-testes", 60), OSError("sem python")):
            with self.subTest(erro), mock.patch.object(f.subprocess, "run", side_effect=erro), \
                    mock.patch("sys.stderr", new_callable=io.StringIO) as saida:
                self.assertEqual(f.modulos_listados(["bin/forge-lib"]), set())
                self.assertIn("forge-testes --listar falhou", saida.getvalue())


class ContratoDoListar(unittest.TestCase):
    """v048 E9.2 (review e QA c7df039 A1, sonda S1): com a catraca no plano do forge-testes, o modulos_listados, que lê o
    stdout inteiro do --listar, segue dando o recorte H5 de um diff em bin/ (antes, o conjunto vazio)."""

    def test_modulos_listados_de_bin_forge_mutante_no_forge(self):
        origem = os.getcwd()
        os.chdir(RAIZ)  # o forge-testes roda na pasta atual, com o ambiente dela (sem os GIT_* de quem roda a suíte)
        self.addCleanup(os.chdir, origem)
        limpo = sem_manutencao({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": os.environ.get("HOME", "/"),
                                "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"})
        with mock.patch.dict(os.environ, limpo, clear=True):
            listados = carregar().modulos_listados(["bin/forge-mutante"])
        self.assertLessEqual({"test_forge_mutante", "test_hooks_volta_corpus", "test_pre_push_patch"}, listados)


class CoberturaDoPedidoInteiro(unittest.TestCase):
    """Sonda S1 da segurança (v0481, 5da1505, A1): `python3 tests/catraca.py --base 3c833f3f1ba1e9770b8e5b10e7a1b0ed588d161f`
    dava rc 1 pela guarda `__main__` do hook novo sem mutante. A análise da regra das guardas da catraca
    (`analisar_com_textos`) sobre cada arquivo das specs do pedido, inteiro como novo: toda condição coberta, sem git."""

    def test_toda_condicao_dos_arquivos_das_specs_v0481_s1_gancho_coberta(self):
        fm = carregar()
        mutantes, isentas = [], []
        for spec in sorted((RAIZ / "tests" / "mutantes").glob("v0481-s1-gancho*.json")):
            dados = json.loads(spec.read_text(encoding="utf-8"))
            mutantes += [(spec.name, m) for m in dados["mutantes"]]
            isentas += dados.get("isentas", [])
        arquivos = sorted({m["arquivo"] for _spec, m in mutantes})
        self.assertGreaterEqual(len(mutantes), 16)
        for arquivo in arquivos:
            texto = (RAIZ / arquivo).read_text(encoding="utf-8")
            hunks = [(range(0, 0), range(1, texto.count("\n") + 2))]
            saida, _textos = fm.analisar_com_textos(arquivo, hunks, "", texto, mutantes, isentas, set())
            with self.subTest(arquivo=arquivo):
                self.assertGreaterEqual(len(saida), 11)
                self.assertEqual([x for x in saida if not x.startswith("coberta · ")], [])



LIB_TRECHO = "x = 1\nif x > 100000:\n    x = 2\nif x < -5000:\n    x = 3\n"
TRAVADO = "y = 1\nif y != 77777:\n    y = 2\n"


def spec_trecho(pedido, *mutantes):
    return json.dumps({"pedido": pedido, "mutantes": [
        {"id": i, "guarda": "limite", "arquivo": a, "de": de, "para": "if False:", "testes": ["tests.test_lib.T.t"]}
        for i, a, de in mutantes]})


class ConferirTrechoDoDono(unittest.TestCase):
    """`forge-mutante --conferir --trecho PATCH` (MUTANTE-SPEC-ANTIGA-ANCORA-FORA-DA-FONTE, v049 E1.1133): o trecho proposto
    ao dono para arquivo travado (patch do `git diff`, o formato de `docs/engineering/*.patch`) entra na conferência; as
    âncoras (`de`) de toda spec que muta um arquivo do trecho, do diff ou não, são conferidas contra a árvore com o trecho
    aplicado (caso real: o trecho do PR 1219 tirava a âncora de M25 a M28 de uma spec antiga, e só o CI acusava)."""

    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.raiz = Path(self._t.name)
        self.dir = self.raiz / "repo"
        self.dir.mkdir()
        self.env = sem_manutencao({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.raiz),
                                   "LANG": "C.UTF-8", "TMPDIR": str(self.raiz), "GIT_CONFIG_GLOBAL": "/dev/null",
                                   "GIT_CONFIG_SYSTEM": "/dev/null", "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                                   "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"})
        self.git("init", "-q", "-b", "develop")
        self.salvar({"lib.py": LIB_TRECHO, "hooks/travado.py": TRAVADO, **TESTE_DA_LIB,
                     "tests/mutantes/velha.json": spec_trecho("velha", ("M25", "hooks/travado.py", "if y != 77777:")),
                     "tests/mutantes/outra.json": spec_trecho("outra", ("M1", "lib.py", "if x < -5000:"))})
        self.base = self.git("rev-parse", "HEAD").strip()
        self.salvar({"tests/mutantes/nova.json": spec_trecho("nova", ("M1", "lib.py", "if x > 100000:"))})  # o diff do PR

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.dir, env=self.env, capture_output=True, text=True,
                              check=True).stdout

    def escrever(self, arquivos):
        for nome, texto in arquivos.items():
            (self.dir / nome).parent.mkdir(parents=True, exist_ok=True)
            (self.dir / nome).write_text(texto, encoding="utf-8")

    def salvar(self, arquivos):
        self.escrever(arquivos)
        self.git("add", "-A")
        self.git("commit", "-qm", "c")

    def trecho(self, arquivos):
        """O patch do dono: a mudança feita na árvore, guardada fora do repositório e desfeita."""
        self.escrever(arquivos)
        self.git("add", "-A")
        caminho = self.raiz / "trecho.patch"
        caminho.write_text(self.git("diff", "--cached", "HEAD"), encoding="utf-8")
        self.git("reset", "-q", "--hard", "HEAD")
        return str(caminho)

    def conferir(self, *args):
        """A saída sem a linha `base= mb= rev=` que o modo --base imprime antes de conferir."""
        r = subprocess.run([sys.executable, "-I", str(FERRAMENTA), "--conferir", *args], cwd=self.dir,
                           env=self.env, capture_output=True, text=True, timeout=120)
        r.stdout = "".join(x for x in r.stdout.splitlines(keepends=True) if not x.startswith("base="))
        return r

    def test_trecho_que_apaga_a_ancora_de_spec_fora_do_diff_sai_1_nos_tres_modos(self):  # o 1219: M25 a M28
        patch = self.trecho({"hooks/travado.py": trocar(TRAVADO, "77777", "88888")})
        for modo in (("--base", self.base), ("--base", self.base, "--rev", "HEAD"), ("--todas",)):
            with self.subTest(modo):
                self.assertEqual(self.conferir(*modo).returncode, 0)  # sem o trecho, tudo no lugar
                r = self.conferir(*modo, "--trecho", patch)
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertEqual(r.stdout, "tests/mutantes/velha.json: M25 · o trecho aparece 0 vezes em "
                                           "hooks/travado.py (precisa de uma) · 'if y != 77777:'\n")

    def test_trecho_que_leva_a_spec_junto_sai_0_e_a_spec_nova_do_trecho_e_conferida(self):
        patch = self.trecho({"hooks/travado.py": trocar(TRAVADO, "77777", "88888"),
                             "tests/mutantes/velha.json": spec_trecho("velha", ("M25", "hooks/travado.py", "if y != 88888:"))})
        r = self.conferir("--base", self.base, "--trecho", patch)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(r.stdout, "conferidas: o trecho de cada spec do diff está no lugar\n")
        patch = self.trecho({"tests/mutantes/dono.json": spec_trecho("dono", ("M1", "lib.py", "if x > 99:"))})
        r = self.conferir("--base", self.base, "--trecho", patch)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("tests/mutantes/dono.json: M1 · o trecho aparece 0 vezes em lib.py", r.stdout)

    def test_spec_que_o_trecho_cria_com_id_repetido_do_pedido_sai_1(self):
        patch = self.trecho({"tests/mutantes/dono.json": spec_trecho("nova", ("M1", "lib.py", "if x > 100000:"))})
        r = self.conferir("--base", self.base, "--trecho", patch)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("tests/mutantes/dono.json: id de mutante repetido: M1 (também em tests/mutantes/nova.json)", r.stdout)

    def test_spec_de_arquivo_que_o_trecho_nao_toca_fica_fora_do_base(self):
        self.salvar({"lib.py": trocar(LIB_TRECHO, "-5000", "-5001")})  # a `outra` já velha na base: é do --todas
        base = self.git("rev-parse", "HEAD").strip()
        patch = self.trecho({"hooks/travado.py": TRAVADO + "z = 0\n"})
        r = self.conferir("--base", base, "--trecho", patch)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("outra.json", r.stdout)

    def test_isenta_de_spec_fora_do_diff_fica_fora_e_a_do_diff_segue_conferida(self):
        velha = json.loads(spec_trecho("velha", ("M25", "hooks/travado.py", "if y != 77777:")))
        velha["isentas"] = [{"arquivo": "hooks/travado.py", "trecho": "y != 77777", "linha_base": 40,
                             "motivo": "a linha_base é de outro pedido, de outra base"}]
        self.git("reset", "-q", "--hard", self.base)
        self.salvar({"tests/mutantes/velha.json": json.dumps(velha)})
        base = self.git("rev-parse", "HEAD").strip()
        self.salvar({"tests/mutantes/nova.json": spec_trecho("nova", ("M1", "lib.py", "if x > 100000:"))})
        patch = self.trecho({"hooks/travado.py": TRAVADO + "z = 0\n"})
        r = self.conferir("--base", base, "--trecho", patch)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.salvar({"tests/mutantes/velha.json": json.dumps({**velha, "pedido": "velha2"})})  # agora no diff
        r = self.conferir("--base", base, "--trecho", patch)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("tests/mutantes/velha.json: isenta 1 · linha_base 40 de hooks/travado.py", r.stdout)

    def test_com_rev_as_specs_do_trecho_vem_do_commit_e_sem_rev_da_arvore(self):
        patch = self.trecho({"hooks/travado.py": trocar(TRAVADO, "77777", "88888")})
        (self.dir / "tests/mutantes/velha.json").unlink()  # só na árvore; o commit ainda a tem
        r = self.conferir("--base", self.base, "--rev", "HEAD", "--trecho", patch)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("tests/mutantes/velha.json: M25 · o trecho aparece 0 vezes", r.stdout)
        r = self.conferir("--base", self.base, "--trecho", patch)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_trecho_que_apaga_uma_spec_tira_ela_da_conferencia(self):
        (self.dir / "tests/mutantes/velha.json").unlink()
        patch = self.trecho({"hooks/travado.py": trocar(TRAVADO, "77777", "88888")})
        for modo in (("--todas",), ("--base", self.base)):
            with self.subTest(modo):
                r = self.conferir(*modo, "--trecho", patch)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertNotIn("velha.json", r.stdout)

    def test_trecho_que_apaga_o_arquivo_ou_poe_link_no_lugar_tira_a_ancora(self):
        fora = self.raiz / "fora.py"
        fora.write_text(TRAVADO, encoding="utf-8")
        (self.dir / "hooks/travado.py").unlink()
        patch_apaga = self.trecho({})
        (self.dir / "hooks/travado.py").unlink()
        os.symlink(fora, self.dir / "hooks/travado.py")
        patch_link = self.trecho({})
        for patch in (patch_apaga, patch_link):
            with self.subTest(patch=Path(patch).read_text(encoding="utf-8")[:60]):
                r = self.conferir("--base", self.base, "--trecho", patch)
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn("M25 · o trecho aparece 0 vezes em hooks/travado.py", r.stdout)

    def test_trecho_que_nao_aplica_ilegivel_ou_vazio_sai_2_sem_conferir(self):
        velho = self.trecho({"hooks/travado.py": trocar(TRAVADO, "77777", "88888")})
        self.salvar({"hooks/travado.py": trocar(TRAVADO, "y = 1", "y = 5")})  # o contexto do patch mudou
        vazio = self.raiz / "vazio.patch"
        vazio.write_text("", encoding="utf-8")
        for patch, motivo in ((velho, "o trecho não aplica"), (str(self.raiz / "nao-existe.patch"), "nao-existe.patch"),
                              (str(vazio), "o trecho não aplica")):
            with self.subTest(patch):
                r = self.conferir("--base", self.base, "--trecho", patch)
                self.assertEqual((r.returncode, r.stdout), (2, ""), r.stderr)
                self.assertIn(motivo, r.stderr)

    def patch_de(self, nome, cabeca, corpo):
        """Patch escrito à mão (o `git diff` não gera o caminho do ataque), fora do repositório."""
        caminho = self.raiz / f"{nome}.patch"
        caminho.write_text(f"diff --git {cabeca}\n{corpo}", encoding="utf-8")
        return str(caminho)

    def vitima_com_espelho(self, nome):
        """Arquivo fora da cópia e, na árvore, o de mesmo caminho relativo, que a leitura sem --rev acharia."""
        vitima = self.raiz / "alvo" / nome
        vitima.parent.mkdir(exist_ok=True)
        vitima.write_text("ORIGINAL\n", encoding="utf-8")
        self.escrever({str(vitima).lstrip("/"): "PAYLOAD\n"})
        return vitima

    def test_trecho_com_caminho_absoluto_sai_2_sem_gravar_fora_da_copia(self):  # S1 do review e da segurança
        vitima = self.vitima_com_espelho("vitima.py")
        patch = self.patch_de("abs", f"a/{vitima} b/{vitima}", f"--- a/{vitima}\n+++ b/{vitima}\n@@ -1 +1 @@\n-x\n+y\n")
        r = self.conferir("--base", self.base, "--trecho", patch)
        self.assertEqual((r.returncode, r.stdout), (2, ""), r.stderr)
        self.assertEqual(vitima.read_text(encoding="utf-8"), "ORIGINAL\n")
        self.assertIn("caminho inválido", r.stderr)

    def test_trecho_com_ponto_ponto_sai_2_sem_criar_pasta_fora_da_copia(self):  # S2
        patch = self.patch_de("dotdot", "a/../fora/novo/z.py b/../fora/novo/z.py",
                              "--- a/../fora/novo/z.py\n+++ b/../fora/novo/z.py\n@@ -1 +1 @@\n-x\n+y\n")
        r = self.conferir("--base", self.base, "--trecho", patch)
        self.assertEqual((r.returncode, r.stdout), (2, ""), r.stderr)
        self.assertFalse((self.raiz / "fora").exists())
        self.assertIn("caminho inválido", r.stderr)

    def test_trecho_que_cria_nome_com_tabulacao_sai_2_sem_gravar_fora(self):  # S3: o nome não se parte no TAB
        vitima = self.vitima_com_espelho("v3.py")
        patch = self.patch_de("tab", f'"a/x\\t{vitima}" "b/x\\t{vitima}"',
                              f'new file mode 100644\n--- /dev/null\n+++ "b/x\\t{vitima}"\n@@ -0,0 +1 @@\n+r\n')
        r = self.conferir("--base", self.base, "--trecho", patch)
        self.assertEqual((r.returncode, r.stdout), (2, ""), r.stderr)
        self.assertEqual(vitima.read_text(encoding="utf-8"), "ORIGINAL\n")
        self.assertIn("caminho inválido (caractere de controle)", r.stderr)  # o nome inteiro, não o pedaço depois do TAB

    def test_trecho_vem_so_com_conferir(self):
        patch = self.trecho({"hooks/travado.py": TRAVADO + "z = 0\n"})
        for args in (("--trecho", patch), ("tests/mutantes/nova.json", "--trecho", patch),
                     ("--cobertura", "--base", self.base, "--trecho", patch),
                     ("--conferir", "--base", self.base, "tests/mutantes/nova.json", "--trecho", patch),
                     ("--conferir", "--base", self.base, "--cobertura", "--trecho", patch)):
            with self.subTest(args):
                r = subprocess.run([sys.executable, "-I", str(FERRAMENTA), *args], cwd=self.dir, env=self.env,
                                   capture_output=True, text=True, timeout=120)
                self.assertEqual((r.returncode, r.stdout), (2, ""))
                self.assertIn("--trecho vem com --conferir", r.stderr)


class SpecsDoForge(unittest.TestCase):
    """As specs reais de tests/mutantes/ (v049 E1.1669): aqui, e não no test_mutantes_id_unico, porque o plano do
    forge-testes de toda spec tocada já roda este módulo (a varredura de pasta leva o módulo ao plano, E1.1673)."""

    def test_specs_do_forge_nao_repetem_id_no_pedido_fora_do_legado(self):
        specs = sorted((RAIZ / "tests" / "mutantes").glob("*.json"))
        self.assertGreater(len(specs), 1000, "a pasta das specs sumiu ou mudou de lugar")
        self.assertEqual(problemas(repetidos(specs), LEGADO), [])


if __name__ == "__main__":
    unittest.main()
