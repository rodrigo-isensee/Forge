"""O7-SEMAFORO-PESADO (PR4): o envio que roda teste pede a vez ao semáforo do hook `pesado` (hooks/pesado.py, que espera e
nunca falha) antes da rodada pesada; o que não roda nada pesado não pede.

Cada teste roda o hook de verdade num repositório descartável com um `hooks/pesado.py` de brinquedo que grava o evento que
recebeu em `semaforo.json`; o teste de brinquedo diz se o semáforo veio antes dele. Classe do defeito: a rodada pesada do
envio sem fila, ou o semáforo que barra o envio. Variantes: dirigido (pede, antes do teste), nada a rodar (não pede), só
parecer (não pede), semáforo que falha ou ausente (o envio segue), semáforo que é link simbólico (não roda), pasta da máquina
não gravável como no sandbox (pula sem erro), semáforo que passa do teto (é encerrado e o envio segue) e hook parado (encerra
o semáforo).

SEMAFORO-ESPERA-NAO-INTEIRA-ORFAO (v049 E1.645): FORGE_SEMAFORO_ESPERA_S que não é inteiro de 1 a 999999 (1.5, `$( )` em
índice, número que estoura a conta, valor com espaço, negativo) cai no padrão de 300 s com aviso, sem erro de conta e sem
deixar o semáforo órfão.

SEMAFORO-TETO-PID-VAZIO (v049 E1.3663): o semáforo de mentira grava o pid inteiro antes de poder ser morto. O TERM nasce preso
no hook do `roda` (o semáforo o herda, e vale desde antes de o Python subir) e só é solto depois da troca de nome.
"""
import json
import os
import signal
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_pre_push_parecer_curto as curto  # noqa: E402
from ambiente_git import sem_manutencao  # noqa: E402
from apoio_copia_forge_check import copiar_forge_check  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
HOOK = RAIZ / ".githooks" / "pre-push"
AMBIENTE = sem_manutencao(curto.AMBIENTE)
ZERO = curto.ZERO
SEMAFORO = "import pathlib, sys\npathlib.Path('semaforo.json').write_text(sys.stdin.read())\nsys.exit({})\n"
ORDEM = ("import unittest, pathlib\nclass T(unittest.TestCase):\n    def test_a(self):\n"
         "        pathlib.Path('rodou-ordem').write_text('antes' if pathlib.Path('semaforo.json').exists() else 'depois')\n")
# A quebra de linha fecha o pid: sem ela, a leitura foi pela metade. `pausa` abre a janela da corrida no meio da gravação.
GRAVA_PID = ("import os, pathlib, signal, time\nwith open('semaforo.pid.novo', 'w') as a:\n    a.write(str(os.getpid()))\n"
             "    a.flush()\n    time.sleep({pausa})\n    a.write('\\n')\nos.replace('semaforo.pid.novo', 'semaforo.pid')\n"
             "signal.pthread_sigmask(signal.SIG_UNBLOCK, [signal.SIGTERM])\n")


def prende_o_term():
    signal.pthread_sigmask(signal.SIG_BLOCK, [signal.SIGTERM])


