"""R-TETO: duas suítes do Forge não rodam ao mesmo tempo; o pre-push espera a vez por uma trava (flock).

Cada teste roda o hook de verdade, dentro de um repositório descartável com uma suíte mínima, para não
disparar a suíte do Forge de dentro dela. A trava vive em XDG_RUNTIME_DIR apontada para uma pasta temporária.
"""
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402
from apoio_sandbox import exigir  # noqa: E402  (ENVIO-DO-SANDBOX: pula só no sandbox fora do CI)
from apoio_locale import AVISO_DE_LOCALE  # noqa: E402  (REGEX-LOCALE-ANCORA: só a linha inteira do aviso do bash)

RAIZ = Path(__file__).resolve().parent.parent
HOOK = RAIZ / ".githooks" / "pre-push"
# FORGE_SUITE_* (processos, medição, trava) da suíte que roda estes testes não vazam para a suíte de brinquedo.
AMBIENTE = sem_manutencao({k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "FORGE_SUITE_"))})

# E40.1: idioma que toda máquina tem; um LANG ausente (en_US.UTF-8 no sandbox) põe o aviso setlocale do bash
# na saída de erro, e as medidas de tamanho do texto da trava passam a contar o ambiente, não o hook.
AMBIENTE.update(LANG="C.UTF-8", LC_ALL="C.UTF-8")
AMBIENTE["FORGE_PREPUSH_SUITE"] = "afetados"  # ENVIO-LEVE: o padrão do hook não roda teste; estes testes exercitam o plano dos afetados
SUITE_RAPIDA = '''import unittest, pathlib
class T(unittest.TestCase):
    def test_roda(self):
        pathlib.Path("rodou").write_text("sim")
'''
SUITE_LENTA = '''import unittest, pathlib, time
class T(unittest.TestCase):
    def test_espera_liberar(self):
        pathlib.Path("iniciou").write_text("sim")
        for _ in range(300):
            if pathlib.Path("liberar").exists():
                return
            time.sleep(0.1)
        self.fail("ninguem liberou")
'''
SUITE_FALHA = '''import unittest
class T(unittest.TestCase):
    def test_falha(self):
        self.fail("de proposito")
'''
SUITE_VE_DESCRITOR = '''import unittest, pathlib, os
class T(unittest.TestCase):
    def test_descritor(self):
        pathlib.Path("fd9").write_text(str(os.path.exists("/proc/self/fd/9")))
'''
SUITE_ORDEM = '''import unittest, pathlib, os
class T(unittest.TestCase):
    def test_ordem(self):
        with open("ordem", "a") as f:
            f.write(os.environ["QUEM"] + "\\n")
'''
SUITE_COM_PID = '''import unittest, pathlib, os, time
class T(unittest.TestCase):
    def test_espera_liberar(self):
        # grava num temporário e renomeia: quem lê "suite-pid" nunca o vê vazio
        temporario = pathlib.Path(f"suite-pid.{os.getpid()}")
        temporario.write_text(str(os.getpid()))
        os.replace(temporario, "suite-pid")
        for _ in range(600):
            if pathlib.Path("liberar").exists():
                return
            time.sleep(0.1)
        self.fail("ninguem liberou")
'''
SUITE_VE_DURACOES = '''import unittest, pathlib, os
class T(unittest.TestCase):
    def test_duracoes(self):
        pathlib.Path("duracoes-durante").write_text(str(os.path.exists(os.environ["DURACOES"])))
'''
SEGURA_TRAVA = '''import fcntl, sys, time
f = open(sys.argv[1], "a")
fcntl.flock(f, fcntl.LOCK_EX)
print("pronto", flush=True)
time.sleep(600)
'''


class AvisoDeLocale(unittest.TestCase):
    """AVISO_DE_LOCALE tira só a linha inteira do aviso do bash, nunca uma linha do hook que o imite."""

    AVISO = "/tmp/copia/.githooks/pre-push: line 3: warning: setlocale: LC_ALL: cannot change locale (xx_YY.UTF-8): No such file or directory\n"

    def test_tira_o_aviso_do_bash_inteiro(self):
        self.assertEqual(AVISO_DE_LOCALE.sub("", "bash: line 1: warning: setlocale: LC_ALL: cannot change locale (x)\n"), "")
        self.assertEqual(AVISO_DE_LOCALE.sub("", self.AVISO + "pre-push: fila\n"), "pre-push: fila\n")

    def test_linha_do_hook_que_imita_o_aviso_no_meio_fica(self):
        linha = "pre-push: fila (x: line 3: warning: setlocale: LC_ALL: cannot change locale (y)) esperando a vez\n"
        self.assertEqual(AVISO_DE_LOCALE.sub("", linha), linha)

    def test_linha_sem_o_formato_inteiro_do_aviso_fica(self):
        linha = "x: line 3: warning: setlocale: texto da trava\n"
        self.assertEqual(AVISO_DE_LOCALE.sub("", linha), linha)


