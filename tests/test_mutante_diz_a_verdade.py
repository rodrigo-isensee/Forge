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


class LogDeProvaCortado(unittest.TestCase):
    """O log vazio ou sem a linha inteira da branch segue recusado, e a recusa diz o que fazer; o de outra branch, não."""
    CORTADOS = ("", "head=" + "1" * 40, "head=" + "1" * 40 + "\nbranch=melho")

    def setUp(self):
        self.f = carregar()
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.log = Path(self._t.name) / "forge-mutantes-melhoria-a.log"

    def da_branch(self):
        with mock.patch.object(self.f, "git", return_value="melhoria/a\n"), \
                mock.patch.object(self.f.tempfile, "tempdir", self._t.name):
            return self.f.log_da_branch()

    def gravar(self):
        """(código, stderr, se a rodada rodou) da reconferência na hora de gravar."""
        rodou = []
        with mock.patch("sys.stderr", new_callable=io.StringIO) as erro:
            codigo = self.f.com_log(self.log, "melhoria/a", "0" * 40, "", lambda: rodou.append(1) or 0)
        return codigo, erro.getvalue(), bool(rodou)

    def test_log_vazio_ou_cortado_recusa_e_manda_apagar(self):
        for texto in self.CORTADOS:
            with self.subTest(texto):
                self.log.write_text(texto, encoding="utf-8")
                recusa = self.da_branch()
                self.assertIsInstance(recusa, str)
                self.assertIn(f"o log de prova {self.log} está vazio ou cortado", recusa)
                self.assertIn("apague-o e rode de novo", recusa)
                self.assertEqual(self.log.read_text(encoding="utf-8"), texto)

    def test_log_cortado_depois_da_conferencia_recusa_com_a_mesma_orientacao(self):
        for texto in self.CORTADOS[1:]:  # o vazio aqui é o que a própria rodada acabou de criar
            with self.subTest(texto):
                self.log.write_text(texto, encoding="utf-8")
                codigo, erro, rodou = self.gravar()
                self.assertEqual((codigo, rodou), (2, False))
                self.assertIn("apague-o e rode de novo. Nada foi executado.", erro)
                self.assertEqual(self.log.read_text(encoding="utf-8"), texto)

    def test_log_inteiro_de_outra_branch_recusa_sem_mandar_apagar(self):
        self.log.write_text("head=" + "1" * 40 + "\nbranch=melhoria-a\nrc=0\n", encoding="utf-8")
        for recusa in (self.da_branch(), self.gravar()[1]):
            self.assertIn("não é da branch melhoria/a (2.ª linha: 'branch=melhoria-a')", recusa)
            self.assertNotIn("apague", recusa)

    def test_log_da_mesma_branch_se_reusa(self):
        self.log.write_text("head=" + "1" * 40 + "\nbranch=melhoria/a\nrc=0\n", encoding="utf-8")
        self.assertEqual(self.da_branch(), (self.log, "melhoria/a"))
        self.assertEqual(self.gravar()[::2], (0, True))


if __name__ == "__main__":
    unittest.main()
