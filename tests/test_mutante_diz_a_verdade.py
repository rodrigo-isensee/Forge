"""v052 E900.956 (MUTANTE-DEFEITOS-TRIADOS, grupo 1): o `forge-mutante` só diz que provou o que provou e, ao parar, deixa a
pasta limpa. Specs de brinquedo em repositórios descartáveis; subprocesso com `python -I` e ambiente limpo."""
import importlib.machinery
import importlib.util
import io
import os
import signal
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401  (guarda do .git/config comum)

FERRAMENTA = Path(__file__).resolve().parent.parent / "bin" / "forge-mutante"


def carregar():
    carregador = importlib.machinery.SourceFileLoader("forge_mutante_verdade", str(FERRAMENTA))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader("forge_mutante_verdade", carregador))
    carregador.exec_module(modulo)
    return modulo


def mutante(ident="M1", de="x > 10", para="x >= 100", testes=("tests.test_lib.T.test_borda",), arquivo="lib.py", **extra):
    return {"id": ident, "guarda": "limite", "arquivo": arquivo, "de": de, "para": para, "testes": list(testes), **extra}


class ParadaPeloSinal(unittest.TestCase):
    """O sinal em qualquer ponto da rodada: a conta de prontos é a de antes dele, e nada fica para trás."""

    def setUp(self):
        self.f = carregar()
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        for s in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):  # o teste vermelho não deixa o tratador para os outros
            self.addCleanup(signal.signal, s, signal.getsignal(s))
        self.addCleanup(signal.pthread_sigmask, signal.SIG_SETMASK, signal.pthread_sigmask(signal.SIG_BLOCK, []))
        self.addCleanup(self.f.ABORTAR.clear)

    def rodada(self, provar, quantos=2):
        """(código da saída pelo sinal, stdout) de uma `principal` com o `provar` dublê, em série."""
        specs = [(b"{}", {"pedido": "x", "mutantes": [mutante(f"M{n}") for n in range(1, quantos + 1)]})]
        with mock.patch.object(self.f, "git", return_value=""), mock.patch.object(self.f, "provar", provar), \
                mock.patch.object(self.f, "anotar"), mock.patch.object(self.f.tempfile, "tempdir", self._t.name), \
                mock.patch("sys.stdout", new_callable=io.StringIO) as saida, self.assertRaises(SystemExit) as parou:
            self.f.principal(specs, "a" * 40, 5)
        return parou.exception.code, saida.getvalue()

    def test_o_mutante_morto_pelo_sinal_nao_conta_como_pronto(self):
        encerrar, acabou = self.f.encerrar_todos, threading.Event()

        def encerrar_e_esperar():  # o mutante em curso termina antes de a rodada seguir: a corrida, sempre perdida
            encerrar()
            acabou.wait(5)
            time.sleep(0.3)

        def provar(m, *_):
            if m["id"] == "M2":
                os.kill(os.getpid(), signal.SIGTERM)
                self.f.ABORTAR.wait(5)
                acabou.set()
                return "M2 · sem veredito · lib.py:2", 2, False
            return "M1 · morreu · lib.py:2", 0, True

        with mock.patch.object(self.f, "encerrar_todos", encerrar_e_esperar):
            codigo, saida = self.rodada(provar)
        self.assertEqual(codigo, 128 + signal.SIGTERM)
        self.assertIn("com 1 de 2 mutantes prontos; nada foi provado", saida)


class CondicaoEditada(unittest.TestCase):
    """A condição editada guarda da velha um nome ou número do programa; palavra da linguagem não é relação."""

    @classmethod
    def setUpClass(cls):
        cls.f = carregar()

    def linhas(self, velhas, novas, *mutantes):
        """A análise de um hunk só, que troca as condições `velhas` pelas `novas`."""
        antes, depois = ("".join(f"if {c}:\n    pass\n" for c in lado) for lado in (velhas, novas))
        hunk = (range(1, 2 * len(velhas) + 1), range(1, 2 * len(novas) + 1))
        return self.f.analisar("lib.py", [hunk], antes, depois, [("x.json", m) for m in mutantes], [], set())

    def test_nome_ou_numero_do_programa_em_comum_e_edicao(self):
        for velha, nova in (("alfa is None", "alfa is not None"), ("alfa > 100", "beta >= 100")):
            with self.subTest(nova):
                m = mutante(de=f"if {nova}:", para=f"if not ({nova}):")
                self.assertEqual(self.linhas([velha], [nova], m),
                                 ["coberta · lib.py:1 · x.json:M1 · declarado, não provado"])

    def test_sem_nome_do_programa_em_comum_a_velha_sai_apagada(self):
        for velha, nova in (("alfa is None", "beta is None"), ("not alfa", "not beta"), ("alfa is True", "beta is not True")):
            with self.subTest(nova):
                m = mutante(de=f"if {nova}:", para=f"if gama or {nova}:")
                self.assertEqual(self.linhas([velha], [nova], m),
                                 ["coberta · lib.py:1 · x.json:M1 · declarado, não provado", f"apagada · lib.py:1(base) · {velha}"])

    def test_sem_nome_do_programa_em_comum_a_nova_pede_mutante_por_operando(self):
        m = mutante(de="beta is None and gama", para="beta is None")
        saida = self.linhas(["alfa is None"], ["beta is None and gama"], m)
        self.assertIn("sem mutante · lib.py:1 · operando beta is None", saida)
        self.assertIn("apagada · lib.py:1(base) · alfa is None", saida)

    def test_o_par_sem_nome_em_comum_fica_gasto_e_nao_solta_outro(self):
        # `not alfa in beta` pareia primeiro com `not gama in delta` (2 palavras da linguagem); desfazer o par antes de
        # parear as outras daria a `beta` um par que ela não tinha, e a análise passaria a aceitar mais
        velhas, novas = ["not alfa in beta", "gama"], ["not gama in delta", "beta"]
        saida = self.linhas(velhas, novas)
        self.assertCountEqual([x for x in saida if x.startswith("apagada")],
                              ["apagada · lib.py:1(base) · not alfa in beta", "apagada · lib.py:3(base) · gama"])


if __name__ == "__main__":
    unittest.main()