class PrePushTrava(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        base = Path(self._tmp.name)
        self.run_dir = base / "run"
        self.run_dir.mkdir()
        self.home = base / "home"  # C-13: o hook não enxerga o ~/.forge-contrib real
        self.home.mkdir()
        self.repo = base / "repo"
        (self.repo / "tests").mkdir(parents=True)
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True, env=AMBIENTE)
        self.env = dict(AMBIENTE, XDG_RUNTIME_DIR=str(self.run_dir), HOME=str(self.home), FORGE_TRAVA_ESPERA="20")
        self.trava = self.run_dir / f"forge-suite-{os.getuid()}.lock"
        self.filhos = []
        self.addCleanup(self._mata_filhos)

    def _mata_filhos(self):
        for p in self.filhos:
            if p.poll() is None:
                p.kill()
            p.wait()
            for fluxo in (p.stdout, p.stderr):
                if fluxo:
                    fluxo.close()

    def suite(self, texto):
        (self.repo / "tests" / "test_x.py").write_text(texto)

    def hook(self, *args, entrada=None, env=None, **extra):
        entrada = self.refs("melhoria/x") if entrada is None else entrada  # um push de verdade traz ao menos uma ref
        env = dict(self.env if env is None else env, **extra)
        arquivo = Path(self._tmp.name) / f"entrada-{len(self.filhos)}-{time.monotonic_ns()}"
        arquivo.write_text(entrada)
        with arquivo.open() as stdin:
            return subprocess.Popen(
                [str(HOOK), *args], cwd=self.repo, env=env, stdin=stdin,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    def roda(self, *args, entrada=None, env=None, **extra):
        p = self.hook(*args, entrada=entrada, env=env, **extra)
        self.filhos.append(p)
        saida, erro = p.communicate(timeout=60)
        return p.returncode, saida, erro

    def env_recuo(self):
        """Sem XDG_RUNTIME_DIR: a trava cai em $TMPDIR, numa subpasta forge-<uid>."""
        env = {k: v for k, v in self.env.items() if k != "XDG_RUNTIME_DIR"}
        env["TMPDIR"] = str(self.run_dir)
        return env

    def subpasta(self):
        return self.run_dir / f"forge-{os.getuid()}"

    @staticmethod
    def refs(destino, local="1" * 40, remoto="0" * 40):
        return f"refs/heads/x {local} refs/heads/{destino} {remoto}\n"

    def espera_ate(self, condicao, limite=15):
        fim = time.monotonic() + limite
        while time.monotonic() < fim:
            if condicao():
                return True
            time.sleep(0.05)
        return False

    def segura_trava(self):
        """Um processo externo que segura a trava até ser morto; devolve o processo."""
        p = subprocess.Popen([sys.executable, "-I", "-c", SEGURA_TRAVA, str(self.trava)],
                             stdout=subprocess.PIPE, text=True)
        self.filhos.append(p)
        self.assertEqual(p.stdout.readline().strip(), "pronto")
        return p

    def test_suite_sem_concorrente_roda_e_devolve_o_codigo_da_suite(self):
        self.suite(SUITE_RAPIDA)
        codigo, _, _ = self.roda()
        self.assertEqual(codigo, 0)
        self.assertTrue((self.repo / "rodou").exists())
        self.suite(SUITE_FALHA)
        codigo, _, erro = self.roda()
        self.assertEqual(codigo, 1)
        self.assertIn("testes do Forge falharam", erro)
        self.assertIn("pre-push: causa=testes", erro)  # O7 (0.44.1): a causa tipada da falha

    def test_suite_morta_por_sinal_sai_com_a_causa_sinal(self):  # O7 (0.44.1)
        self.suite("import os, signal, unittest\nclass T(unittest.TestCase):\n    def test_morre(self):\n"
                   "        os.kill(os.getpid(), signal.SIGKILL)\n")
        codigo, _, erro = self.roda()
        self.assertEqual(codigo, 1)
        self.assertIn("pre-push: causa=sinal 9", erro)

    def test_segunda_execucao_espera_a_vez(self):
        self.suite(SUITE_LENTA)
        primeira = self.hook()
        self.filhos.append(primeira)
        self.assertTrue(self.espera_ate((self.repo / "iniciou").exists), "a primeira suíte não começou")
        (self.repo / "iniciou").unlink()
        segunda = self.hook()
        self.filhos.append(segunda)
        # a segunda não pode ter começado a suíte enquanto a primeira segura a trava
        time.sleep(1.5)
        self.assertIsNone(segunda.poll(), "a segunda não esperou")
        self.assertFalse((self.repo / "iniciou").exists(), "a segunda rodou a suíte junto com a primeira")
        (self.repo / "liberar").write_text("")
        self.assertEqual(primeira.wait(timeout=60), 0)
        self.assertEqual(segunda.wait(timeout=60), 0)
        self.assertIn("esperando a vez", segunda.stderr.read())
        self.assertTrue((self.repo / "iniciou").exists(), "a segunda não rodou a suíte depois da vez")

    def test_status_acompanha_a_trava(self):
        self.suite(SUITE_LENTA)
        codigo, saida, _ = self.roda("--status")
        self.assertEqual((codigo, saida.strip()), (1, "nenhuma suíte do Forge rodando"))
        primeira = self.hook()
        self.filhos.append(primeira)
        self.assertTrue(self.espera_ate(lambda: self.roda("--status")[0] == 0), "o status não viu a suíte")
        _, saida, _ = self.roda("--status")
        self.assertIn("suíte do Forge rodando", saida)
        self.assertIn("pre-push --suite", saida)  # SUITE-INICIO-ATOMICO: a dica do caminho que espera a vez
        (self.repo / "liberar").write_text("")
        self.assertEqual(primeira.wait(timeout=60), 0)
        codigo, _, _ = self.roda("--status")
        self.assertEqual(codigo, 1)

    def test_trava_orfa_de_processo_morto_e_liberada(self):
        self.suite(SUITE_RAPIDA)
        dono = self.segura_trava()
        self.assertEqual(self.roda("--status")[0], 0)
        dono.send_signal(signal.SIGKILL)
        dono.wait()
        # o arquivo continua lá (com ou sem texto), mas ninguém o segura
        self.assertTrue(self.trava.exists())
        self.assertEqual(self.roda("--status")[0], 1)
        codigo, _, erro = self.roda()
        self.assertEqual(codigo, 0, erro)
        self.assertNotIn("esperando a vez", erro)
        self.assertTrue((self.repo / "rodou").exists())

    def test_limite_estourado_sai_com_erro_e_nao_roda_a_suite(self):
        self.suite(SUITE_RAPIDA)
        self.segura_trava()
        inicio = time.monotonic()
        codigo, _, erro = self.roda(FORGE_TRAVA_ESPERA="1")
        self.assertGreaterEqual(time.monotonic() - inicio, 0.9)
        self.assertEqual(codigo, 1)
        self.assertIn("esperando a vez", erro)
        self.assertIn("a vez não chegou", erro)
        self.assertFalse((self.repo / "rodou").exists(), "a suíte rodou sem ter a trava")

    def test_limite_invalido_e_recusado(self):
        self.suite(SUITE_RAPIDA)
        codigo, _, erro = self.roda(FORGE_TRAVA_ESPERA="logo")
        self.assertEqual(codigo, 1)
        self.assertIn("FORGE_TRAVA_ESPERA", erro)

    def test_trava_que_e_link_simbolico_e_recusada(self):
        self.suite(SUITE_RAPIDA)
        self.trava.symlink_to(self.run_dir / "alvo")
        codigo, _, erro = self.roda()
        self.assertEqual(codigo, 1)
        self.assertIn("link simbólico", erro)
        self.assertFalse((self.run_dir / "alvo").exists())

    def test_remoto_chamado_status_segue_o_caminho_normal(self):
        # o git chama o pre-push com dois argumentos (nome e URL do remoto): "--status" aí não é o modo status
        self.suite(SUITE_RAPIDA)
        self.segura_trava()
        codigo, saida, erro = self.roda("--status", "/algum/lugar", entrada=self.refs("melhoria/x"),
                                        FORGE_TRAVA_ESPERA="1")
        self.assertEqual(codigo, 1, (saida, erro))
        self.assertNotIn("suíte do Forge rodando", saida)
        self.assertIn("esperando a vez", erro)
        self.assertFalse((self.repo / "rodou").exists())
        # só o argumento "--status" sozinho é o modo status; "--status extra" não
        codigo, saida, _ = self.roda("--status", "extra", entrada=self.refs("melhoria/x"),
                                     FORGE_TRAVA_ESPERA="1")
        self.assertEqual(codigo, 1)
        self.assertNotIn("suíte do Forge rodando", saida)

    def test_envio_direto_continua_barrado_com_trava_e_com_status(self):
        self.suite(SUITE_RAPIDA)
        self.segura_trava()
        for destino in ("develop", "homolog", "main"):
            with self.subTest(destino=destino):
                for args in (("origin", "/url"), ("--status", "/url")):
                    codigo, saida, erro = self.roda(*args, entrada=self.refs(destino), FORGE_TRAVA_ESPERA="1")
                    self.assertEqual(codigo, 1, (saida, erro))
                    self.assertIn(f"envio direto para {destino} bloqueado", erro)
                    self.assertNotIn("suíte do Forge rodando", saida)
        self.assertFalse((self.repo / "rodou").exists())

    def test_recuo_cria_subpasta_700_do_usuario(self):
        self.suite(SUITE_RAPIDA)
        codigo, _, erro = self.roda(env=self.env_recuo())
        self.assertEqual(codigo, 0, erro)
        self.assertEqual(self.subpasta().stat().st_mode & 0o777, 0o700)
        self.assertTrue((self.subpasta() / f"forge-suite-{os.getuid()}.lock").exists())

    def test_texto_da_trava_traz_o_namespace_depois_do_pid(self):  # C5, C-16, C-17
        self.suite(SUITE_LENTA)
        primeira = self.hook()
        self.filhos.append(primeira)
        self.assertTrue(self.espera_ate(lambda: self.roda("--status")[0] == 0), "o status não viu a suíte")
        _, saida, _ = self.roda("--status")
        self.assertIn("ns ", saida)
        self.assertRegex(self.trava.read_text(), r"^pid [0-9]+ ns [0-9?]+ desde ")  # "pid N" segue nos dois primeiros campos
        (self.repo / "liberar").write_text("")
        self.assertEqual(primeira.wait(timeout=60), 0)

    def test_status_nao_cria_subpasta_nem_trava(self):
        codigo, saida, _ = self.roda("--status", env=self.env_recuo())
        self.assertEqual((codigo, saida.strip()), (1, "nenhuma suíte do Forge rodando"))
        self.assertEqual(list(self.run_dir.iterdir()), [])

    def test_subpasta_que_e_link_e_recusada(self):
        self.suite(SUITE_RAPIDA)
        alvo = self.run_dir / "alvo"
        alvo.mkdir()
        self.subpasta().symlink_to(alvo)
        codigo, _, erro = self.roda(env=self.env_recuo())
        self.assertEqual(codigo, 1)
        self.assertIn("não é uma pasta do próprio usuário", erro)
        self.assertEqual(list(alvo.iterdir()), [])
        self.assertFalse((self.repo / "rodou").exists())
        codigo, saida, erro = self.roda("--status", env=self.env_recuo())
        self.assertEqual(codigo, 2)
        self.assertIn("não é uma pasta do próprio usuário", erro)
        self.assertNotIn("nenhuma suíte", saida)

    def test_trava_link_dentro_da_subpasta_e_recusada(self):
        self.suite(SUITE_RAPIDA)
        self.subpasta().mkdir(mode=0o700)
        (self.subpasta() / f"forge-suite-{os.getuid()}.lock").symlink_to(self.run_dir / "alvo")
        codigo, _, erro = self.roda(env=self.env_recuo())
        self.assertEqual(codigo, 1)
        self.assertIn("link simbólico", erro)
        self.assertFalse((self.run_dir / "alvo").exists())
        self.assertFalse((self.repo / "rodou").exists())

    def test_status_com_erro_sai_com_2(self):  # PRE-PUSH-STATUS-RC, C-4, C-6, C-7
        """rc 2 = não consegui conferir; 0 = rodando e 1 = nenhuma ficam como estão. O push segue com rc 1."""
        lock = f"forge-suite-{os.getuid()}.lock"

        def subpasta_link(sub):
            (sub.parent / "alvo").mkdir()
            sub.symlink_to(sub.parent / "alvo")

        def trava_link(sub):
            sub.mkdir(mode=0o700)
            (sub / lock).symlink_to(sub.parent / "alvo-trava")

        def trava_sem_leitura(sub):
            sub.mkdir(mode=0o700)
            (sub / lock).write_text("")
            os.chmod(sub / lock, 0)

        for nome, prepara in (("subpasta link", subpasta_link), ("trava link", trava_link),
                              ("trava sem leitura", trava_sem_leitura)):
            with self.subTest(nome):
                if nome == "trava sem leitura" and os.geteuid() == 0:
                    self.skipTest("root lê arquivo sem permissão")
                tmp = Path(self._tmp.name) / f"erro-{nome.replace(' ', '-')}"
                tmp.mkdir()
                prepara(tmp / f"forge-{os.getuid()}")
                env = dict(self.env_recuo(), TMPDIR=str(tmp))
                codigo, saida, erro = self.roda("--status", env=env)
                self.assertEqual(codigo, 2, (saida, erro))
                self.assertNotIn("nenhuma suíte", saida)
                self.assertIn("pre-push --suite", erro)  # C-7: aponta o caminho que espera a vez ou falha fechado
                self.suite(SUITE_RAPIDA)
                codigo, _, _ = self.roda(env=env)
                self.assertEqual(codigo, 1, "o push segue com rc 1 no mesmo erro")
                self.assertFalse((self.repo / "rodou").exists())

    def test_subpasta_que_nao_da_para_criar_falha_fechado(self):
        # um arquivo comum com o nome da subpasta impede o mkdir: o hook não pula a suíte nem recua
        self.suite(SUITE_RAPIDA)
        self.subpasta().write_text("ocupado")
        codigo, _, erro = self.roda(env=self.env_recuo())
        self.assertEqual(codigo, 1)
        self.assertIn("não é uma pasta do próprio usuário", erro)
        self.assertFalse((self.repo / "rodou").exists())

    def recuo_com_subpasta(self, nome, modo):
        """Ambiente de recuo (TMPDIR próprio e vazio) com a subpasta forge-<uid> já criada e com o modo pedido."""
        tmp = Path(self._tmp.name) / f"recuo-{nome}"
        sub = tmp / f"forge-{os.getuid()}"
        sub.mkdir(parents=True, mode=0o700)
        os.chmod(sub, modo)  # depois do mkdir, por causa do umask
        return dict(self.env_recuo(), TMPDIR=str(tmp)), sub

    def test_subpasta_gravavel_por_grupo_ou_outros_e_recusada(self):  # TRAVA-MODO-SUBPASTA, C-1
        self.suite(SUITE_RAPIDA)
        for modo in (0o777, 0o770, 0o702, 0o1777):
            with self.subTest(modo=oct(modo)):
                env, sub = self.recuo_com_subpasta(oct(modo), modo)
                codigo, _, erro = self.roda(env=env)
                self.assertEqual(codigo, 1, erro)
                self.assertIn("recusada", erro)
                self.assertFalse((self.repo / "rodou").exists())
                self.assertEqual(list(sub.iterdir()), [], "o hook escreveu na subpasta recusada")
                _, saida, erro = self.roda("--status", env=env)
                self.assertIn("recusada", erro)
                self.assertNotIn("nenhuma suíte", saida)

    def test_subpasta_sem_escrita_de_grupo_ou_outros_segue_aceita(self):  # contraprova de TRAVA-MODO-SUBPASTA
        self.suite(SUITE_RAPIDA)
        for modo in (0o700, 0o750, 0o755):
            with self.subTest(modo=oct(modo)):
                env, _ = self.recuo_com_subpasta(oct(modo), modo)
                codigo, _, erro = self.roda(env=env)
                self.assertEqual(codigo, 0, erro)
                self.assertTrue((self.repo / "rodou").exists())
                (self.repo / "rodou").unlink()

    def test_conferencia_do_modo_que_falha_recusa(self):  # C-2: erro ao ler o modo é recusa, nunca aceite
        self.suite(SUITE_RAPIDA)
        falso = Path(self._tmp.name) / "falso"
        falso.mkdir()
        (falso / "find").write_text("#!/bin/sh\nexit 1\n")
        (falso / "find").chmod(0o755)
        env, _ = self.recuo_com_subpasta("find-falso", 0o700)
        env["PATH"] = f"{falso}:{env['PATH']}"
        codigo, _, erro = self.roda(env=env)
        self.assertEqual(codigo, 1, erro)
        self.assertIn("recusada", erro)
        self.assertFalse((self.repo / "rodou").exists())

    # SUITE-FILA-JUSTA: ordem de chegada pela fila de vezes ao lado da trava.
    def fila(self):
        return self.run_dir / f"forge-suite-{os.getuid()}.fila"

    def vezes(self):
        return sorted(p.name for p in self.fila().iterdir() if not p.name.startswith(".")) if self.fila().is_dir() else []

    def segura_vez(self, nome="0000000000000000001-1"):
        """Uma espera anterior viva: a vez presa por um processo externo."""
        self.fila().mkdir(mode=0o700, exist_ok=True)
        vez = self.fila() / nome
        vez.write_text("")
        p = subprocess.Popen([sys.executable, "-I", "-c", SEGURA_TRAVA, str(vez)], stdout=subprocess.PIPE, text=True)
        self.filhos.append(p)
        self.assertEqual(p.stdout.readline().strip(), "pronto")
        return p

    def test_espera_anterior_viva_tem_a_vez_mesmo_com_a_trava_livre(self):
        self.suite(SUITE_RAPIDA)
        self.segura_vez()
        codigo, _, erro = self.roda(FORGE_TRAVA_ESPERA="1")
        self.assertEqual(codigo, 1, erro)
        self.assertIn("esperando a vez", erro)
        self.assertIn("a vez não chegou", erro)
        self.assertFalse((self.repo / "rodou").exists(), "passou na frente de quem chegou antes")
        self.assertEqual(self.vezes(), ["0000000000000000001-1"], "a vez de quem desistiu ficou na fila")

    def test_vez_de_processo_morto_e_descartada(self):
        self.suite(SUITE_RAPIDA)
        self.fila().mkdir(mode=0o700)
        (self.fila() / "0000000000000000001-1").write_text("")
        codigo, _, erro = self.roda(FORGE_TRAVA_ESPERA="5")
        self.assertEqual(codigo, 0, erro)
        self.assertTrue((self.repo / "rodou").exists())
        self.assertEqual(self.vezes(), [])

    def test_quem_chega_antes_roda_antes(self):
        self.suite(SUITE_ORDEM)
        dono = self.segura_trava()
        b = self.hook(QUEM="B")
        self.filhos.append(b)
        self.assertTrue(self.espera_ate(lambda: len(self.vezes()) == 1), "B não entrou na fila")
        c = self.hook(QUEM="C")
        self.filhos.append(c)
        self.assertTrue(self.espera_ate(lambda: len(self.vezes()) == 2), "C não entrou na fila")
        _, saida, _ = self.roda("--status")
        self.assertIn("2 na fila", saida)
        dono.kill()
        dono.wait()
        self.assertEqual(b.wait(timeout=60), 0)
        self.assertEqual(c.wait(timeout=60), 0)
        self.assertEqual((self.repo / "ordem").read_text().split(), ["B", "C"])
        self.assertEqual(self.vezes(), [])

    def test_fila_que_e_link_espera_so_pela_trava(self):
        self.suite(SUITE_RAPIDA)
        alvo = self.run_dir / "alvo"
        alvo.mkdir()
        self.fila().symlink_to(alvo)
        codigo, _, erro = self.roda()
        self.assertEqual(codigo, 0, erro)
        self.assertIn("espera sem a ordem de chegada", erro)
        self.assertEqual(list(alvo.iterdir()), [])
        self.assertTrue((self.repo / "rodou").exists())

    def test_push_sem_refs_a_enviar_nao_roda_a_suite(self):  # PREPUSH-JA-NO-REMOTO (decisão do dono, 2026-10-21 14:12)
        """A branch já igual à remota: o git chama o hook sem nenhuma linha no stdin; não há o que testar nem a trava a pegar."""
        self.suite(SUITE_RAPIDA)
        codigo, _, erro = self.roda("origin", "u", entrada="")
        self.assertEqual(codigo, 0, erro)
        self.assertIn("nada a enviar", erro)
        self.assertFalse((self.repo / "rodou").exists(), "a suíte rodou sem ref a enviar")
        self.assertEqual(list(self.run_dir.iterdir()), [], "sem ref a enviar, o hook não pega trava nem entra na fila")

    def test_push_que_so_apaga_nao_roda_a_suite(self):  # PREPUSH-DELETE (decisão do dono, 2026-10-23: opção A)
        """Só remoções (a limpeza pós-merge do R-FLUXO): sai sem suíte, sem trava e sem fila; uma passa, duas recusam (PREPUSH-REFS)."""
        self.suite(SUITE_RAPIDA)
        um = self.refs("melhoria/x", local="0" * 40, remoto="1" * 40)
        dois = um + self.refs("fix/y", local="0" * 40, remoto="2" * 40)
        for nome, entrada in (("uma", um), ("duas", dois)):
            with self.subTest(nome):
                codigo, _, erro = self.roda("origin", "u", entrada=entrada)
                recusa = nome == "duas"  # PREPUSH-REFS: uma remoção por envio
                self.assertEqual(codigo, int(recusa), erro)
                self.assertIn("mais de uma remoção" if recusa else "só remove", erro)
                self.assertFalse((self.repo / "rodou").exists(), "a suíte rodou em push que só apaga")
                self.assertEqual(list(self.run_dir.iterdir()), [], "push que só apaga não pega trava nem entra na fila")

    def test_push_que_so_apaga_nao_espera_a_trava_de_outra_suite(self):
        self.suite(SUITE_RAPIDA)
        self.segura_trava()
        codigo, _, erro = self.roda("origin", "u", FORGE_TRAVA_ESPERA="1",
                                    entrada=self.refs("melhoria/x", local="0" * 40, remoto="1" * 40))
        self.assertEqual(codigo, 0, erro)
        self.assertNotIn("esperando a vez", erro)

    def test_apagar_main_homolog_ou_develop_segue_barrado(self):
        self.suite(SUITE_RAPIDA)
        for destino in ("main", "homolog", "develop"):
            with self.subTest(destino):
                codigo, _, erro = self.roda("origin", "u", entrada=self.refs(destino, local="0" * 40, remoto="1" * 40))
                self.assertEqual(codigo, 1)
                self.assertIn(f"envio direto para {destino} bloqueado", erro)
                self.assertFalse((self.repo / "rodou").exists())

    def test_remocao_de_branch_comum_com_develop_junto_segue_barrada(self):
        self.suite(SUITE_RAPIDA)
        entrada = self.refs("melhoria/x", local="0" * 40, remoto="1" * 40) + self.refs("develop", local="0" * 40, remoto="1" * 40)
        codigo, _, erro = self.roda("origin", "u", entrada=entrada)
        self.assertEqual(codigo, 1)
        self.assertIn("envio direto para develop bloqueado", erro)

    def test_push_misto_remocao_mais_envio_roda_a_suite(self):
        """Basta uma ref que envia código: a suíte roda como hoje, também quando a remoção vem antes."""
        self.suite(SUITE_RAPIDA)
        remocao = self.refs("melhoria/x", local="0" * 40, remoto="1" * 40)
        envio = self.refs("melhoria/y")
        for nome, entrada in (("remocao-primeiro", remocao + envio), ("envio-primeiro", envio + remocao)):
            with self.subTest(nome):
                codigo, _, erro = self.roda("origin", "u", entrada=entrada)
                self.assertEqual(codigo, 0, erro)
                self.assertTrue((self.repo / "rodou").exists(), "o push misto deixou de rodar a suíte")
                (self.repo / "rodou").unlink()

    def test_ref_para_a_develop_segue_barrada(self):
        """Pular a suíte sem refs não afrouxa o bloqueio: uma ref para a develop barra como sempre."""
        self.suite(SUITE_RAPIDA)
        codigo, _, erro = self.roda("origin", "u", entrada=self.refs("develop"))
        self.assertEqual(codigo, 1)
        self.assertIn("envio direto para develop bloqueado", erro)

    def test_modo_suite_usa_a_trava_e_nao_le_refs(self):
        self.suite(SUITE_RAPIDA)
        codigo, _, erro = self.roda("--suite", entrada=self.refs("develop"))
        self.assertEqual(codigo, 0, erro)  # não lê o stdin: nenhuma ref, nada a barrar
        self.assertTrue((self.repo / "rodou").exists())
        self.assertFalse((self.run_dir / f"forge-suite-{os.getuid()}.verde").exists(), "o modo --suite anotou prova")
        (self.repo / "rodou").unlink()
        self.segura_trava()
        codigo, _, erro = self.roda("--suite", FORGE_TRAVA_ESPERA="1")
        self.assertEqual(codigo, 1)
        self.assertIn("a vez não chegou", erro)
        self.assertFalse((self.repo / "rodou").exists())
        self.suite(SUITE_FALHA)
        codigo, _, _ = self.roda("--suite", FORGE_TRAVA_ESPERA="1")
        self.assertEqual(codigo, 1)

    def test_remoto_chamado_suite_segue_o_caminho_normal(self):
        self.suite(SUITE_RAPIDA)
        codigo, _, erro = self.roda("--suite", "/url", entrada=self.refs("develop"))
        self.assertEqual(codigo, 1)
        self.assertIn("envio direto para develop bloqueado", erro)
        self.assertFalse((self.repo / "rodou").exists())

    def test_parar_o_hook_para_so_a_propria_suite(self):  # PREPUSH-PKILL-ALHEIO, AB-6, AB-12
        self.suite(SUITE_COM_PID)
        pid_arquivo = self.repo / "suite-pid"
        primeira = self.hook()
        self.filhos.append(primeira)
        self.assertTrue(self.espera_ate(pid_arquivo.exists), "a primeira suíte não começou")
        suite_da_primeira = int(pid_arquivo.read_text())
        segunda = self.hook()
        self.filhos.append(segunda)
        self.assertTrue(self.espera_ate(lambda: len(self.vezes()) == 1), "a segunda não entrou na fila")
        primeira.send_signal(signal.SIGTERM)  # o "kill <pid>" que o hook imprime
        self.assertEqual(primeira.wait(timeout=30), 1)
        erro = primeira.stderr.read()
        self.assertIn(f"para parar só esta execução: kill {primeira.pid}", erro)
        self.assertIn("nunca pkill", erro)
        self.assertIn("suíte interrompida", erro)
        with self.assertRaises(ProcessLookupError):  # a suíte da primeira morreu antes de a trava soltar
            os.kill(suite_da_primeira, 0)
        # a segunda segue: pega a vez e roda a própria suíte até o fim
        self.assertTrue(self.espera_ate(lambda: pid_arquivo.read_text() != str(suite_da_primeira), 30),
                        "a segunda não rodou depois da parada da primeira")
        self.assertIsNone(segunda.poll(), "parar a primeira derrubou a segunda")
        (self.repo / "liberar").write_text("")
        self.assertEqual(segunda.wait(timeout=60), 0)
        self.assertFalse((self.run_dir / f"forge-suite-{os.getuid()}.verde").exists())

    def test_descritor_da_trava_nao_vaza_para_a_suite(self):
        self.suite(SUITE_VE_DESCRITOR)
        codigo, _, erro = self.roda()
        self.assertEqual(codigo, 0, erro)
        self.assertEqual((self.repo / "fd9").read_text(), "False")

    def test_texto_da_trava_sai_limitado_e_sem_controle(self):  # C-14, T-C4h
        self.suite(SUITE_LENTA)
        primeira = self.hook()
        self.filhos.append(primeira)
        self.assertTrue(self.espera_ate(lambda: self.roda("--status")[0] == 0))
        # o segundo campo (o pid lido pela fila) também traz controle e não tem fim
        self.trava.write_bytes(b"\x1b]0;x\x07 \x1b[2J" + b"A" * (1 << 20))
        _, saida, _ = self.roda("--status")
        self.assertNotIn("\x1b", saida)
        self.assertNotIn("\x07", saida)
        self.assertLessEqual(len(saida), 200 + 120, "o texto da trava saiu sem limite")
        _, _, erro = self.roda(FORGE_TRAVA_ESPERA="1")
        self.assertIn("esperando a vez", erro)
        erro = AVISO_DE_LOCALE.sub("", erro)  # mede o texto do hook, não o caminho da cópia
        self.assertNotIn("\x1b", erro)
        self.assertLessEqual(len(erro), 200 + 400, "o texto da trava saiu sem limite na fila")
        (self.repo / "liberar").write_text("")
        self.assertEqual(primeira.wait(timeout=60), 0)

    def comum(self):
        pasta = self.home / ".forge-contrib"
        pasta.mkdir(exist_ok=True)
        return pasta

    def lado(self, nome, escrita=True, home=None):
        xdg, tmp = Path(self._tmp.name) / f"xdg-{nome}", Path(self._tmp.name) / f"tmp-{nome}"
        xdg.mkdir()
        tmp.mkdir()
        if not escrita:
            xdg.chmod(0o555)
            self.addCleanup(xdg.chmod, 0o755)
        return dict(self.env, XDG_RUNTIME_DIR=str(xdg), TMPDIR=str(tmp), HOME=str(home or self.home)), xdg, tmp

    def test_dentro_e_fora_do_sandbox_usam_a_mesma_trava(self):  # C-9, T-C4a
        if os.geteuid() == 0:
            self.skipTest("root escreve em pasta sem permissão")
        self.suite(SUITE_LENTA)
        comum = self.comum()
        a, _, _ = self.lado("a")
        b, _, _ = self.lado("b", escrita=False)
        self.assertEqual(self.roda("--status", env=b)[0], 1)
        primeira = self.hook(env=a)
        self.filhos.append(primeira)
        self.assertTrue(self.espera_ate(lambda: self.roda("--status", env=b)[0] == 0), "o outro lado não viu a suíte")
        self.assertTrue((comum / f"forge-{os.getuid()}" / f"forge-suite-{os.getuid()}.lock").exists())
        codigo, _, erro = self.roda(env=b, FORGE_TRAVA_ESPERA="1")
        self.assertEqual(codigo, 1)
        self.assertIn("a vez não chegou", erro)
        (self.repo / "liberar").write_text("")
        self.assertEqual(primeira.wait(timeout=60), 0)

    def test_pasta_comum_presente_e_recusada_nao_recua(self):  # C-9, C-10, T-C4b, T-C4c
        self.suite(SUITE_RAPIDA)

        def sub_link(comum):
            (comum.parent / "alvo").mkdir()
            (comum / f"forge-{os.getuid()}").symlink_to(comum.parent / "alvo")

        def sub_arquivo(comum):
            (comum / f"forge-{os.getuid()}").write_text("ocupado")

        def comum_sem_escrita(comum):
            comum.chmod(0o555)
            self.addCleanup(comum.chmod, 0o755)

        def comum_arquivo(comum):
            comum.rmdir()
            comum.write_text("arquivo")

        def comum_link_pendente(comum):
            comum.rmdir()
            comum.symlink_to(comum.parent / "inexistente")

        for nome, prepara in (("subpasta link", sub_link), ("subpasta arquivo", sub_arquivo),
                              ("comum sem escrita", comum_sem_escrita), ("comum arquivo", comum_arquivo), ("comum link pendente", comum_link_pendente)):
            with self.subTest(nome):
                if nome == "comum sem escrita" and os.geteuid() == 0:
                    self.skipTest("root escreve em pasta sem permissão")
                home = Path(self._tmp.name) / f"home-{nome.replace(' ', '-')}"
                comum = home / ".forge-contrib"
                comum.mkdir(parents=True)
                lado, xdg, tmp = self.lado(nome.replace(" ", "-"), home=home)
                prepara(comum)
                for args in ((), ("--suite",)):
                    codigo, _, erro = self.roda(*args, env=lado)
                    self.assertEqual(codigo, 1, erro)
                    self.assertFalse((self.repo / "rodou").exists(), "a suíte rodou sem a trava comum")
                    self.assertEqual(list(xdg.iterdir()) + list(tmp.iterdir()), [], "recuou para outra pasta")
                codigo, saida, _ = self.roda("--status", env=lado)
                self.assertIn(codigo, (1, 2), saida)  # o 2 exato é do item PRE-PUSH-STATUS-RC (C2); o par com a subpasta frouxa, do C1
                self.assertNotIn("nenhuma suíte", saida)

    def test_status_com_pasta_comum_e_sem_subpasta_nao_cria_nada(self):  # C-11, T-C4e
        comum = self.comum()
        lado, xdg, tmp = self.lado("a")
        codigo, saida, _ = self.roda("--status", env=lado)
        self.assertEqual((codigo, saida.strip()), (1, "nenhuma suíte do Forge rodando"))
        self.assertEqual(list(comum.iterdir()) + list(xdg.iterdir()) + list(tmp.iterdir()), [])

    def test_prova_de_um_lado_nao_dispensa_a_suite_no_outro(self):  # Q-S1 = B, C-12, T-C4g
        self.comum()
        a, _, _ = self.lado("a")
        b, _, _ = self.lado("b")
        (self.repo / ".gitignore").write_text("rodou\n__pycache__/\n")
        self.suite(SUITE_RAPIDA)
        def git(*args):
            return subprocess.run(["git", "-c", "user.email=t@example.com", "-c", "user.name=t", *args], cwd=self.repo,
                                  env=AMBIENTE, check=True, capture_output=True, text=True).stdout.strip()

        git("add", "-A")
        git("commit", "-q", "-m", "codigo")
        codigo_sha = git("rev-parse", "HEAD")
        codigo, _, erro = self.roda("origin", "u", entrada=self.refs("melhoria/x", local=codigo_sha), env=a)
        self.assertEqual(codigo, 0, erro)
        self.assertTrue(list(Path(a["XDG_RUNTIME_DIR"]).glob("*.verde")), "o lado A não anotou a prova")
        (self.repo / "rodou").unlink()
        (self.repo / "docs" / "reviews").mkdir(parents=True)
        (self.repo / "docs" / "reviews" / "p.md").write_text("parecer\n")
        git("add", "-A")
        git("commit", "-q", "-m", "parecer")
        parecer_sha = git("rev-parse", "HEAD")
        entrada = self.refs("melhoria/x", local=parecer_sha, remoto=codigo_sha)
        codigo, _, erro = self.roda("origin", "u", entrada=entrada, env=b)
        self.assertEqual(codigo, 0, erro)
        self.assertTrue((self.repo / "rodou").exists(), "o lado B aceitou a prova do lado A e pulou a suíte")


    # PREPUSH-RELOGIO (versao-075, PP-1): entrou, vez e fim no stderr; a duração da suíte que rodou até o fim em .duracoes.
    HORA = r"\d\d:\d\d:\d\d"

    def duracoes(self):
        return self.trava.with_suffix(".duracoes")

    def git(self, *args):
        return subprocess.run(["git", "-c", "user.email=t@example.com", "-c", "user.name=t", *args], cwd=self.repo,
                              env=AMBIENTE, check=True, capture_output=True, text=True).stdout.strip()

    def test_relogio_imprime_entrou_vez_e_fim_e_grava_a_duracao_depois_da_suite(self):
        self.suite(SUITE_VE_DURACOES)
        codigo, _, erro = self.roda(DURACOES=str(self.duracoes()))
        self.assertEqual(codigo, 0, erro)
        self.assertRegex(erro, rf"(?m)^pre-push: entrou {self.HORA}$")
        self.assertRegex(erro, rf"(?m)^pre-push: vez {self.HORA}$")
        self.assertRegex(erro, rf"(?m)^pre-push: fim {self.HORA} rc 0 completa \d+s$")
        # F8 (0.43.3): a linha de duração no log do envio, que o `forge-check metricas --log-prepush` lê
        self.assertRegex(erro, r"(?m)^pre-push: duracao inicio=\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ fim=\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ plano=completa rc=0$")
        self.assertEqual((self.repo / "duracoes-durante").read_text(), "False", "a duração foi gravada antes da suíte")
        self.assertRegex(self.duracoes().read_text(), r"\A\d+ completa\n\Z")
        self.assertEqual(self.duracoes().stat().st_mode & 0o077, 0)
        self.suite(SUITE_FALHA)
        codigo, _, erro = self.roda()
        self.assertEqual(codigo, 1)
        self.assertRegex(erro, rf"(?m)^pre-push: fim {self.HORA} rc 1 completa \d+s$")
        self.assertRegex(erro, r"(?m)^pre-push: duracao inicio=\S+ fim=\S+ plano=completa rc=1$")
        self.assertEqual(len(self.duracoes().read_text().splitlines()), 2, "a suíte vermelha que rodou até o fim também conta")

    def test_duracoes_guarda_as_ultimas_50_linhas(self):
        self.suite(SUITE_RAPIDA)
        self.duracoes().write_text("".join(f"{n} completa\n" for n in range(1000, 1060)))
        codigo, _, erro = self.roda()
        self.assertEqual(codigo, 0, erro)
        linhas = self.duracoes().read_text().splitlines()
        self.assertEqual(len(linhas), 50)
        self.assertEqual(linhas[0], "1011 completa")
        self.assertRegex(linhas[-1], r"^\d+ completa$")

    def test_duracoes_que_e_link_nao_e_seguido(self):  # PP-1/C-1
        self.suite(SUITE_RAPIDA)
        alvo = Path(self._tmp.name) / "alvo"
        alvo.write_text("intacto\n")
        self.duracoes().symlink_to(alvo)
        codigo, _, erro = self.roda()
        self.assertEqual(codigo, 0, erro)
        self.assertEqual(alvo.read_text(), "intacto\n")
        self.assertTrue(self.duracoes().is_symlink(), "o link foi trocado ou seguido")
        self.assertEqual(list(self.run_dir.glob("*.duracoes.*")), [])

    def test_duracoes_de_outro_dono_nao_e_tocado(self):  # PP-1/C-1
        if os.getuid() != 0:
            self.skipTest("trocar o dono do arquivo pede root")
        exigir(self, "chown")
        self.suite(SUITE_RAPIDA)
        self.duracoes().write_text("7 completa\n")
        os.chown(self.duracoes(), 12345, 12345)
        codigo, _, erro = self.roda()
        self.assertEqual(codigo, 0, erro)
        self.assertEqual(self.duracoes().read_text(), "7 completa\n")

    def test_duracoes_que_nao_da_para_trocar_nao_deixa_temporario(self):
        self.suite(SUITE_RAPIDA)
        self.duracoes().mkdir()
        codigo, _, erro = self.roda()
        self.assertEqual(codigo, 0, erro)
        self.assertEqual(list(self.duracoes().iterdir()), [])
        self.assertEqual(list(self.run_dir.glob("*.duracoes.*")), [])

    def test_envio_curto_imprime_fim_e_nao_grava_duracao(self):
        (self.repo / ".gitignore").write_text("rodou\n__pycache__/\n")
        self.suite(SUITE_RAPIDA)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "codigo")
        codigo_sha = self.git("rev-parse", "HEAD")
        self.trava.with_suffix(".verde").write_text(self.git("rev-parse", "HEAD^{tree}") + "\n")
        (self.repo / "docs" / "reviews").mkdir(parents=True)
        (self.repo / "docs" / "reviews" / "p.md").write_text("parecer\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "parecer")
        entrada = self.refs("melhoria/x", local=self.git("rev-parse", "HEAD"), remoto=codigo_sha)
        _, _, erro = self.roda(entrada=entrada)
        self.assertIn("só acrescenta pareceres", erro)
        self.assertNotIn("pre-push: entrou", erro)
        self.assertRegex(erro, rf"(?m)^pre-push: fim {self.HORA} rc \d+ curta \d+s$")
        self.assertFalse(self.duracoes().exists(), "o envio curto gravou duração")

    def test_envio_dirigido_imprime_fim_e_grava_dirigida(self):  # PP-1, A1 do QA g1
        ferramenta = self.repo / "bin" / "forge-testes"
        ferramenta.parent.mkdir()
        ferramenta.write_text("import sys\nif '--listar' in sys.argv:\n    print('forge-testes: dirigido (1)')\n")
        (self.repo / ".gitignore").write_text("__pycache__/\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "base")
        self.git("update-ref", "refs/remotes/origin/develop", self.git("rev-parse", "HEAD"))
        (self.repo / "a.txt").write_text("a\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "item")
        codigo, _, erro = self.roda(entrada=self.refs("melhoria/x", local=self.git("rev-parse", "HEAD")))
        self.assertEqual(codigo, 0, erro)
        self.assertIn("rodando só os testes afetados", erro)
        self.assertRegex(erro, rf"(?m)^pre-push: fim {self.HORA} rc 0 dirigida \d+s$")
        self.assertRegex(self.duracoes().read_text(), r"\A\d+ dirigida\n\Z")

    # PREPUSH-PROVA-ARVORE (versao-075, PP-4a, PP-4/C-1): com uma ref, a prova só anota a árvore do commit enviado.
    def commit_limpo(self, nome):
        (self.repo / ".gitignore").write_text("rodou\n__pycache__/\n")
        (self.repo / nome).write_text(nome + "\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", nome)
        return self.git("rev-parse", "HEAD")

    def test_head_trocado_na_espera_nao_anota_a_prova(self):
        self.suite(SUITE_RAPIDA)
        enviado = self.commit_limpo("codigo")
        dono = self.segura_trava()
        p = self.hook("origin", "u", entrada=self.refs("melhoria/x", local=enviado))
        self.filhos.append(p)
        self.assertTrue(self.espera_ate(lambda: len(self.vezes()) == 1), "o hook não entrou na fila")
        self.commit_limpo("senha-a-frente")  # quem estava à frente fez commit nesta worktree durante a espera
        dono.kill()
        dono.wait()
        self.assertEqual(p.wait(timeout=60), 0)
        self.assertTrue((self.repo / "rodou").exists(), "a suíte não rodou")
        verde = self.trava.with_suffix(".verde")
        self.assertFalse(verde.exists() and verde.read_text().strip(), "anotou a árvore de um commit que não foi enviado")
        codigo, _, erro = self.roda("origin", "u", entrada=self.refs("melhoria/x", local=self.git("rev-parse", "HEAD")))
        self.assertEqual(codigo, 0, erro)
        self.assertEqual(verde.read_text().split(), [self.git("rev-parse", "HEAD^{tree}")], "o envio do checkout não anotou")

    def test_mais_de_uma_ref_segue_a_regra_de_antes(self):
        self.suite(SUITE_RAPIDA)
        antigo = self.commit_limpo("antigo")
        atual = self.commit_limpo("atual")
        entrada = self.refs("melhoria/a", local=atual) + f"refs/tags/b {antigo} refs/tags/b {'0' * 40}\n"  # PREPUSH-REFS: tag
        codigo, _, erro = self.roda("origin", "u", entrada=entrada)
        self.assertEqual(codigo, 0, erro)
        verde = self.trava.with_suffix(".verde")
        self.assertTrue(verde.exists(), "com mais de uma ref, a prova da árvore do HEAD deixou de ser anotada")
        self.assertEqual(verde.read_text().split(), [self.git("rev-parse", "HEAD^{tree}")])


class TodoTesteDoHookUsaHomeTemporario(unittest.TestCase):
    def test_todo_modulo_que_executa_o_hook_define_home(self):  # C-13, T-C4f
        import re
        executam = [p for p in sorted((RAIZ / "tests").glob("test_*.py"))
                    if re.search(r"\[str\((?:HOOK|hook)\)", p.read_text(encoding="utf-8"))]
        self.assertGreaterEqual(len(executam), 5, [p.name for p in executam])
        for p in executam:
            with self.subTest(p.name):
                self.assertRegex(p.read_text(encoding="utf-8"), r"\bHOME\s*=\s*str\(", f"{p.name} roda o hook sem HOME temporário")


class ModeloFalhaFechada(unittest.TestCase):
    """E14.595 PREPUSH-MODELO-FALHA-ABERTA: sem dirname o pre-push do modelo não pode soltar o envio sem a checagem do projeto."""
    MODELO = RAIZ / "templates" / "projeto" / ".githooks" / "pre-push"
    ANTIGA = 'local_hook="$(dirname "$0")/pre-push.local"'
    PROPOSTA = RAIZ / "docs" / "devops" / "prepush-falha-fechada.md"

    def modelo_corrigido(self):
        """O modelo como o dono o terá: se a linha antiga ainda existe, aplica o diff da proposta numa cópia."""
        texto = self.MODELO.read_text(encoding="utf-8")
        if self.ANTIGA not in texto:
            return texto
        achou = re.search(r"```diff\n(.*?)```", self.PROPOSTA.read_text(encoding="utf-8"), re.S)
        self.assertIsNotNone(achou, "a proposta precisa trazer o bloco diff")
        with tempfile.TemporaryDirectory() as t:
            pasta = Path(t)
            alvo = pasta / "templates" / "projeto" / ".githooks"
            alvo.mkdir(parents=True)
            (alvo / "pre-push").write_text(texto, encoding="utf-8")
            (pasta / "p.diff").write_text(achou.group(1), encoding="utf-8")
            r = subprocess.run(["git", "apply", str(pasta / "p.diff")], cwd=pasta, env=AMBIENTE, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            return (alvo / "pre-push").read_text(encoding="utf-8")

    def envia(self, texto_do_hook):
        """Roda o gancho numa cópia com dirname quebrado e um pre-push.local que barra; devolve (rc, saída)."""
        with tempfile.TemporaryDirectory() as t:
            raiz, fake, fora = Path(t) / "repo", Path(t) / "bin", Path(t) / "casa"
            for p in (raiz, fake, fora):
                p.mkdir()
            amb = dict(AMBIENTE, HOME=str(fora), XDG_RUNTIME_DIR=str(fora), TMPDIR=str(fora), PATH=f"{fake}:{AMBIENTE['PATH']}",
                       GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
            (fake / "dirname").write_text("#!/bin/sh\nexit 127\n")
            (fake / "dirname").chmod(0o755)

            def git(*args):
                return subprocess.run(["git", *args], cwd=raiz, env=sem_manutencao(amb), capture_output=True, text=True, check=True).stdout.strip()
            git("init", "-q", "-b", "base")
            (raiz / "a.py").write_text("x = 1\n")
            git("add", "-A")
            git("commit", "-q", "-m", "base")
            base = git("rev-parse", "HEAD")
            (raiz / "a.py").write_text("x = 2\n")
            git("commit", "-q", "-am", "muda")
            novo = git("rev-parse", "HEAD")
            ganchos = raiz / ".githooks"
            ganchos.mkdir()
            (ganchos / "pre-push").write_text(texto_do_hook, encoding="utf-8")
            (ganchos / "pre-push.local").write_text("#!/bin/sh\necho local-rodou >&2\nexit 1\n")
            for nome in ("pre-push", "pre-push.local"):
                (ganchos / nome).chmod(0o755)
            r = subprocess.run([str(ganchos / "pre-push"), "origin", "x"], input=f"refs/heads/f {novo} refs/heads/f {base}\n",
                               cwd=raiz, env=amb, capture_output=True, text=True, start_new_session=True)
            return r.returncode, r.stdout + r.stderr

    def test_sem_dirname_o_envio_roda_a_checagem_do_projeto_e_e_barrado(self):
        rc, saida = self.envia(self.modelo_corrigido())
        self.assertIn("local-rodou", saida)
        self.assertEqual(rc, 1, saida)

    def test_mutantes_da_guarda(self):
        """Cada guarda tocada, quebrada na cópia corrigida, faz a falha aberta voltar."""
        bom = self.modelo_corrigido()
        nova = 'case "$0" in */*) hook_dir="${0%/*}" ;; *) hook_dir="." ;; esac\nlocal_hook="${hook_dir}/pre-push.local"'
        mutantes = {
            "volta ao dirname": (nova, self.ANTIGA),
            "pasta com barra no caminho vira vazia": ('hook_dir="${0%/*}"', 'hook_dir=""'),
        }
        for nome, (de, para) in mutantes.items():
            with self.subTest(nome):
                self.assertIn(de, bom)
                rc, saida = self.envia(bom.replace(de, para))
                self.assertFalse(rc == 1 and "local-rodou" in saida, nome)


if __name__ == "__main__":
    unittest.main()
