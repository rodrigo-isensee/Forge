"""bin/forge-copia: parada por sinal, a ferramenta encerra o comando que ela abriu, com o grupo dele, e só eles (COPIA-SIGTERM-LS-REMOTE,
v052 E900.1030).

O sinal vai a um forge-copia de verdade, preso num servidor local que nunca responde ou num programa falso. Só repositórios, pastas e
processos do próprio teste."""
import contextlib
import itertools
import os
import pty
import shlex
import shutil
import signal
import socket
import subprocess
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import proc_legivel  # noqa: E402
import test_copia_criacao_desfaz as desfaz  # noqa: E402
import test_forge_copia_deps as deps  # noqa: E402  (pelo módulo: a classe importada pelo nome rodaria aqui de novo)
import test_forge_copia_varrer as varrer  # noqa: E402
from apoio_carregar import carregar  # noqa: E402

COBRE = ("bin/forge-copia",)
QUEM = ("-c", "user.name=t", "-c", "user.email=t@t")
MOD = carregar("forge_copia_parada", varrer.BIN)
SINAIS = (signal.SIGTERM, signal.SIGHUP, signal.SIGINT)


def ate(condicao, prazo=30):
    """Espera `condicao()` valer; devolve o último valor dela."""
    fim = time.monotonic() + prazo
    while not (valor := condicao()) and time.monotonic() < fim:
        time.sleep(0.05)
    return valor


def tabela():
    """{pid: linha de comando} dos processos vivos, pelo número que o kill deste processo entende (no sandbox, o /proc dá o de fora)."""
    def campo(pid, nome):
        return next(l.split()[1:] for l in Path(f"/proc/{pid}/status").read_text(errors="replace").splitlines() if l.startswith(nome + ":"))
    nivel, daqui, achados = len(campo("self", "NSpid")) - 1, os.readlink("/proc/self/ns/pid"), {}
    for pid in filter(str.isdigit, os.listdir("/proc")):
        try:  # noutro espaço no mesmo nível o número se repete, e é de outro processo
            if campo(pid, "State")[0] not in "ZX" and os.readlink(f"/proc/{pid}/ns/pid") == daqui:
                achados[int(campo(pid, "NSpid")[nivel])] = Path(f"/proc/{pid}/cmdline").read_bytes().decode("utf-8", "replace")
        except (OSError, IndexError, StopIteration):  # sumiu no meio, ou é de fora do espaço deste processo
            continue
    return achados


def vivo(pid):
    return pid in tabela()


class Processos:
    """Abre a ferramenta e vigia os processos do teste; o que sobrar vivo (só no vermelho) sai no fim."""

    def abrir(self, *args, cwd=None, **mais):
        p = subprocess.Popen(["python3", *proc_legivel.programa(getattr(self, "bin", varrer.BIN)), *args], cwd=cwd or self.origem, env=self.env,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True, **mais)
        self.addCleanup(p.wait)
        self.addCleanup(p.kill)
        return p

    def matar_depois(self, pids):
        for pid in pids:
            self.addCleanup(lambda pid=pid: vivo(pid) and os.kill(pid, signal.SIGKILL))

    def armado(self, arquivo):
        """O pid que o programa falso gravou em `arquivo`, já preso."""
        self.assertTrue(ate(lambda: arquivo.exists() and arquivo.read_text().endswith("\n")), "a sonda armada")
        pid = int(arquivo.read_text())
        self.matar_depois([pid])
        return pid

    def assertSaiu(self, p, sinal, *pids):
        self.assertEqual(p.wait(30), -sinal, "o motivo da saída é o sinal recebido")
        for pid in pids:
            self.assertTrue(ate(lambda pid=pid: not vivo(pid), 1), "o processo que a ferramenta abriu segue vivo")


