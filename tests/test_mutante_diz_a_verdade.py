"""v052 E900.956 (MUTANTE-DEFEITOS-TRIADOS, grupo 1): o `forge-mutante` só diz que provou o que provou e, ao parar, deixa a
pasta limpa. Specs de brinquedo em repositórios descartáveis; subprocesso com `python -I` e ambiente limpo."""
import importlib.machinery
import importlib.util
import io
import json
import os
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401  (guarda do .git/config comum)

COBRE = ("bin/forge-mutante",)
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
        self.addCleanup(self.f.ABORTAR.clear)
        fim = threading.Event()  # na suíte há outra thread, e o sistema pode entregar o sinal a ela
        outra = threading.Thread(target=fim.wait)
        outra.start()
        self.addCleanup(outra.join)
        self.addCleanup(fim.set)

    def sinalizar(self, sinal):
        os.kill(os.getpid(), sinal)
        time.sleep(0.05)  # entregue a outra thread, o tratador roda na principal um instante depois

    def rodada(self, provar, quantos=2):
        """(código da saída pelo sinal, stdout) de uma `principal` com o `provar` dublê, em série."""
        specs = [(b"{}", {"pedido": "x", "mutantes": [mutante(f"M{n}") for n in range(1, quantos + 1)]})]
        with mock.patch.object(self.f, "git", return_value=""), mock.patch.object(self.f, "provar", provar), \
                mock.patch.object(self.f, "anotar"), mock.patch.object(self.f.tempfile, "tempdir", self._t.name), \
                mock.patch("sys.stdout", new_callable=io.StringIO) as saida, \
                self.assertRaises((SystemExit, KeyboardInterrupt)) as parou:  # o Ctrl-C cru reprova sem parar a suíte
            self.f.principal(specs, "a" * 40, 5)
        return getattr(parou.exception, "code", None), saida.getvalue()

    def test_o_mutante_morto_pelo_sinal_nao_conta_como_pronto(self):
        encerrar, em_curso, acabou = self.f.encerrar_todos, threading.Event(), threading.Event()

        def encerrar_e_esperar():  # o mutante em curso termina antes de a rodada seguir: a corrida, sempre perdida
            encerrar()
            acabou.wait(5)
            time.sleep(0.3)

        def provar(m, *_):
            if m["id"] == "M2":
                em_curso.set()
                self.f.ABORTAR.wait(30)
                acabou.set()
                return "M2 · sem veredito · lib.py:2", 2, False
            return "M1 · morreu · lib.py:2", 0, True

        def sinal_com_o_m2_em_curso(_antes):  # na principal, com o M1 pronto: da thread do mutante, o sinal que chega
            em_curso.wait(30)                 # quando a principal entra na espera só é tratado no fim do M2 (CI, 1%)
            signal.raise_signal(signal.SIGTERM)
            return []

        with mock.patch.object(self.f, "encerrar_todos", encerrar_e_esperar), \
                mock.patch.object(self.f, "mudanca_da_arvore", sinal_com_o_m2_em_curso):
            codigo, saida = self.rodada(provar)
        self.assertEqual(codigo, 128 + signal.SIGTERM)
        self.assertIn("com 1 de 2 mutantes prontos; nada foi provado", saida)

    def test_sinal_antes_de_a_rodada_comecar_apaga_a_pasta_e_devolve_os_tratadores(self):
        criar = tempfile.mkdtemp
        tratadores = {signal.SIGTERM: signal.SIG_DFL, signal.SIGHUP: signal.SIG_DFL, signal.SIGINT: signal.default_int_handler}
        for sinal in tratadores:
            with self.subTest(sinal.name):
                for s, tratador in tratadores.items():
                    signal.signal(s, tratador)

                def criar_e_sinalizar(*args, **nomeados):
                    pasta = criar(*args, **nomeados)
                    self.sinalizar(sinal)
                    return pasta

                chamados = []
                with mock.patch.object(self.f.tempfile, "mkdtemp", criar_e_sinalizar):
                    codigo, saida = self.rodada(lambda m, *_: chamados.append(m["id"]))
                self.assertEqual(codigo, 128 + sinal)
                self.assertIn(f"parou pelo sinal (saída {128 + sinal}) com 0 de 2 mutantes prontos; nada foi provado", saida)
                self.assertEqual((chamados, os.listdir(self._t.name)), ([], []))
                self.assertEqual({s: signal.getsignal(s) for s in tratadores}, tratadores)

    def test_sinal_entre_dois_envios_encerra_o_mutante_ja_enviado(self):
        encerrou, enviar = [], self.f.concurrent.futures.ThreadPoolExecutor.submit

        def enviar_e_sinalizar(pool, *args):
            futuro = enviar(pool, *args)
            self.sinalizar(signal.SIGTERM)
            return futuro

        def provar(m, *_):
            encerrou.append(self.f.ABORTAR.wait(5))
            return f"{m['id']} · morreu · lib.py:2", 0, True

        with mock.patch.object(self.f.concurrent.futures.ThreadPoolExecutor, "submit", enviar_e_sinalizar):
            codigo, saida = self.rodada(provar)
        self.assertEqual(codigo, 128 + signal.SIGTERM)
        self.assertEqual(encerrou, [True])
        self.assertIn("com 0 de 2 mutantes prontos; nada foi provado", saida)
        self.assertEqual(os.listdir(self._t.name), [])

    def test_ctrl_c_ignorado_por_quem_chamou_segue_ignorado(self):  # o shell ignora o SIGINT do segundo plano
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        criar, chamados = tempfile.mkdtemp, []

        def criar_e_sinalizar(*args, **nomeados):
            self.sinalizar(signal.SIGINT)
            return criar(*args, **nomeados)

        def provar(m, *_):
            chamados.append(m["id"])
            os.kill(os.getpid(), signal.SIGINT)
            os.kill(os.getpid(), signal.SIGTERM)
            self.f.ABORTAR.wait(5)
            return f"{m['id']} · morreu · lib.py:2", 0, True

        with mock.patch.object(self.f.tempfile, "mkdtemp", criar_e_sinalizar):
            codigo, _ = self.rodada(provar, quantos=1)
        self.assertEqual((codigo, chamados), (128 + signal.SIGTERM, ["M1"]))
        self.assertEqual(signal.getsignal(signal.SIGINT), signal.SIG_IGN)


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