class PrePushSemaforo(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        base = Path(self._tmp.name)
        self.run_dir = base / "run"
        self.run_dir.mkdir()
        self.repo = base / "repo"
        (self.repo / "tests").mkdir(parents=True)
        (self.repo / "bin").mkdir()
        for nome in ("forge-testes", "forge_apoio_testes.py", "forge_semaforo.py"):
            shutil.copy(RAIZ / "bin" / nome, self.repo / "bin" / nome)
        copiar_forge_check(self.repo / "bin")
        self.git("init", "-q", "-b", "melhoria/x")
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "t")
        self.env = dict(AMBIENTE, XDG_RUNTIME_DIR=str(self.run_dir), HOME=str(base / "home"), FORGE_TRAVA_ESPERA="20",
                        FORGE_MAQUINA=str(base / "maquina"))
        (self.repo / ".gitignore").write_text("rodou-*\nsemaforo.json\n__pycache__/\n/.forge\n")
        self.base = self.commit("base", tests__test_sugerir_py=ORDEM, tests__test_forge_py=curto.FORGE,
                                bin__forge_sugerir="x = 1\n", hooks__pesado_py=SEMAFORO.format(0))
        self.git("update-ref", "refs/remotes/origin/develop", self.base)

    def git(self, *args):
        r = subprocess.run(["git", *args], cwd=self.repo, env=AMBIENTE, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def commit(self, msg, **arquivos):
        for nome, texto in arquivos.items():
            alvo = self.repo / nome.replace("_py", ".py").replace("__", "/").replace("forge_sugerir", "forge-sugerir")
            alvo.parent.mkdir(parents=True, exist_ok=True)
            alvo.write_text(texto)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", msg)
        return self.git("rev-parse", "HEAD")

    def roda(self, remoto=ZERO):
        for p in (*self.repo.glob("rodou-*"), self.repo / "semaforo.json"):
            p.unlink(missing_ok=True)
        sha = self.git("rev-parse", "HEAD")
        r = subprocess.run([str(HOOK), "origin", "u"], cwd=self.repo, env=self.env, capture_output=True, text=True,
                           timeout=120, preexec_fn=prende_o_term,
                           input=f"refs/heads/x {sha} refs/heads/melhoria/x {remoto}\n")
        return r.returncode, r.stderr

    def evento(self):
        arquivo = self.repo / "semaforo.json"
        return json.loads(arquivo.read_text()) if arquivo.exists() else None

    def test_envio_dirigido_pede_a_vez_antes_do_teste(self):
        self.commit("toca a ferramenta", bin__forge_sugerir="x = 2\n")
        codigo, erro = self.roda()
        self.assertEqual(codigo, 0, erro)
        self.assertEqual((self.repo / "rodou-ordem").read_text(), "antes", "a vez vem antes da rodada pesada")
        evento = self.evento()
        self.assertEqual((evento["tool_name"], evento["hook_event_name"]), ("Bash", "PreToolUse"))
        self.assertEqual(evento["tool_input"]["command"], ".githooks/pre-push --suite")
        self.assertEqual(Path(evento["cwd"]).resolve(), self.repo.resolve())

    def test_nada_a_rodar_nao_pede_a_vez(self):
        self.commit("novo", novo_txt="x\n")
        codigo, erro = self.roda()
        self.assertEqual(codigo, 0, erro)
        self.assertIsNone(self.evento(), "sem rodada pesada não há vez a pedir")

    def test_so_parecer_nao_pede_a_vez(self):
        codigo_sha = self.commit("toca a ferramenta", bin__forge_sugerir="x = 2\n")
        self.assertEqual(self.roda()[0], 0)
        self.commit("parecer", docs__reviews__p_md="parecer\n")
        codigo, erro = self.roda(remoto=codigo_sha)
        self.assertEqual(codigo, 0, erro)
        self.assertIn("só acrescenta pareceres", erro)
        self.assertIsNone(self.evento())

    def test_semaforo_que_falha_nao_barra_o_envio(self):
        self.commit("semaforo falha", hooks__pesado_py=SEMAFORO.format(3), bin__forge_sugerir="x = 2\n")
        codigo, erro = self.roda()
        self.assertEqual(codigo, 0, erro)
        self.assertIsNotNone(self.evento())
        self.assertEqual((self.repo / "rodou-ordem").read_text(), "antes")

    def test_sem_o_semaforo_o_envio_segue(self):
        self.git("rm", "-q", "hooks/pesado.py")
        self.commit("sem semaforo", bin__forge_sugerir="x = 2\n")
        codigo, erro = self.roda()
        self.assertEqual(codigo, 0, erro)
        self.assertIn("rodando só os testes afetados", erro)
        self.assertIsNone(self.evento())

    def test_semaforo_link_simbolico_nao_roda(self):
        (self.repo / "bin" / "semaforo.py").write_text(SEMAFORO.format(0))  # o alvo do link grava o evento, se for chamado
        os.remove(self.repo / "hooks" / "pesado.py")
        os.symlink(self.repo / "bin" / "semaforo.py", self.repo / "hooks" / "pesado.py")
        self.commit("link", bin__forge_sugerir="x = 2\n")
        codigo, erro = self.roda()
        self.assertEqual(codigo, 0, erro)
        self.assertIsNone(self.evento())

    def test_pasta_da_maquina_nao_gravavel_pula_sem_erro(self):
        """No sandbox do Bash ~/.forge/maquina é só leitura: sem vez a pedir, o semáforo não roda e não suja o envio."""
        arquivo = Path(self._tmp.name) / "arquivo"
        arquivo.write_text("x")
        self.env["FORGE_MAQUINA"] = str(arquivo / "maquina")  # o mkdir falha (o pai é arquivo), como o ro, até para o root
        self.commit("toca a ferramenta", bin__forge_sugerir="x = 2\n")
        codigo, erro = self.roda()
        self.assertEqual(codigo, 0, erro)
        self.assertIsNone(self.evento(), "pasta não gravável: o semáforo não roda")
        self.assertEqual((self.repo / "rodou-ordem").read_text(), "depois")
        self.assertNotIn("semáforo", erro)
        self.assertNotIn("Error", erro)

    def pid_inteiro(self):
        """O pid que o semáforo gravou; ausente, vazio ou pela metade é falha: sem ele não se sabe se o semáforo ficou vivo."""
        arquivo = self.repo / "semaforo.pid"
        texto = arquivo.read_text() if arquivo.exists() else ""
        self.assertRegex(texto, r"\A[1-9][0-9]*\n\Z", "semaforo.pid ausente, vazio ou pela metade")
        return int(texto)

    def espera_pid(self):
        for _ in range(200):
            if (self.repo / "semaforo.pid").exists():
                break
            time.sleep(0.05)
        return self.pid_inteiro()

    def vivo(self, pid):
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return False
        return Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0] not in ("Z", "X")

    def semaforo_que_dorme(self, pausa=0):
        dorme = GRAVA_PID.format(pausa=pausa) + "time.sleep(120)\n"
        self.commit("semaforo dorme", hooks__pesado_py=dorme, bin__forge_sugerir="x = 2\n")

    def test_pid_ausente_vazio_ou_pela_metade_e_falha(self):
        arquivo = self.repo / "semaforo.pid"
        with self.subTest("ausente"), self.assertRaises(self.failureException):
            self.pid_inteiro()
        for texto in ("", "\n", "12"):
            arquivo.write_text(texto)
            with self.subTest(texto=texto), self.assertRaises(self.failureException):
                self.pid_inteiro()
        arquivo.write_text("123\n")
        self.assertEqual(self.pid_inteiro(), 123)

    def test_semaforo_que_passa_do_teto_e_encerrado_e_o_envio_segue(self):
        self.confere_teto_vencido()

    def test_teto_vencido_no_meio_da_gravacao_do_pid(self):
        """A corrida: o teto de 1 s vence no meio da gravação; o semáforo termina de gravar o pid e só então morre."""
        self.confere_teto_vencido(pausa=2)

    def confere_teto_vencido(self, pausa=0):
        self.semaforo_que_dorme(pausa)
        self.env["FORGE_SEMAFORO_ESPERA_S"] = "1"
        codigo, erro = self.roda()
        self.assertEqual(codigo, 0, erro)
        self.assertIn("passou do teto", erro)
        pid = self.pid_inteiro()
        self.assertFalse(self.vivo(pid), "o semáforo vencido não fica vivo")
        self.assertTrue((self.repo / "rodou-ordem").exists(), "o envio segue e roda o teste")

    def test_parar_o_hook_encerra_o_semaforo(self):
        self.semaforo_que_dorme(pausa=1)  # a espera cai no meio da gravação: só o nome final, já inteiro, conta
        sha = self.git("rev-parse", "HEAD")
        (self.repo / "semaforo.pid").unlink(missing_ok=True)
        hook = subprocess.Popen([str(HOOK), "origin", "u"], cwd=self.repo, env=self.env, stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.addCleanup(hook.kill)
        hook.stdin.write(f"refs/heads/x {sha} refs/heads/melhoria/x {ZERO}\n")
        hook.stdin.close()
        pid = self.espera_pid()
        hook.send_signal(signal.SIGTERM)
        self.assertEqual(hook.wait(timeout=30), 1)
        self.assertFalse(self.vivo(pid), "parar o hook leva o semáforo junto")


    # SEMAFORO-ESPERA-NAO-INTEIRA-ORFAO (v049 E1.645): o semáforo de mentira dorme 3 s, grava semaforo.json e sai; com o
    # padrão de 300 s o hook espera por ele e só então roda o teste ("antes"). A conta quebrada aborta a função com o semáforo
    # já em segundo plano: o teste roda junto dele ("depois") e o semáforo sobra vivo se o envio acaba primeiro.
    AVISO_ESPERA = "FORGE_SEMAFORO_ESPERA_S não é inteiro de 1 a 999999"

    def roda_com_espera(self, valor):
        dorme = GRAVA_PID.format(pausa=0) + "time.sleep(3)\npathlib.Path('semaforo.json').write_text('{}')\n"
        self.commit("semaforo dorme 3 s", hooks__pesado_py=dorme, bin__forge_sugerir="x = 2\n")
        (self.repo / "semaforo.pid").unlink(missing_ok=True)
        self.env["FORGE_SEMAFORO_ESPERA_S"] = valor
        codigo, erro = self.roda()
        pid = self.pid_inteiro()
        vivo = self.vivo(pid)
        if vivo:
            self.addCleanup(os.kill, pid, signal.SIGKILL)
        return codigo, erro, vivo

    def confere_padrao(self, valor):
        codigo, erro, vivo = self.roda_com_espera(valor)
        self.assertEqual(codigo, 0, erro)
        self.assertFalse(vivo, "o semáforo não sobra vivo depois do envio")
        self.assertEqual(erro.count(self.AVISO_ESPERA), 1, erro)
        self.assertNotIn("passou do teto", erro, "o padrão de 300 s espera o semáforo de 3 s")
        self.assertNotIn("arithmetic", erro)
        self.assertEqual((self.repo / "rodou-ordem").read_text(), "antes", "o envio espera a vez e depois roda o teste")
        return erro

    def test_espera_nao_inteira_cai_em_300_sem_orfao(self):
        self.confere_padrao("1.5")

    def test_espera_com_substituicao_de_comando_nao_executa(self):
        """Ataque 1: a conta do bash avalia o índice de `a[...]` e roda o `$( )` dele; o valor nunca chega à conta."""
        self.confere_padrao("a[$(touch invadiu)]")
        self.assertFalse((self.repo / "invadiu").exists(), "o $( ) do valor não roda")

    def test_espera_com_crase_nao_executa(self):
        self.confere_padrao("a[`touch invadiu`]")
        self.assertFalse((self.repo / "invadiu").exists(), "a crase do valor não roda")

    def test_espera_enorme_nao_estoura_a_conta(self):
        """Ataque 2: 20 dígitos estouram o inteiro do bash e viram teto sem fim (ou negativo); cai em 300."""
        self.confere_padrao("99999999999999999999")

    def test_espera_com_espaco_cai_em_300(self):
        """Ataque 3: valor com espaço quebra a conta; cai em 300."""
        self.confere_padrao("1 0")

    def test_espera_negativa_zero_ou_com_zero_a_esquerda_cai_em_300(self):
        for valor in ("-5", "0", "08"):
            with self.subTest(valor=valor):
                self.confere_padrao(valor)

    def test_espera_vazia_cai_em_300_sem_aviso(self):
        codigo, erro, vivo = self.roda_com_espera("")
        self.assertEqual(codigo, 0, erro)
        self.assertFalse(vivo)
        self.assertNotIn(self.AVISO_ESPERA, erro)
        self.assertNotIn("passou do teto", erro)

    def test_espera_inteira_valida_vale_sem_aviso(self):
        codigo, erro, vivo = self.roda_com_espera("1")
        self.assertEqual(codigo, 0, erro)
        self.assertFalse(vivo)
        self.assertIn("passou do teto", erro, "1 s é teto válido e vence antes dos 3 s")
        self.assertNotIn(self.AVISO_ESPERA, erro)


if __name__ == "__main__":
    unittest.main()