class Limpeza(Processos, varrer.BaseVarrer):
    """Os modos limpar e varrer, presos no git que pergunta ao origin."""

    def setUp(self):
        super().setUp()
        self.env.update(NO_PROXY="*", no_proxy="*")
        self.pids = self.home.parent / "pids"

    def presos(self, texto):
        return [pid for pid, linha in tabela().items() if texto in linha]

    def servidor_mudo(self):
        """O endereço de um origin que aceita a conexão e nunca responde: o ls-remote fica preso com os processos dele."""
        s = socket.create_server(("127.0.0.1", 0))
        self.addCleanup(s.close)
        return f"https://127.0.0.1:{s.getsockname()[1]}/a/b.git"

    def com_commit_local(self, url=None):
        """A cópia com commit fora da origem: o limpar vai perguntar ao origin."""
        d = self.novo("c1")
        self.git(d, *QUEM, "commit", "-q", "--allow-empty", "-m", "local")
        for repo in (d, self.origem) if url else ():
            self.git(repo, "remote", "set-url", "origin", url)
        return d

    def git_que_prende(self, corpo):
        """Um `git` no PATH que roda `corpo` no ls-remote e, no resto, é o de verdade."""
        falso = self.home.parent / "falsos" / "git"
        falso.write_text(f'#!/bin/sh\ncase " $* " in *" ls-remote "*)\n{corpo}\n;; esac\nexec {shutil.which("git")} "$@"\n')
        falso.chmod(0o755)

    def preso_no_falso(self, corpo, **mais):
        """O limpar preso no `git` falso, que grava o pid a vigiar; devolve (processo, pid)."""
        d = self.com_commit_local()
        self.git_que_prende(corpo)
        return self.abrir("limpar", str(d), **mais), self.armado(self.pids)

    def test_parar_encerra_o_git_preso_e_so_ele(self):
        url = self.servidor_mudo()
        d = self.com_commit_local(url)
        vizinho = subprocess.Popen(["/bin/sh", "-c", "sleep 300; :", url], start_new_session=True)  # de outro dono, com o mesmo texto
        self.addCleanup(vizinho.wait)
        self.addCleanup(lambda: os.killpg(vizinho.pid, signal.SIGKILL))
        for sinal in SINAIS:
            with self.subTest(sinal=sinal):
                p = self.abrir("limpar", str(d))
                self.assertTrue(ate(lambda: [x for x in self.presos(url) if x != vizinho.pid]), "a sonda armada: o git no servidor mudo")
                time.sleep(0.3)  # os processos que o git abre
                nossos = [x for x in self.presos(url) if x != vizinho.pid]
                self.matar_depois(nossos)
                p.send_signal(sinal)
                self.assertSaiu(p, sinal, *nossos)
                self.assertEqual([x for x in self.presos(url) if x != vizinho.pid], [])
                self.assertTrue(vivo(vizinho.pid))
                self.assertTrue(d.is_dir())

    def test_o_ls_remote_do_entregues_tambem_para(self):
        url, principal = self.servidor_mudo(), self.home.parent / "principal"  # o --entregues recusa o principal na pasta das cópias
        self.git(self.home, "clone", "-q", str(self.origem), str(principal))
        self.git(principal, "remote", "set-url", "origin", url)
        self.env.pop("SANDBOX_RUNTIME", None)  # só aqui, em pasta descartável
        p = self.abrir("varrer", "--apagar", "--entregues", cwd=principal)
        self.assertTrue(ate(lambda: self.presos(url) or p.poll() is not None))
        self.assertIsNone(p.poll(), "o --entregues recusou antes do ls-remote")
        time.sleep(0.3)
        nossos = self.presos(url)
        self.matar_depois(nossos)
        p.send_signal(signal.SIGTERM)
        self.assertSaiu(p, signal.SIGTERM, *nossos)
        self.assertEqual(self.presos(url), [])

    def test_quem_ignora_o_pedido_morre_no_prazo_e_o_sinal_repetido_nao_o_adia(self):
        p, pid = self.preso_no_falso(f"trap '' TERM; echo $$ > {self.pids}; while :; do sleep 1; done")
        inicio = time.monotonic()
        while p.poll() is None and time.monotonic() - inicio < 12:
            p.send_signal(signal.SIGTERM)
            time.sleep(0.5)
        gasto = time.monotonic() - inicio
        self.assertSaiu(p, signal.SIGTERM, pid)
        self.assertGreaterEqual(gasto, MOD.PRAZO_PARAR_S)
        self.assertLess(gasto, 2 * MOD.PRAZO_PARAR_S)

    def test_o_pedido_vem_antes_da_forca_e_uma_vez_so(self):
        """O git que recebe o TERM apaga o arquivo temporário dele: quem trata o pedido termina a própria limpeza."""
        feito = self.home.parent / "feito"
        p, pid = self.preso_no_falso(f"trap 'echo t >> {feito}; sleep 1; echo fim >> {feito}; exit 1' TERM; echo $$ > {self.pids}\n"
                                     "while :; do sleep 0.1; done")
        p.send_signal(signal.SIGTERM)
        self.assertSaiu(p, signal.SIGTERM, pid)
        self.assertEqual(feito.read_text(), "t\nfim\n")

    def test_o_neto_que_perdeu_o_pai_e_ignora_o_pedido_tambem_para(self):
        p, pid = self.preso_no_falso(f"sh -c '(trap \"\" TERM; exec sleep 300) & echo $! > {self.pids}'; exec sleep 300")
        p.send_signal(signal.SIGTERM)
        self.assertSaiu(p, signal.SIGTERM, pid)

    def test_sinal_ignorado_por_quem_chamou_segue_ignorado(self):
        p, pid = self.preso_no_falso(f"echo $$ > {self.pids}; exec sleep 300",
                                     preexec_fn=lambda: signal.signal(signal.SIGHUP, signal.SIG_IGN))  # o nohup
        p.send_signal(signal.SIGHUP)
        with self.assertRaises(subprocess.TimeoutExpired):
            p.wait(1)
        self.assertTrue(vivo(pid))
        p.send_signal(signal.SIGTERM)
        self.assertSaiu(p, signal.SIGTERM, pid)

    def test_quem_o_shell_abriu_antes_da_ferramenta_segue_vivo(self):
        """S1 e S2: o shell abre um processo e dá lugar à ferramenta por exec, escrito ou implícito no último comando: é filho dela, mas
        não foi ela que o abriu."""
        d, alheio = self.com_commit_local(), self.home.parent / "alheio"
        self.git_que_prende(f"echo $$ > {self.pids}; exec sleep 300")
        prog = shlex.join(["python3", *proc_legivel.programa(varrer.BIN), "limpar", str(d)])
        for roteiro in (f"exec {prog}", prog):
            with self.subTest(roteiro=roteiro[:4]):
                self.pids.unlink(missing_ok=True)
                p = subprocess.Popen(["/bin/bash", "-c", f"sleep 300 & echo $! > {alheio}; {roteiro}"], cwd=self.origem, env=self.env,
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
                self.addCleanup(p.wait)
                self.addCleanup(p.kill)
                nosso, deles = self.armado(self.pids), self.armado(alheio)
                self.assertIn("forge-copia", tabela()[p.pid], "a ferramenta tomou o lugar do shell")
                p.send_signal(signal.SIGTERM)
                self.assertSaiu(p, signal.SIGTERM, nosso)
                self.assertTrue(vivo(deles))

    def test_a_pasta_do_ensaio_nao_volta_pela_mao_do_neto(self):
        """O neto que segue gravando recriaria a pasta apagada, com a permissão comum no lugar da só do dono."""
        d, pasta = self.com_commit_local(), self.home.parent / "tmp"
        pasta.mkdir()
        self.env["TMPDIR"] = str(pasta)
        self.git_que_prende(f"sh -c 'trap \"\" TERM; echo $$ > {self.pids}; while :; do mkdir -p \"$GIT_OBJECT_DIRECTORY/ab\"; done'; exit 1")
        p = self.abrir("limpar", str(d), "--seco")
        pid = self.armado(self.pids)
        [ensaio] = pasta.iterdir()
        self.assertEqual(ensaio.stat().st_mode & 0o777, 0o700)
        p.send_signal(signal.SIGTERM)
        self.assertSaiu(p, signal.SIGTERM, pid)
        time.sleep(0.3)
        self.assertEqual(os.listdir(pasta), [])


class Espera(Processos, deps.Modelo):
    locals().update({n: None for n in dir(deps.Modelo) if n.startswith("test")})

    def test_a_espera_de_dependencias_parada_no_meio_nao_fica(self):
        self.com_conferencia()
        pids, cp = self.fora / "pids", self.fora / "fbin" / "cp"
        cp.write_text(f'#!/bin/sh\nfor alvo; do :; done\nmkdir -p "$alvo"; : > "$alvo/metade"; echo $$ > {pids}; exec sleep 300\n')
        p = self.abrir("clone", str(self.wt / "a0"), "--branch", "melhoria/a0", "--origem", str(self.origem), "--instalar")
        pid = self.armado(pids)
        [espera] = self.esperas()
        self.assertTrue((espera / "dm" / "metade").exists(), "a espera pela metade")
        p.send_signal(signal.SIGTERM)
        self.assertSaiu(p, signal.SIGTERM, pid)
        self.assertEqual((self.esperas(), os.listdir(self.wt)), ([], []))

    def test_o_neto_do_comando_da_versao_tambem_para(self):
        """S2 do review do PR 2030: o comando da versão, no --instalar, abre um processo que segue sem ele."""
        pids = self.fora / "pids"
        shutil.rmtree(self.fora / "raiz")
        self.pacote({**deps.SPEC,"modelo": {**deps.SPEC["modelo"], "versao": ["sh", "-c", f"sleep 300 & echo $! > {pids}; wait"]}})
        p = self.abrir("clone", str(self.wt / "a0"), "--branch", "melhoria/a0", "--origem", str(self.origem), "--instalar")
        pid = self.armado(pids)
        p.send_signal(signal.SIGTERM)
        self.assertSaiu(p, signal.SIGTERM, pid)


class SobrasDaCriacao(desfaz.BaseCriacao):
    """O que a parada ainda deixava, ou levava a mais, na criação (pareceres do PR 2010)."""

    def test_o_registro_que_outra_worktree_tomou_fica(self):
        """Durante a instalação a worktree sai, e outra nasce com o mesmo nome de registro, no mesmo destino ou noutro."""
        for n, onde in enumerate((self.d, self.wt / "noutro" / "n1")):
            with self.subTest(onde=onde.parent.name):
                with self.preso("worktree", "npm") as p:
                    self.git(self.origem, "worktree", "remove", "--force", str(self.d))
                    self.git(self.origem, "worktree", "add", "-q", "-b", f"melhoria/outra{n}", str(onde))
                    p.send_signal(signal.SIGTERM)
                    erro = self.fim(p)
                self.assertEqual(p.returncode, -signal.SIGTERM, erro)
                self.assertEqual(os.listdir(self.origem / ".git" / "worktrees"), ["n1"], erro)
                self.assertEqual((self.branch_de(onde), self.git(onde, "status", "--porcelain").stdout), (f"melhoria/outra{n}", ""))
                self.assertNotIn("refs/heads/melhoria/n\n", self.refs())
                self.git(self.origem, "worktree", "remove", "--force", str(onde))

    def test_as_pastas_de_cima_que_a_criacao_fez_saem(self):
        self.d = self.wt / "a" / "b" / "n1"
        for modo in ("clone", "worktree"):
            with self.subTest(modo=modo):
                self.parar(modo, "npm")
                self.assertEqual(os.listdir(self.wt), [])
        r = self.copia("clone", str(self.d), "--branch", "melhoria/n", "--origem", str(self.fora / "nada"))
        self.assertEqual((r.returncode, os.listdir(self.wt)), (1, []), r.stderr)

    def test_as_pastas_de_cima_que_ja_existiam_ou_ganharam_algo_ficam(self):
        (self.wt / "a").mkdir()
        self.d = self.wt / "a" / "b" / "c" / "n1"
        self.parar("clone", "npm")
        self.assertEqual(os.listdir(self.wt / "a"), [])
        with self.preso("clone", "npm") as p:
            (self.wt / "a" / "b" / "de-outro").write_text("x\n")
            p.send_signal(signal.SIGTERM)
            self.fim(p)
        self.assertEqual(os.listdir(self.wt / "a" / "b"), ["de-outro"])

    def test_a_pasta_de_cima_que_outro_refez_fica(self):
        """S1 e S2 da segurança do PR 2030: na instalação, outro refaz as pastas de cima, vazias, ou põe um link no meio do caminho."""
        a, de_fora = self.wt / "a", self.fora / "de-fora"
        self.d = a / "b" / "n1"
        (de_fora / "b").mkdir(parents=True)
        for modo in ("clone", "worktree"):
            for caso in ("refeita", "link"):
                with self.subTest(modo=modo, caso=caso):
                    with self.preso(modo, "npm") as p:
                        shutil.rmtree(a)
                        if caso == "link":
                            a.symlink_to(de_fora)
                        else:
                            (a / "b").mkdir(parents=True)
                        p.send_signal(signal.SIGTERM)
                        erro = self.fim(p)
                    self.assertEqual(p.returncode, -signal.SIGTERM, erro)
                    self.assertTrue((a / "b").is_dir(), erro)
                    if caso == "link":
                        a.unlink()
                    else:
                        shutil.rmtree(a)
                    self.git(self.origem, "worktree", "prune")
                    if "refs/heads/melhoria/n\n" in self.refs():
                        self.git(self.origem, "branch", "-q", "-D", "melhoria/n")

    def test_com_terminal_o_neto_do_hook_nao_recria_o_destino(self):
        """O sinal vai só à ferramenta, num terminal com um shell à frente dela: o neto grava pelo caminho inteiro."""
        hook, da_ferramenta, do_neto = self.origem / ".git" / "hooks" / "post-checkout", self.fora / "ferramenta", self.fora / "neto"
        hook.parent.mkdir(exist_ok=True)
        hook.write_text(f"#!/bin/sh\nsh -c 'echo $$ > {do_neto}; while :; do mkdir -p {self.d}/neto/x; sleep 0.05; done'\nexit 0\n")
        hook.chmod(0o755)
        # o shell segue vivo depois do aviso: se saísse, o terminal mandaria SIGHUP ao neto, e o teste passaria sem a guarda
        cmd = ["sh", "-c", f'"$@" & echo $! > {da_ferramenta}; wait $!; echo "saiu $?"; exec sleep 300', "sh",
               "python3", *proc_legivel.programa(varrer.BIN), *self.args("worktree")]
        pid, fd = pty.fork()
        if not pid:
            os.chdir(self.origem)
            os.execvpe(cmd[0], cmd, self.env)
        self.addCleanup(os.close, fd)
        self.addCleanup(os.waitpid, pid, 0)
        self.addCleanup(os.kill, pid, signal.SIGKILL)
        self.assertTrue(ate(lambda: do_neto.exists() and do_neto.read_text().endswith("\n")), "a sonda armada: o neto gravando")
        neto = int(do_neto.read_text())
        self.addCleanup(lambda: vivo(neto) and os.kill(neto, signal.SIGKILL))
        os.kill(int(da_ferramenta.read_text()), signal.SIGTERM)
        lido = b""
        with contextlib.suppress(OSError):  # EIO: o outro lado fechou
            while b"saiu " not in lido:
                lido += os.read(fd, 1024)
        self.assertIn(b"saiu 143", lido)
        time.sleep(0.3)
        self.assertEqual((vivo(neto), os.listdir(self.wt)), (False, []), lido)


class Tabela(unittest.TestCase):
    def test_o_processo_de_outro_espaco_nao_conta(self):
        """S3 do review do PR 2030: o mesmo número, no mesmo nível, noutro espaço de PID."""
        p = subprocess.Popen(["sleep", "300"])
        self.addCleanup(p.wait)
        self.addCleanup(p.kill)
        self.assertTrue(vivo(p.pid))
        ler, daqui = os.readlink, os.readlink("/proc/self/ns/pid")
        with mock.patch.object(os, "readlink", lambda c: daqui if c == "/proc/self/ns/pid" else ler(c) + "-outro"):
            self.assertEqual(tabela(), {})


class NoProcesso(unittest.TestCase):
    """Os momentos que o processo de verdade não deixa escolher."""

    def roteiro(self, corpo):
        """Roda `corpo` com o módulo em `m`, num processo próprio."""
        carga = (f"import os, signal, subprocess, sys, time\nsys.path.insert(0, {str(Path(__file__).resolve().parent)!r})\n"
                 f"from apoio_carregar import carregar\nm = carregar('forge_copia_no_processo', {str(varrer.BIN)!r})\n")
        r = subprocess.run([sys.executable, "-B", "-I", "-c", carga + corpo], capture_output=True, text=True, timeout=60, start_new_session=True)
        self.assertNotIn("Traceback", r.stderr)
        return r

    def test_o_numero_de_quem_ja_foi_recolhido_nao_recebe_sinal(self):
        with mock.patch.object(MOD.os, "killpg") as grupo, mock.patch.object(MOD.os, "kill") as um:
            for sessao in (True, False):
                with MOD.encerravel(sessao) as opcoes:
                    subprocess.run(["true"], **opcoes)
                    MOD.ABERTOS[-1]()
        grupo.assert_not_called()
        um.assert_not_called()
        self.assertEqual(MOD.ABERTOS, [])

    def test_sem_comando_aberto_a_parada_nao_espera(self):
        with MOD.encerravel() as _, mock.patch.object(MOD.time, "sleep") as dormiu, mock.patch.object(MOD.os, "killpg") as grupo:
            MOD.ABERTOS[-1]()
        dormiu.assert_not_called()
        grupo.assert_not_called()

    def test_o_sinal_no_meio_da_abertura_ainda_acha_o_comando(self):
        """O sinal chega antes de o filho dizer o número: a parada o espera, e ele não fica. Entre o número e o exec, o filho ainda tem o
        tratador da ferramenta e pode sair por outro sinal ou código (o `depois` segura essa hora): só o 0 seria o comando ido até o fim."""
        for abre, depois in itertools.product(("m.ler(['sleep', '300'])", "m.com_teto(['sleep', '300'], 60)"), ("pass", "time.sleep(0.5)")):
            with self.subTest(abre=abre, depois=depois):
                r = self.roteiro(f"""abrir, criados = subprocess.Popen, []
def popen(cmd, preexec_fn=None, **mais):
    def antes():
        os.kill(os.getppid(), signal.SIGTERM)  # do filho: nunca antes de ele existir
        time.sleep(0.5)
        preexec_fn()
        {depois}
    return abrir(cmd, preexec_fn=antes, **mais)
dar = os.killpg
def killpg(pid, sinal):
    criados.append(pid)
    dar(pid, sinal)
os.killpg, subprocess.Popen = killpg, popen
with m.parada():
    try:
        {abre}
    finally:
        print(len(criados) > 0 and os.waitid(os.P_PID, criados[0], os.WEXITED).si_status != 0, flush=True)
""")
                self.assertEqual((r.returncode, r.stdout), (-signal.SIGTERM, "True\n"), r.stderr)

    def test_quem_atende_o_pedido_nao_faz_esperar_o_prazo(self):
        r = self.roteiro("""voltas, dormir = [], time.sleep
def sleep(s):
    voltas.append(s)
    dormir(s)
m.time.sleep = sleep
with m.parada():
    try:
        m.ler(["/bin/sh", "-c", f"kill -TERM {os.getpid()}; exec sleep 300"])
    finally:
        print(sum(voltas) < m.PRAZO_PARAR_S * 2 / 3, flush=True)
""")
        self.assertEqual((r.returncode, r.stdout), (-signal.SIGTERM, "True\n"), r.stderr)

    def test_o_com_teto_da_base_sai_pelo_sinal(self):
        r = self.roteiro("""with m.parada():
    m.com_teto(["/bin/sh", "-c", f"kill -TERM {os.getpid()}; exec sleep 300"], 60)
""")
        self.assertEqual(r.returncode, -signal.SIGTERM, r.stderr)

    def test_o_com_teto_diz_o_rc_e_mata_no_teto_e_na_excecao(self):
        """E900.1993: a espera que não passa pelo `wait(teto)` guarda o que ele dava: o rc do comando, o 124 e ninguém vivo."""
        abertos, abrir = [], subprocess.Popen

        def popen(*a, **mais):
            abertos.append(abrir(*a, **mais))
            return abertos[-1]
        with mock.patch.object(MOD.subprocess, "Popen", popen):
            self.assertEqual(MOD.com_teto(["/bin/sh", "-c", "exit 7"], 60), 7)
            self.assertEqual((MOD.com_teto(["sleep", "20"], 0.2), abertos[-1].returncode), (124, -signal.SIGKILL))
            with mock.patch.object(MOD.time, "sleep", side_effect=ZeroDivisionError), self.assertRaises(ZeroDivisionError):
                MOD.com_teto(["sleep", "20"], 60)
            self.assertEqual(abertos[-1].returncode, -signal.SIGKILL)

    def test_o_sinal_com_a_trava_do_popen_tomada_ainda_encerra(self):
        """E900.1993: o sinal entre o Popen tomar a trava da espera e entrar no `try` que a solta. A trava de mentira o manda nessa hora,
        pelos dois jeitos de tomá-la; o alarme mata o roteiro que ficou preso, e a saída vira a dele."""
        casos = [(["true"], 60, s) for s in SINAIS] + [(["sleep", "300"], 0.2, signal.SIGTERM)]
        for cmd, teto, sinal in casos:
            with self.subTest(cmd=cmd, sinal=sinal):
                r = self.roteiro(f"""signal.alarm(20)
abertos = []
class Trava:
    def __init__(self, trava):
        self.trava, self.release = trava, trava.release
    def acquire(self, *a):
        tomou = self.trava.acquire(*a)
        signal.raise_signal({int(sinal)})
        return tomou
    __enter__ = acquire
    def __exit__(self, *_):
        self.release()
class Popen(subprocess.Popen):
    def __init__(self, *a, **mais):
        super().__init__(*a, **mais)
        self._waitpid_lock = Trava(self._waitpid_lock)
        abertos.append(self)
subprocess.Popen = Popen
with m.parada():
    try:
        m.com_teto({cmd!r}, {teto})
    finally:
        print(abertos[0].returncode is not None, flush=True)
""")
                self.assertEqual((r.returncode, r.stdout), (-sinal, "True\n"), r.stderr)

    def test_o_com_teto_com_o_sigchld_ignorado_por_quem_chama(self):
        """E900.2008: ignorado (herdado de quem chama), o núcleo recolhe o filho sozinho: sem rc, e com o número já solto. Vale dentro e fora
        do `parada`, e o tratador de quem chama volta a ser o dele, também na exceção."""
        for onde in ("m.parada()", "contextlib.nullcontext()"):
            with self.subTest(onde=onde):
                r = self.roteiro(f"""import contextlib
signal.signal(signal.SIGCHLD, signal.SIG_IGN)
mortos, dar, dormir = [], os.killpg, time.sleep
def killpg(pid, sinal):
    mortos.append(os.waitid(os.P_PID, pid, os.WEXITED | os.WNOHANG | os.WNOWAIT) is None)
    dar(pid, sinal)
def quebra(_):
    raise ZeroDivisionError
def ignorado():
    return signal.getsignal(signal.SIGCHLD) == signal.SIG_IGN
os.killpg = killpg
with {onde}:
    print(m.com_teto(["/bin/sh", "-c", "exit 7"], 60), mortos, ignorado())
    print(m.com_teto(["sleep", "20"], 0.2), mortos, ignorado())
    m.time.sleep = quebra
    try:
        m.com_teto(["sleep", "20"], 60)
    except ZeroDivisionError:
        print("subiu", mortos, ignorado())
    m.time.sleep = dormir
    m.com_teto(["/bin/sh", "-c", f"kill -TERM {{os.getpid()}}; exec sleep 20"], 60)
""")
                self.assertEqual(r.stdout, "7 [] True\n124 [True] True\nsubiu [True, True] True\n", r.stderr)
                self.assertEqual(r.returncode, -signal.SIGTERM if "parada" in onde else 128 + signal.SIGTERM, r.stderr)

    def test_o_com_teto_nao_toca_no_sigchld_que_nao_e_ignorado(self):
        r = self.roteiro("""vistos = []
def meu(sinal, _):
    vistos.append(sinal)
signal.signal(signal.SIGCHLD, meu)
print(m.com_teto(["/bin/sh", "-c", "exit 7"], 60), signal.getsignal(signal.SIGCHLD) is meu, vistos == [signal.SIGCHLD])
""")
        self.assertEqual((r.returncode, r.stdout), (0, "7 True True\n"), r.stderr)

    def test_o_que_ja_foi_dito_nao_se_perde(self):
        r = self.roteiro("with m.parada():\n    print('apagada')\n    signal.raise_signal(signal.SIGINT)\n")
        self.assertEqual((r.returncode, r.stdout), (-signal.SIGINT, "apagada\n"), r.stderr)


if __name__ == "__main__":
    unittest.main()