class CorteDosTestes(unittest.TestCase):
    """Com --base, o corte dos testes não tira o que desmente o mutante: aceito com os do diff, o equivalente e o de várias
    trocas ainda passam pelos do diff e pelos inteiros, cada rodada em cópia limpa, e essa conferência só recusa."""
    LIB = "def limite(x):\n    a = x > 10\n    b = x > 20\n    return 2 if a or b else 0\n"
    CARGA = ("import runpy\nimport unittest\nfrom pathlib import Path\n\n"
             "limite = runpy.run_path(str(Path(__file__).resolve().parent.parent / 'bin' / 'lim.py'))['limite']\n\n\n"
             "class T(unittest.TestCase):\n    def test_t(self):\n        self.assertEqual(limite({}), {})\n")
    DO_DIFF = "tests.test_lim.T.test_t"

    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        base = Path(self._t.name)
        self.dir, self.tmp = base / "repo", base / "tmp"
        self.tmp.mkdir()
        self.env = sem_manutencao({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.tmp), "LC_ALL": "C.UTF-8",
                                   "TMPDIR": str(self.tmp), "FORGE_ENTRADA": "push", "GIT_CONFIG_GLOBAL": "/dev/null",
                                   "GIT_CONFIG_SYSTEM": "/dev/null", "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                                   "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"})
        for nome, texto in (("bin/lim.py", self.LIB), ("tests/test_lim.py", self.CARGA.format(50, 2)),
                            ("tests/test_b15.py", self.CARGA.format(15, 2)), ("tests/test_b25.py", self.CARGA.format(25, 2)),
                            ("tests/test_verm.py", self.CARGA.format(5, 9)), ("tests/test_forge.py", "import unittest\n"),
                            (".gitignore", ".forge\n")):
            (self.dir / nome).parent.mkdir(parents=True, exist_ok=True)
            (self.dir / nome).write_text(texto, encoding="utf-8")
        self.git("init", "-q", "-b", "develop")
        self.git("add", "-A")
        self.git("commit", "-qm", "base")
        self.base = self.git("rev-parse", "HEAD").strip()
        (self.dir / "bin" / "lim.py").write_text(self.LIB + "# mudou\n", encoding="utf-8")
        self.git("commit", "-qam", "lim")

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.dir, env=self.env, capture_output=True, text=True, check=True).stdout

    def dirigida(self, *mutantes):
        """(código, stdout) da spec só com os `mutantes`, dirigida pelo --base."""
        return self.dirigidas(mutantes)

    def dirigidas(self, *pedidos):
        """(código, stdout) de uma chamada com uma spec por pedido, cada uma com os seus mutantes, dirigida pelo --base."""
        specs = [Path(self._t.name) / f"p{n}.json" for n in range(len(pedidos))]
        for spec, mutantes in zip(specs, pedidos):
            spec.write_text(json.dumps({"pedido": spec.stem, "mutantes": list(mutantes)}), encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", str(FERRAMENTA), *map(str, specs), "--base", self.base], cwd=self.dir,
                           env=self.env, capture_output=True, text=True, timeout=300)
        return r.returncode, r.stdout + r.stderr

    def varias(self, fora, a="a = False", b="b = False"):
        return mutante(de=["a = x > 10", "b = x > 20"], para=[a, b], arquivo="bin/lim.py", testes=(self.DO_DIFF, fora))

    def equivalente(self, fora, de="a = x > 10", para="a = x > 18"):
        return mutante(de=de, para=para, arquivo="bin/lim.py", testes=(self.DO_DIFF, fora),
                       equivalente="declarado equivalente para o teste do corte")

    def test_equivalente_que_um_teste_fora_do_diff_mata_e_invalido(self):
        codigo, saida = self.dirigida(self.equivalente("tests.test_b15.T.test_t"))
        self.assertEqual(codigo, 2, saida)
        self.assertIn("M1 · inválido · bin/lim.py · o equivalente declarado, em cópia limpa, testes (inteiros): morreu", saida)

    def test_equivalente_que_os_dois_conjuntos_confirmam_segue_verde(self):
        codigo, saida = self.dirigida(self.equivalente("tests.test_b25.T.test_t"))
        self.assertEqual(codigo, 0, saida)
        self.assertIn("M1 · equivalente · bin/lim.py:2", saida)

    def test_par_que_um_teste_fora_do_diff_mata_sozinho_e_invalido(self):
        codigo, saida = self.dirigida(self.varias("tests.test_b15.T.test_t"))
        self.assertEqual(codigo, 2, saida)
        self.assertIn("M1 · inválido · bin/lim.py · o par 1 sozinho, em cópia limpa, testes (inteiros): morreu", saida)

    def test_varias_trocas_com_teste_fora_do_diff_vermelho_sem_a_troca_e_controle_vermelho(self):
        codigo, saida = self.dirigida(self.varias("tests.test_verm.T.test_t"))
        self.assertEqual(codigo, 2, saida)
        self.assertIn("M1 · controle vermelho", saida)

    def test_varias_trocas_que_os_testes_do_diff_nao_matam_seguem_sobrevivendo(self):  # só aperta: hoje também é 1
        codigo, saida = self.dirigida(self.varias("tests.test_b25.T.test_t", a="a = x > 26", b="b = x > 30"))
        self.assertEqual(codigo, 1, saida)
        self.assertIn("M1 · sobreviveu", saida)
        self.assertIn("testes fora dos módulos do diff: M1 · tests.test_b25.T.test_t", saida)

    def test_o_sobrevivente_segue_sobrevivente_com_o_teste_de_fora_vermelho(self):  # a conferência é só do aceito
        codigo, saida = self.dirigida(self.varias("tests.test_verm.T.test_t", a="a = x > 26", b="b = x > 30"))
        self.assertEqual(codigo, 1, saida)
        self.assertIn("M1 · sobreviveu", saida)
        self.assertNotIn("falta a conferência", saida)

    # o teste do diff só vê o PRONTO quando o módulo de fora, na mesma rodada, carregou
    APOIO = ("import os\nimport unittest\n\nos.environ['PRONTO'] = '1'\n\n\n"
             "class T(unittest.TestCase):\n    def test_t(self):\n        pass\n")

    def com_testes(self, **modulos):
        """Os `modulos` de tests/ (nome=texto) entram na base; o diff segue só com bin/lim.py."""
        for nome, texto in modulos.items():
            (self.dir / "tests" / f"{nome}.py").write_text(texto, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "testes")
        self.base = self.git("rev-parse", "HEAD").strip()
        (self.dir / "bin" / "lim.py").write_text(f"{self.LIB}# depois de {self.base}\n",encoding="utf-8")
        self.git("commit", "-qam", "lim de novo")

    def do_diff(self, corpo):
        return "import os\n" + self.CARGA.format(0, 0).replace("self.assertEqual(limite(0), 0)", corpo)

    def test_varias_trocas_com_teste_do_diff_vermelho_sem_os_de_fora_e_controle_vermelho(self):
        sondas = (  # (entrada da sonda do parecer, literal; corpo do teste do diff; as trocas)
            ("forge-mutante <spec de duas trocas sem efeito> --base <base>, conjunto cortado vermelho sem a troca e inteiro verde",
             "self.assertEqual((limite(50), os.environ.get('PRONTO')), (2, '1'))", ("a = x >= 11", "b = x >= 21")),
            ("--base, duas trocas, testes [do diff, de fora]; o do diff só passa com o módulo de fora carregado e não lê o arquivo mutado",
             "self.assertEqual(os.environ.get('PRONTO'), '1')", ("a = False", "b = False")))
        for sonda, corpo, (a, b) in sondas:
            with self.subTest(sonda):
                self.com_testes(test_apoio=self.APOIO, test_lim=self.do_diff(corpo))
                codigo, saida = self.dirigida(self.varias("tests.test_apoio.T.test_t", a=a, b=b))
                self.assertEqual(codigo, 2, saida)
                self.assertIn("M1 · controle vermelho · bin/lim.py · caíram no controle: tests.test_lim.T.test_t", saida)

    def test_par_que_morre_sozinho_so_nos_testes_do_diff_e_invalido(self):
        corpo = "self.assertEqual(limite(50 if os.environ.get('PRONTO') else 15), 2)"
        self.com_testes(test_apoio=self.APOIO, test_lim=self.do_diff(corpo))
        codigo, saida = self.dirigida(self.varias("tests.test_apoio.T.test_t"))
        self.assertEqual(codigo, 2, saida)
        self.assertIn("M1 · inválido", saida)
        self.assertIn("o par 1 morre sozinho", saida)

    # sondas da segurança (A3 e A4 do 0d697ed): a develop recusa com 2; o teste de fora deixa o arquivo na cópia
    DEIXA = "(RAIZ / 'pronto').write_text('1')"
    DEPENDE = "self.assertEqual(limite(50 if (RAIZ / 'pronto').exists() else 15), 2)"
    SUJA_E_DEPENDE = "p = RAIZ / 'pronto'; e = p.exists(); p.write_text('1'); self.assertEqual(limite(50 if e else 15), 2)"

    def com_arquivo(self, do_diff, fora="pass"):
        """Os testes do diff e de fora com esses corpos; `RAIZ` é a cópia."""
        raiz = "from pathlib import Path\nRAIZ = Path(__file__).resolve().parent.parent\n"
        self.com_testes(test_lim=raiz + self.do_diff(do_diff), test_arq=raiz + self.do_diff(fora))

    def test_arquivo_deixado_pelo_teste_de_fora_nao_salva_o_par_que_morre_nos_do_diff(self):
        self.com_arquivo(self.DEPENDE, self.DEIXA)
        codigo, saida = self.dirigida(self.varias("tests.test_arq.T.test_t"))
        self.assertEqual(codigo, 2, saida)
        self.assertIn("o par 1 morre sozinho", saida)

    def test_arquivo_deixado_pelo_teste_de_fora_nao_salva_o_controle_vermelho_dos_do_diff(self):
        self.com_arquivo("self.assertTrue((RAIZ / 'pronto').exists())", self.DEIXA)
        codigo, saida = self.dirigida(self.varias("tests.test_arq.T.test_t", a="a = x >= 11", b="b = x >= 21"))
        self.assertEqual(codigo, 2, saida)
        self.assertIn("M1 · controle vermelho", saida)

    def test_equivalente_que_so_os_testes_do_diff_desmentem_e_recusado(self):
        for corpo, para, motivo in (
                ("self.assertEqual((limite(50), os.environ.get('PRONTO')), (2, '1'))", "a = x >= 11", "M1 · controle vermelho"),
                ("self.assertEqual(limite(50 if os.environ.get('PRONTO') else 15), 2)", "a = x > 18", "M1 · inválido")):
            with self.subTest(motivo):
                self.com_testes(test_apoio=self.APOIO, test_lim=self.do_diff(corpo))
                codigo, saida = self.dirigida(self.equivalente("tests.test_apoio.T.test_t", para=para))
                self.assertEqual(codigo, 2, saida)
                self.assertIn(motivo, saida)

    def test_par_que_so_sobrevive_com_o_arquivo_da_rodada_anterior_e_invalido(self):
        self.com_arquivo("self.assertEqual(limite(50), 2)", self.SUJA_E_DEPENDE)
        codigo, saida = self.dirigida(self.varias("tests.test_arq.T.test_t"))
        self.assertEqual(codigo, 2, saida)
        self.assertIn("o par 1 sozinho, em cópia limpa, testes (inteiros): morreu", saida)

    def test_par_que_so_os_testes_do_diff_matam_na_copia_limpa_e_invalido(self):  # com o de fora carregado, sobrevive
        self.com_arquivo(self.SUJA_E_DEPENDE.replace("p.exists()", "p.exists() or 'PRONTO' in os.environ"))
        self.com_testes(test_apoio=self.APOIO)
        codigo, saida = self.dirigida(self.varias("tests.test_apoio.T.test_t"))
        self.assertEqual(codigo, 2, saida)
        self.assertIn("o par 1 sozinho, em cópia limpa, testes (diff): morreu", saida)

    def test_par_que_cai_na_copia_usada_segue_recusado(self):  # a cópia limpa soma-se à rodada de antes, não a troca
        self.com_arquivo("p = RAIZ / 'n'; n = len(p.read_text()) if p.exists() else 0; p.write_text('x' * (n + 1)); "
                         "self.assertNotEqual(n, 2); self.assertEqual(limite(50), 2)")
        codigo, saida = self.dirigida(self.varias("tests.test_arq.T.test_t"))
        self.assertEqual(codigo, 2, saida)
        self.assertIn("o par 1 morre sozinho", saida)

    def test_troca_que_so_existe_na_copia_que_o_teste_mudou_e_invalida(self):
        self.com_arquivo("p = RAIZ / 'bin' / 'lim.py'; p.write_text(p.read_text().replace('x > 10', 'x > 11')); "
                         "self.assertEqual(limite(50), 2)")
        codigo, saida = self.dirigida(self.equivalente("tests.test_arq.T.test_t", de="a = x > 11", para="a = x >= 12"))
        self.assertEqual(codigo, 2, saida)
        self.assertIn("em cópia limpa, testes (diff): o trecho aparece 0 vezes", saida)

    def test_varias_trocas_que_so_juntas_morrem_seguem_verdes(self):
        codigo, saida = self.dirigida(self.varias("tests.test_b25.T.test_t"))
        self.assertEqual(codigo, 0, saida)
        self.assertIn("M1 · morreu", saida)
        self.assertIn("testes fora dos módulos do diff: M1 · tests.test_b25.T.test_t", saida)

    # sonda da segurança (A5 do 482272c): o teste de fora do M1 deixa o arquivo fora da cópia, e com ele o par do M2 sobrevive
    FALTA = "falta a conferência em cópia limpa"

    def com_estado_fora_da_copia(self):
        """(M1, que os do diff aceitam e a conferência suja; M2, que a develop recusa com 2)."""
        fora = "from pathlib import Path\nFORA = Path(os.path.expanduser('~/pronto'))\n"
        do_diff = [self.do_diff(c).replace("import os\n", "import os\n" + fora, 1) for c in (
            "FORA.write_text('1')", "self.assertEqual(limite(50 if FORA.exists() else 15), 2)")]
        self.com_testes(test_arq=do_diff[0], test_lim2=do_diff[1])
        return self.varias("tests.test_arq.T.test_t"), {**self.varias(""), "id": "M2", "testes": ["tests.test_lim2.T.test_t"]}

    def confere_a_ordem(self, codigo, saida):
        self.assertEqual(codigo, 2, saida)
        self.assertRegex(saida, rf"(?m)^M1 · morreu · .* · {self.FALTA}$")
        self.assertRegex(saida, r"(?m)^M2 · inválido · .*o par 1 morre sozinho")
        self.assertFalse((self.tmp / "pronto").exists(), "a conferência do M1 rodou numa rodada já recusada")

    def test_a_conferencia_so_roda_depois_do_veredito_de_todos_os_mutantes(self):
        self.confere_a_ordem(*self.dirigida(*self.com_estado_fora_da_copia()))

    def test_a_conferencia_so_roda_depois_das_rodadas_de_todos_os_pedidos(self):
        self.confere_a_ordem(*self.dirigidas(*([m] for m in self.com_estado_fora_da_copia())))

    def test_a_conferencia_que_passa_nao_apaga_o_sobrevivente(self):
        sobrevive = {**self.varias("", a="a = x > 26", b="b = x > 30"), "id": "M2", "testes": [self.DO_DIFF]}
        codigo, saida = self.dirigida(self.varias("tests.test_b25.T.test_t"), sobrevive)
        self.assertEqual(codigo, 1, saida)
        self.assertIn("M2 · sobreviveu", saida)

    def test_a_conferencia_e_so_dos_cortados(self):
        inteiro = {**self.varias(""), "id": "M2", "testes": [self.DO_DIFF]}
        for mutantes, conferidos in (([self.varias("tests.test_b25.T.test_t"), inteiro], 1), ([inteiro], 0)):
            with self.subTest(conferidos):
                codigo, saida = self.dirigida(*mutantes)
                self.assertEqual(codigo, 0, saida)
                self.assertEqual((saida.count("conferido em cópia limpa"), saida.count(self.FALTA)), (conferidos,) * 2, saida)

    def test_teste_de_fora_que_nao_prova_recusa_o_mutante_de_varias_trocas(self):
        classe = "import unittest\n\n\nclass T(unittest.TestCase):\n"
        self.com_testes(
            test_vazio=classe + "    pass\n",
            test_marcado=classe + "    @unittest.expectedFailure\n    def test_t(self):\n        self.fail()\n",
            test_para=self.do_diff("limite(15) or os._exit(3)"),  # sob o par 1, o executor sai sem registro
            test_pulado=classe + "    @unittest.skip('sem o recurso')\n    def test_t(self):\n        pass\n")
        for fora, motivo in (("tests.test_vazio.T", "M1 · controle vermelho"),
                             ("tests.test_ausente.T.test_t", ": tests.test_ausente.T.test_t (commite o teste e rode de novo)"),
                             ("tests.test_marcado.T.test_t", "teste declarado marcado expectedFailure: tests.test_marcado.T.test_t"),
                             ("tests.test_para.T.test_t", "o par 1 sozinho, em cópia limpa, testes (inteiros): sem veredito"),
                             ("tests.test_pulado.T.test_t", "o par 1 sozinho, em cópia limpa, testes (inteiros): sem veredito")):
            with self.subTest(fora):
                codigo, saida = self.dirigida(self.varias(fora))
                self.assertEqual(codigo, 2, saida)
                self.assertIn(motivo, saida)

    def test_so_o_equivalente_e_o_de_varias_trocas_cortados_levam_os_testes_inteiros(self):
        f, fora = carregar(), "tests.test_b25.T.test_t"
        for m, leva in ((self.varias(fora), True), (self.equivalente(fora), True), (mutante(testes=(self.DO_DIFF, fora)), False)):
            with self.subTest(m["de"]), mock.patch("sys.stdout", new_callable=io.StringIO):
                self.assertEqual(f.limitar(m, {"test_lim"}).get("testes_inteiros"), m["testes"] if leva else None)
                self.assertNotIn("testes_inteiros", f.limitar(m, {"test_lim", "test_b25"}))  # sem corte, a rodada de sempre


if __name__ == "__main__":
    unittest.main()
