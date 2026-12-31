"""bin/forge-copia: a criação parada no meio não deixa nada pela metade (COPIA-CRIACAO-INTEIRA, v052 E900.1029).

O sinal vai a um forge-copia de verdade, preso num ponto da criação por um programa falso. Só sai o que a chamada criou: o que já existia,
ou mudou de dono no meio, fica. Só repositórios e pastas fictícios, em pasta temporária."""
import contextlib
import fcntl
import io
import os
import pty
import re
import shutil
import signal
import subprocess
import sys
import time
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import proc_legivel  # noqa: E402
import test_forge_copia as copia  # noqa: E402  (pelo módulo: a classe importada pelo nome rodaria aqui de novo)
from apoio_carregar import carregar  # noqa: E402

COBRE = ("bin/forge-copia",)
QUEM = ("-c", "user.name=t", "-c", "user.email=t@t")
MOD = carregar("forge_copia_criacao_desfaz", copia.BIN)
SINAIS = (signal.SIGTERM, signal.SIGHUP, signal.SIGINT)


def ate(condicao, prazo=30, passo=0.05):
    """Espera `condicao()` valer; devolve o último valor dela."""
    fim = time.monotonic() + prazo
    while not (valor := condicao()) and time.monotonic() < fim:
        time.sleep(passo)
    return valor


class BaseCriacao(copia.Base):
    def setUp(self):
        super().setUp()
        self.wt, self.falsos, self.armado = self.pasta / "wt", self.home.parent / "falsos", self.home.parent / "armado"
        self.tela = self.home.parent / "tela"
        self.wt.mkdir()
        self.falsos.mkdir()
        self.env["PATH"] = f"{self.falsos}:{os.environ['PATH']}"
        self.d = self.wt / "n1"
        (self.origem / ".gitattributes").write_text("*.lento filter=lento\n")
        for n in range(4):
            (self.origem / f"a{n}.lento").write_text("x\n")
        (self.origem / "package.json").write_text('{"name": "a", "version": "1.0.0"}\n')
        (self.origem / "package-lock.json").write_text('{"name": "a", "version": "1.0.0", "lockfileVersion": 3, "packages": {}}\n')
        self.git(self.origem, "add", ".")
        self.git(self.origem, *QUEM, "commit", "-q", "-m", "arquivos")
        self.git(self.origem, "update-ref", "refs/remotes/origin/develop", "HEAD")
        self.falso("npm", "exit 0")

    def falso(self, nome, corpo):
        arq = self.falsos / nome
        arq.write_text(f"#!/bin/sh\n{corpo}\n")
        arq.chmod(0o755)

    def args(self, modo):
        return [modo, str(self.d), "--branch", "melhoria/n", "--instalar", *(("--origem", str(self.origem)) if modo == "clone" else ())]

    def refs(self):
        return self.git(self.origem, "for-each-ref").stdout

    def armar(self, ponto):
        """Prende a criação em `ponto`: o `git <ponto>` já feito, o checkout pela metade ou o npm com arquivos gravados."""
        prende = f": > {self.armado}; exec sleep 300"
        env = dict(self.env)
        if ponto == "checkout":
            conta = self.home.parent / "conta"
            conta.unlink(missing_ok=True)
            n = int(env.get("GIT_CONFIG_COUNT", "0"))
            self.falso("lento", f"echo x >> {conta}; [ $(wc -l < {conta}) -lt 3 ] || {{ {prende}; }}; cat")
            env.update({"GIT_CONFIG_COUNT": str(n + 1), f"GIT_CONFIG_KEY_{n}": "filter.lento.smudge", f"GIT_CONFIG_VALUE_{n}": "lento"})
        elif ponto == "npm":
            self.falso("npm", f"mkdir -p node_modules/x; {prende}")
        elif ponto == "npm-neto":  # o npm atrás de um atalho: quem grava é o neto, pelo caminho inteiro, e recria a pasta que some
            self.falso("npm", f"sh -c 'while :; do mkdir -p {self.d}/node_modules/x; : > {self.armado}; done'; exit 1")
        else:
            # nestes dois a parada espera o git: ele herda o sinal adiado pela ferramenta; o sh do falso o solta, e o trap faz o papel dele
            espera = ponto in ("update-ref", "worktree add")
            depois = f": > {self.armado}; sleep 1; exit $r" if espera else prende
            self.falso("git", ("trap '' TERM HUP INT\n" if espera else "") + f'case " $* " in *" {ponto} "*) {shutil.which("git")} "$@"; r=$?; {depois};; esac\n'
                              f'exec {shutil.which("git")} "$@"')
        return env

    @contextlib.contextmanager
    def preso(self, modo, ponto, **mais):
        """O forge-copia parado em `ponto`; no fim, os falsos saem e o que restou vivo morre."""
        self.armado.unlink(missing_ok=True)
        env = self.armar(ponto)
        with open(self.tela, "w") as tela, \
                subprocess.Popen(["python3", *proc_legivel.programa(copia.BIN), *self.args(modo)], cwd=self.origem, env=env,
                                 stdout=subprocess.DEVNULL, stderr=tela, start_new_session=True, **mais) as p:
            try:
                ate(lambda: self.armado.exists() or p.poll() is not None)
                self.assertTrue(self.armado.exists(), f"a sonda armada em {ponto}")
                yield p
            finally:
                with contextlib.suppress(ProcessLookupError):
                    os.killpg(p.pid, signal.SIGKILL)
                for nome in ("git", "lento"):
                    (self.falsos / nome).unlink(missing_ok=True)
                self.falso("npm", "exit 0")

    def fim(self, p):
        """Espera a ferramenta sair e devolve a saída de erro, num arquivo: o filho que sobrasse vivo prenderia a leitura de um pipe."""
        p.wait(60)
        return self.tela.read_text()

    def parar(self, modo, ponto, sinal=signal.SIGTERM, em_grupo=False):
        """Para a criação em `ponto`, só na ferramenta ou no grupo dela; devolve a saída de erro."""
        with self.preso(modo, ponto) as p:
            (os.killpg if em_grupo else os.kill)(p.pid, sinal)
            erro = self.fim(p)
            self.assertEqual(p.returncode, -sinal, erro)
        return erro


class Desfaz(BaseCriacao):
    def nada_fica_e_repetir_funciona(self, modo, *pontos):
        antes = self.refs()
        for ponto in pontos:
            for em_grupo in (False, True):
                with self.subTest(ponto=ponto, em_grupo=em_grupo):
                    erro = self.parar(modo, ponto, em_grupo=em_grupo)
                    self.assertIn("parei no meio da criação: apaguei o que ela criou", erro)
                    time.sleep(0.3)  # quem seguisse vivo recriaria a pasta aqui
                    self.assertEqual(os.listdir(self.wt), [])
                    self.assertEqual(self.refs(), antes)
                    self.assertEqual(self.git(self.origem, "worktree", "list").stdout.count("\n"), 1)
                    r = self.copia(*self.args(modo))
                    self.assertEqual(r.returncode, 0, r.stderr)
                    self.assertEqual((self.branch_de(self.d), (self.d / "a3.lento").read_text()), ("melhoria/n", "x\n"))
                    self.assertEqual(self.git(self.d, "status", "--porcelain").stdout, "")
                    shutil.rmtree(self.d)
                    if modo == "worktree":
                        self.git(self.origem, "worktree", "prune")
                        self.git(self.origem, "branch", "-q", "-D", "melhoria/n")

    def test_clone_parado_em_cada_ponto(self):
        self.nada_fica_e_repetir_funciona("clone", "clone", "checkout", "switch", "npm", "npm-neto")

    def test_worktree_parada_em_cada_ponto(self):
        self.nada_fica_e_repetir_funciona("worktree", "update-ref", "worktree add", "checkout", "read-tree", "npm", "npm-neto")

    def test_os_outros_sinais_tambem_desfazem(self):
        for sinal in (signal.SIGHUP, signal.SIGINT):
            with self.subTest(sinal=sinal):
                self.parar("worktree", "npm", sinal)
                self.assertEqual(os.listdir(self.wt), [])
                self.assertNotIn("melhoria/n", self.refs())

    def test_o_segundo_sinal_nao_interrompe_o_desfazer(self):
        with self.preso("clone", "npm") as p:
            for sinal in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT, signal.SIGTERM):
                p.send_signal(sinal)
            self.fim(p)
            self.assertIn(-p.returncode, SINAIS)
        self.assertEqual(os.listdir(self.wt), [])

    def test_sinal_ignorado_por_quem_chamou_segue_ignorado(self):
        with self.preso("clone", "npm", preexec_fn=lambda: signal.signal(signal.SIGHUP, signal.SIG_IGN)) as p:  # o nohup
            p.send_signal(signal.SIGHUP)
            with self.assertRaises(subprocess.TimeoutExpired):
                p.wait(1)
            self.assertTrue(self.d.is_dir())
            p.send_signal(signal.SIGTERM)
            self.fim(p)
            self.assertEqual(p.returncode, -signal.SIGTERM)
        self.assertEqual(os.listdir(self.wt), [])

    def test_com_terminal_o_git_segue_na_sessao_da_ferramenta(self):
        """Em sessão própria ele perderia o terminal, e o git que pede a senha falharia."""
        roteiro = (f"import sys\nsys.path.insert(0, {str(Path(__file__).resolve().parent)!r})\nfrom apoio_carregar import carregar\n"
                   f"m = carregar('forge_copia_sessao', {str(copia.BIN)!r})\n"
                   "m.filho([sys.executable, '-I', '-c', 'import os; print(os.getsid(0) == os.getsid(os.getppid()), flush=True)'])\n")
        cmd = [sys.executable, "-B", "-I", "-c", roteiro]
        r = subprocess.run(cmd, start_new_session=True, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.stdout, "False\n", r.stderr)
        pid, fd = pty.fork()
        if not pid:
            os.execv(cmd[0], cmd)
        lido = b""
        with contextlib.suppress(OSError):  # EIO: o outro lado fechou
            while parte := os.read(fd, 1024):
                lido += parte
        os.close(fd)
        os.waitpid(pid, 0)
        self.assertEqual(lido.decode().strip(), "True")


class GitAindaCriando(BaseCriacao):
    """O sinal chega com o git no meio do `worktree add` ou da gravação dos arquivos (QA da volta 1, A2 e A3)."""

    def nada_fica_e_repetir_funciona(self, antes, erro):
        self.assertIn("apaguei o que ela criou", erro)
        self.assertEqual((os.listdir(self.wt), os.listdir(self.origem / ".git" / "worktrees"), self.refs()), ([], [], antes), erro)
        r = self.copia(*self.args("worktree"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.git(self.d, "status", "--porcelain").stdout, "")
        self.git(self.origem, "worktree", "remove", "--force", str(self.d))
        self.git(self.origem, "branch", "-q", "-D", "melhoria/n")

    def test_com_o_registro_ainda_sem_head(self):
        """O hook segura o git com a pasta e o registro já gravados e o `HEAD` ainda não; o sinal vai só à ferramenta ou ao grupo."""
        hook, solta = self.origem / ".git" / "hooks" / "reference-transaction", self.home.parent / "solta"
        registro, antes = self.origem / ".git" / "worktrees" / "n1", self.refs()
        for em_grupo in (False, True):
            with self.subTest(em_grupo=em_grupo):
                hook.parent.mkdir(exist_ok=True)
                hook.write_text("#!/bin/sh\ntrap '' TERM HUP INT\n"
                                f'if [ "$1" = prepared ] && [ ! -e {registro}/HEAD ] && [ -e {registro}/gitdir ]; then : > {self.armado}\n'
                                f"n=0; while [ ! -e {solta} ] && [ $n -lt 600 ]; do sleep 0.05; n=$((n+1)); done; fi\n")
                hook.chmod(0o755)
                solta.unlink(missing_ok=True)
                with self.preso("worktree", "nenhum") as p:
                    self.assertEqual((os.listdir(self.d), (registro / "HEAD").exists()), ([".git"], False))
                    (os.killpg if em_grupo else os.kill)(p.pid, signal.SIGTERM)
                    time.sleep(0.3)
                    solta.touch()
                    erro = self.fim(p)
                    self.assertEqual(p.returncode, -signal.SIGTERM, erro)
                hook.unlink()
                self.nada_fica_e_repetir_funciona(antes, erro)

    def test_ctrl_c_no_terminal_com_os_arquivos_pela_metade(self):
        """O Ctrl-C de um terminal chega à ferramenta e ao git juntos; repetido, porque a ordem entre os dois varia."""
        for n in range(1500):
            (self.origem / f"f{n:04}").write_text(f"{n}\n")
        self.git(self.origem, "add", ".")
        self.git(self.origem, *QUEM, "commit", "-q", "-m", "muitos")
        self.git(self.origem, "update-ref", "refs/remotes/origin/develop", "HEAD")
        antes, cmd = self.refs(), ["python3", *proc_legivel.programa(copia.BIN), *self.args("worktree")]
        for vez in range(6):
            with self.subTest(vez=vez):
                pid, fd = pty.fork()
                if not pid:
                    os.chdir(self.origem)
                    os.execvpe(cmd[0], cmd, self.env)
                chegou = ate(lambda: (self.d / f"f{vez * 150:04}").exists(), passo=0.002)
                os.write(fd, b"\x03")
                lido = b""
                with contextlib.suppress(OSError):  # EIO: o outro lado fechou
                    while parte := os.read(fd, 1024):
                        lido += parte
                os.close(fd)
                self.assertEqual((chegou, os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1])), (True, -signal.SIGINT), lido)
                self.nada_fica_e_repetir_funciona(antes, lido.decode(errors="replace"))

    def test_o_git_dir_de_quem_chamou_nao_desvia_a_gravacao(self):
        """Com o GIT_DIR do principal no ambiente, os arquivos e o `HEAD` são os da cópia nova, e o principal fica como estava."""
        limpo = dict(self.env)
        self.env.update(GIT_DIR=str(self.origem / ".git"), GIT_WORK_TREE=str(self.origem))
        r = self.copia(*self.args("worktree"))
        self.env = limpo
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((self.branch_de(self.d), self.branch_de(self.origem)), ("melhoria/n", "develop"))
        self.assertEqual([self.git(p, "status", "--porcelain").stdout for p in (self.d, self.origem)], ["", ""])


class HookDaCriacao(BaseCriacao):
    """O `post-checkout` da criação por worktree recebe o mesmo que o `git worktree add` lhe daria (QA da volta 2, A5; review, A4)."""

    def setUp(self):
        super().setUp()
        self.visto = self.home.parent / "visto"
        self.hook = self.origem / ".hk" / "post-checkout"
        self.hook.parent.mkdir()
        self.gravar("da branch nova")
        (self.origem / "sub").mkdir()
        (self.origem / "sub" / "x").write_text("x\n")
        self.git(self.origem, "add", ".")
        self.git(self.origem, *QUEM, "commit", "-q", "-m", "hook")
        self.git(self.origem, "update-ref", "refs/remotes/origin/develop", "HEAD")
        self.gravar("de quem chamou")
        self.git(self.origem, "config", "core.hooksPath", ".hk")

    def gravar(self, qual, fim="exit 0"):
        self.hook.write_text(f'#!/bin/sh\n{{ echo "{qual}"; echo "$@"; pwd -P; ls; readlink /proc/self/fd/0; env | grep -E "^(GIT_|PATH=)" | sort\n'
                             f'echo "nome ${{0##*/}}"; (cd "${{0%/*}}" && pwd)\n'
                             f'git -C {self.origem} rev-parse --show-toplevel; }} >> {self.visto}\necho fala-do-hook\n{fim}\n')
        self.hook.chmod(0o755)

    def recebido(self, criar):
        """O que o hook gravou na criação feita por `criar`, com a saída padrão dela; a cópia e a branch saem no fim."""
        self.visto.unlink(missing_ok=True)
        r = criar()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("fala-do-hook", r.stderr)
        self.assertNotIn("fala-do-hook", r.stdout)
        self.git(self.origem, "worktree", "remove", "--force", str(self.d))
        self.git(self.origem, "branch", "-q", "-D", "melhoria/n")
        return self.visto.read_text()

    def dos_dois(self, pasta):
        """O que o hook gravou na criação do `git worktree add` puro e na do forge-copia, chamados de `pasta`."""
        return [self.recebido(lambda c=cmd: subprocess.run(c, cwd=pasta, env=self.env, capture_output=True, text=True)) for cmd in (
            ["git", "worktree", "add", "-b", "melhoria/n", str(self.d), "origin/develop"],
            ["python3", *proc_legivel.programa(copia.BIN), *self.args("worktree")])]

    def variaveis(self, *linhas):
        """Só os nomes das variáveis de ambiente em `linhas`: o valor pode ser credencial e não vai à mensagem de falha."""
        return set(re.findall(r"(?m)^(GIT_\w+|PATH)=", "\n".join(linhas)))

    def iguais(self, puro, forge):
        diferem = set(puro.splitlines()) ^ set(forge.splitlines())
        self.assertTrue(forge == puro, f"{len(diferem)} linhas diferem; variáveis: {sorted(self.variaveis(*diferem))}")

    def test_recebe_o_mesmo_que_o_git_worktree_add_da(self):
        """Argumentos, pasta, arquivos já gravados, entrada, ambiente e qual hook roda, também chamado de uma subpasta, direto ou por um link."""
        sha = self.git(self.origem, "rev-parse", "HEAD").stdout.strip()
        link = self.home.parent / "link"
        link.symlink_to(self.origem / "sub")
        for pasta in (self.origem, self.origem / "sub", link):
            with self.subTest(pasta=pasta.name):
                self.env["PWD"] = str(pasta)
                puro, forge = self.dos_dois(pasta)
                self.assertEqual(forge.splitlines()[:3], ["de quem chamou", f"{'0' * 40} {sha} 1", str(self.d.resolve())])
                self.assertEqual({"GIT_DIR", "GIT_WORK_TREE"} & self.variaveis(forge), set())
                self.iguais(puro, forge)

    def test_com_os_hooks_desligados_a_copia_nasce_como_no_git(self):
        """S1: git config core.hooksPath /dev/null; forge-copia worktree <destino> --branch melhoria/n --instalar"""
        self.git(self.origem, "config", "core.hooksPath", "/dev/null")
        r = self.copia(*self.args("worktree"))
        self.assertEqual((r.returncode, self.visto.exists()), (0, False), r.stderr)
        self.assertTrue((self.d / "a3.lento").exists())

    def test_o_hook_que_e_um_link_recebe_o_proprio_nome(self):
        """O despachante escolhe a ação pelo nome em `$0`: `post-checkout`, não o do alvo, com a pasta de hooks relativa ou absoluta."""
        self.hook.rename(self.hook.with_name("despacho"))
        self.hook.symlink_to("despacho")
        for hooks in (".hk", str(self.hook.parent)):
            with self.subTest(hooks=hooks):
                self.git(self.origem, "config", "core.hooksPath", hooks)
                puro, forge = self.dos_dois(self.origem)
                self.assertEqual([x for x in forge.splitlines() if x.startswith("nome ")], ["nome post-checkout"])
                self.iguais(puro, forge)

    def test_o_git_dir_de_quem_chamou_nao_chega_ao_hook(self):
        self.env.update(GIT_DIR=str(self.origem / ".git"), GIT_WORK_TREE=str(self.origem))
        r = self.copia(*self.args("worktree"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual({"GIT_DIR", "GIT_WORK_TREE"} & self.variaveis(self.visto.read_text()), set())

    def test_o_hook_sem_permissao_de_executar_nao_roda_nem_barra(self):
        self.hook.chmod(0o644)
        r = self.copia(*self.args("worktree"))
        self.assertEqual((r.returncode, self.visto.exists()), (0, False), r.stderr)

    def test_sem_saber_qual_e_o_hook_a_criacao_falha_e_se_desfaz(self):
        antes = self.refs()
        self.falso("git", f'case " $* " in *" hooks/post-checkout "*) exit 1;; esac\nexec {shutil.which("git")} "$@"')
        r = self.copia(*self.args("worktree"))
        self.assertEqual((r.returncode, os.listdir(self.wt), self.refs()), (1, [], antes), r.stderr)

    def test_a_parada_no_meio_do_hook_desfaz_tudo(self):
        antes = self.refs()
        self.gravar("de quem chamou", f": > {self.armado}; exec sleep 300")
        for em_grupo in (False, True):
            with self.subTest(em_grupo=em_grupo):
                self.assertIn("apaguei o que ela criou", self.parar("worktree", "nenhum", em_grupo=em_grupo))
                self.assertEqual((os.listdir(self.wt), self.refs()), ([], antes))
                self.assertEqual(self.git(self.origem, "worktree", "list").stdout.count("\n"), 1)


class SoODesta(BaseCriacao):
    """O que já existia, ou mudou de dono no meio, não se apaga."""

    def test_a_pasta_vazia_que_ja_existia_fica_vazia(self):
        self.d.mkdir()
        ino = self.d.stat().st_ino
        for modo in ("clone", "worktree"):
            with self.subTest(modo=modo):
                self.parar(modo, "npm")
                self.assertEqual((os.listdir(self.d), self.d.stat().st_ino), ([], ino))

    def test_o_link_para_pasta_vazia_fica_e_ela_se_esvazia(self):
        alvo = self.wt / "alvo"
        alvo.mkdir()
        self.d.symlink_to(alvo)
        self.parar("clone", "npm")
        self.assertEqual((os.listdir(alvo), self.d.is_symlink()), ([], True))

    def test_o_link_dentro_da_copia_sai_sem_levar_o_alvo(self):
        (self.fora / "de-outro").write_text("x\n")
        with self.preso("clone", "npm") as p:
            (self.d / "link").symlink_to(self.fora)
            p.send_signal(signal.SIGTERM)
            self.fim(p)
        self.assertEqual((os.listdir(self.wt), os.listdir(self.fora)), ([], ["de-outro"]))

    def test_a_pasta_que_trocou_de_dono_no_meio_fica_e_o_aviso_diz(self):
        """Outro processo tirou a pasta do lugar e pôs a dele no mesmo nome: nem uma nem outra se apaga."""
        for modo in ("clone", "worktree"):
            with self.subTest(modo=modo):
                levada = self.wt / f"levada-{modo}"
                with self.preso(modo, "npm") as p:
                    self.d.rename(levada)
                    self.d.mkdir()
                    (self.d / "de-outro").write_text("x\n")
                    p.send_signal(signal.SIGTERM)
                    erro = self.fim(p)
                    self.assertEqual(p.returncode, -signal.SIGTERM)
                self.assertIn("não é mais a pasta que criei, e não apaguei nada dela", erro)
                self.assertEqual(os.listdir(self.d), ["de-outro"])
                self.assertTrue((levada / "a3.lento").exists())
                shutil.rmtree(self.d)
        self.assertIn("a branch refs/heads/melhoria/n fica", erro)
        self.assertIn("melhoria/n", self.refs())

    def test_a_branch_que_andou_ou_esta_em_uso_fica(self):
        with self.preso("worktree", "npm") as p:
            self.git(self.d, *QUEM, "commit", "-q", "--allow-empty", "-m", "de outro")
            p.send_signal(signal.SIGTERM)
            erro = self.fim(p)
        self.assertIn("a branch refs/heads/melhoria/n fica", erro)
        self.assertIn("melhoria/n", self.refs())
        self.git(self.origem, "branch", "-q", "-D", "melhoria/n")
        with self.preso("worktree", "update-ref") as p:
            self.git(self.origem, "worktree", "add", "-q", str(self.wt / "outra"), "melhoria/n")
            p.send_signal(signal.SIGTERM)
            erro = self.fim(p)
        self.assertIn("a branch refs/heads/melhoria/n fica", erro)
        self.assertEqual(self.branch_de(self.wt / "outra"), "melhoria/n")
        self.assertEqual(self.git(self.wt / "outra", "status", "--porcelain").stdout, "")

    def test_a_branch_que_ja_existia_e_o_registro_de_outra_worktree_ficam(self):
        self.git(self.origem, "worktree", "add", "-q", "-b", "melhoria/v", str(self.wt / "vizinha"))
        antes = self.refs()
        self.parar("worktree", "npm")
        self.assertEqual(self.refs(), antes)
        self.assertEqual(self.git(self.wt / "vizinha", "status", "--porcelain").stdout, "")
        self.git(self.origem, "branch", "melhoria/n")
        r = self.copia(*self.args("worktree"))
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("melhoria/n", self.refs())

    def test_a_criacao_que_termina_fica_inteira(self):
        for modo in ("clone", "worktree"):
            with self.subTest(modo=modo):
                r = self.copia(*self.args(modo))
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertTrue((self.d / "a3.lento").exists())
                shutil.rmtree(self.d)

    def test_a_worktree_que_o_hook_reprova_sai_inteira(self):
        """O git sai com erro e deixa a pasta: o registro anotado prova que ela é desta chamada."""
        hook = self.origem / ".git" / "hooks" / "post-checkout"
        hook.parent.mkdir(exist_ok=True)
        hook.write_text("#!/bin/sh\nexit 1\n")
        hook.chmod(0o755)
        antes = self.refs()
        r = self.copia(*self.args("worktree"))
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertEqual((os.listdir(self.wt), self.refs()), ([], antes))
        self.assertEqual(self.git(self.origem, "worktree", "list").stdout.count("\n"), 1)

    def test_o_registro_antigo_do_mesmo_caminho_fica(self):
        """A worktree apagada à mão deixa o registro: o git recusa repetir o caminho, e o registro não é desta chamada."""
        self.git(self.origem, "worktree", "add", "-q", "-b", "melhoria/v", str(self.d))
        shutil.rmtree(self.d)
        r = self.copia(*self.args("worktree"))
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("a worktree falhou; apaguei a branch melhoria/n", r.stderr)
        self.assertNotIn("not a git repository", r.stderr)  # sem o registro, a gravação dos arquivos nem se tenta
        self.assertEqual((os.listdir(self.wt), os.listdir(self.origem / ".git" / "worktrees")), ([], ["n1"]))

    def test_o_destino_em_que_outra_criacao_esta_e_recusado(self):
        self.d.mkdir()
        fd = os.open(self.d, os.O_RDONLY)
        self.addCleanup(os.close, fd)
        fcntl.flock(fd, fcntl.LOCK_EX)
        antes = self.refs()
        for modo, rc in (("clone", 2), ("worktree", 1)):
            with self.subTest(modo=modo):
                r = self.copia(*self.args(modo))
                self.assertEqual(r.returncode, rc, r.stderr)
                self.assertIn("ou cria uma cópia ali agora", r.stderr)
                self.assertEqual((os.listdir(self.d), self.refs()), ([], antes))

    def test_o_clone_que_o_git_recusa_nao_deixa_a_pasta(self):
        self.d.parent.rmdir()
        r = self.copia("clone", str(self.d), "--branch", "melhoria/n", "--origem", str(self.fora / "nada"))
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertFalse(self.wt.exists())  # a de cima também nasceu nesta chamada

    def test_o_registro_antigo_do_mesmo_caminho_e_da_mesma_branch_fica(self):
        """Ele aponta para a pasta e está na branch de mesmo nome: só a saída do git o separa do desta chamada."""
        self.git(self.origem, "worktree", "add", "-q", "-b", "melhoria/n", str(self.d))
        shutil.rmtree(self.d)
        self.git(self.origem, "update-ref", "-d", "refs/heads/melhoria/n")
        r = self.copia(*self.args("worktree"))
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertEqual((os.listdir(self.wt), os.listdir(self.origem / ".git" / "worktrees")), ([], ["n1"]))


class EntradaFechada(BaseCriacao):
    """Sem a entrada padrão, a pasta abre no descritor 0, que é um descritor como os outros."""

    def test_a_criacao_termina(self):
        """S5: `clone` e `worktree` com a entrada padrão fechada, destino livre"""
        for modo in ("clone", "worktree"):
            with self.subTest(modo=modo):
                r = subprocess.run(["sh", "-c", 'exec "$@" <&-', "sh", "python3", *proc_legivel.programa(copia.BIN), *self.args(modo)],
                                   cwd=self.origem, env=self.env, capture_output=True, text=True, timeout=120)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertTrue((self.d / "a3.lento").exists())
                shutil.rmtree(self.d)

    def test_a_criacao_parada_se_desfaz(self):
        antes = self.refs()
        for modo in ("clone", "worktree"):
            with self.subTest(modo=modo), self.preso(modo, "npm", preexec_fn=lambda: os.close(0)) as p:
                p.send_signal(signal.SIGTERM)
                erro = self.fim(p)
                self.assertEqual((p.returncode, os.listdir(self.wt), self.refs()), (-signal.SIGTERM, [], antes), erro)


class DuasNoMesmoDestino(BaseCriacao):
    """A primeira `worktree` espera num ponto, outra criação entra no mesmo destino e termina, e a primeira segue ou para."""
    ANTES_DA_PASTA, COM_A_PASTA_VAZIA = "update-ref -m", "worktree add --no-checkout"

    def corrida(self, ponto, segunda, parar=False):
        """Devolve o código e a saída de erro da primeira, que está na branch melhoria/n."""
        solta, limpo = self.home.parent / "solta", dict(self.env, PATH=os.environ["PATH"])
        self.falso("git", f'case " $* " in *" {ponto} "*) : > {self.armado}; while [ ! -e {solta} ]; do sleep 0.05; done;; esac\n'
                          f'exec {shutil.which("git")} "$@"')
        with open(self.tela, "w") as tela, \
                subprocess.Popen(["python3", *proc_legivel.programa(copia.BIN), "worktree", str(self.d), "--branch", "melhoria/n"],
                                 cwd=self.origem, env=self.env, stdout=subprocess.DEVNULL, stderr=tela, start_new_session=True) as p:
            try:
                self.assertTrue(ate(self.armado.exists), "a primeira parada no ponto")
                r = subprocess.run(segunda, cwd=self.origem, env=limpo, capture_output=True, text=True, timeout=60)
                self.assertEqual(r.returncode, 0, r.stderr)
                if (self.d / ".git").exists():  # a segunda entrou aqui, não noutro lugar
                    (self.d / "de-outro").write_text("x\n")
                if parar:
                    p.send_signal(signal.SIGTERM)
                solta.touch()
                return self.fim(p), p.returncode
            finally:
                solta.touch()
                with contextlib.suppress(ProcessLookupError):
                    os.killpg(p.pid, signal.SIGKILL)

    def a_segunda_fica_inteira(self):
        self.assertEqual(os.listdir(self.origem / ".git" / "worktrees"), ["n1"])
        self.assertEqual(self.branch_de(self.d), "melhoria/outra")
        self.assertEqual(self.git(self.d, "status", "--porcelain").stdout, "?? de-outro\n")

    def pelo_git(self):
        return ["git", "worktree", "add", "-q", "-b", "melhoria/outra", str(self.d)]

    def pelo_forge(self):
        return ["python3", *proc_legivel.programa(copia.BIN), "worktree", str(self.d), "--branch", "melhoria/outra"]

    def recusa_e_nao_toca_na_outra(self, segunda):
        erro, rc = self.corrida(self.ANTES_DA_PASTA, segunda)
        self.assertEqual(rc, 1, erro)
        self.assertIn("outro processo ocupou", erro)
        self.a_segunda_fica_inteira()
        self.assertNotIn("melhoria/n\n", self.refs())

    def test_a_pasta_ocupada_por_outra_do_forge_e_recusada_e_fica(self):
        """S1: `worktree` A espera antes do `update-ref`; `worktree` B termina no mesmo destino; A segue"""
        self.recusa_e_nao_toca_na_outra(self.pelo_forge())

    def test_a_pasta_ocupada_pelo_git_puro_e_recusada_e_fica(self):
        """S3: a mesma espera, com B feita por `git worktree add`"""
        self.recusa_e_nao_toca_na_outra(self.pelo_git())

    def test_a_parada_antes_da_pasta_desfaz_so_a_branch_dela(self):
        """S2: a mesma espera, com SIGTERM em A"""
        erro, rc = self.corrida(self.ANTES_DA_PASTA, self.pelo_forge(), parar=True)
        self.assertEqual(rc, -signal.SIGTERM, erro)
        self.a_segunda_fica_inteira()
        self.assertNotIn("melhoria/n\n", self.refs())

    def test_com_a_pasta_travada_o_git_puro_que_entra_nela_fica(self):
        """O `git worktree add` não olha a trava: a pasta é da primeira, e o que há nela, da segunda.

        S4: A travou a pasta vazia e espera antes do `git worktree add`; B entra por `git worktree add` e grava um arquivo novo; A segue"""
        erro, rc = self.corrida(self.COM_A_PASTA_VAZIA, self.pelo_git())
        self.assertEqual(rc, 1, erro)
        self.a_segunda_fica_inteira()
        self.assertNotIn("melhoria/n\n", self.refs())

    def test_a_parada_com_a_pasta_travada_deixa_a_outra_e_diz(self):
        erro, rc = self.corrida(self.COM_A_PASTA_VAZIA, self.pelo_git(), parar=True)
        self.assertEqual(rc, -signal.SIGTERM, erro)
        self.assertIn("tem algo que não provo ser desta chamada, e não apaguei nada dela; a branch refs/heads/melhoria/n fica", erro)
        self.a_segunda_fica_inteira()

    def test_a_outra_na_mesma_branch_e_no_mesmo_destino_fica(self):
        """O outro usa a branch que a primeira acabou de criar: só a saída do git separa os dois registros."""
        for parar in (False, True):
            with self.subTest(parar=parar):
                erro, rc = self.corrida(self.COM_A_PASTA_VAZIA, ["git", "worktree", "add", "-q", str(self.d), "melhoria/n"], parar=parar)
                self.assertEqual(rc, -signal.SIGTERM if parar else 1, erro)
                self.assertIn("a branch refs/heads/melhoria/n fica", erro)
                self.assertEqual((os.listdir(self.origem / ".git" / "worktrees"), self.branch_de(self.d)), (["n1"], "melhoria/n"))
                self.assertEqual(self.git(self.d, "status", "--porcelain").stdout, "?? de-outro\n")
                (self.falsos / "git").unlink()
                self.git(self.origem, "worktree", "remove", "--force", str(self.d))
                self.git(self.origem, "branch", "-q", "-D", "melhoria/n")
                self.armado.unlink()
                (self.home.parent / "solta").unlink()

    def test_a_worktree_de_outro_lugar_na_branch_desta_chamada_fica(self):
        outra = self.wt / "outra"
        erro, rc = self.corrida(self.COM_A_PASTA_VAZIA, ["git", "worktree", "add", "-q", str(outra), "melhoria/n"], parar=True)
        self.assertEqual(rc, -signal.SIGTERM, erro)
        self.assertIn("a branch refs/heads/melhoria/n fica", erro)
        self.assertEqual((os.listdir(self.wt), self.branch_de(outra)), (["outra"], "melhoria/n"))
        self.assertEqual(self.git(outra, "status", "--porcelain").stdout, "")


class Pasta(unittest.TestCase):
    """A `Criacao` no processo, numa pasta temporária: os momentos que o processo de verdade não deixa escolher."""

    def setUp(self):
        self.casa = Path(self.enterContext(copia.tempfile.TemporaryDirectory())).resolve()
        self.d = self.casa / "n1"
        self.criada = MOD.Criacao(str(self.d))

    def abrir(self, criada=None):
        tela = io.StringIO()
        with redirect_stderr(tela):
            return (criada or self.criada).abrir(), tela.getvalue()

    def test_a_ocupada_por_outro_antes_de_abrir_e_recusada_e_fica(self):
        self.d.mkdir()
        (self.d / "de-outro").write_text("x\n")
        rc, erro = self.abrir()
        self.assertEqual(rc, 2)
        self.assertIn("outro processo ocupou", erro)
        self.assertEqual((self.criada.desfazer(), os.listdir(self.d)), ("", ["de-outro"]))

    def test_duas_criacoes_no_mesmo_destino_a_segunda_recusa_e_nao_apaga(self):
        segunda = MOD.Criacao(str(self.d))
        self.assertIsNone(self.abrir()[0])
        self.assertEqual(self.abrir(segunda)[0], 2)
        self.assertEqual(segunda.desfazer(), "")
        self.assertTrue(self.d.is_dir())

    def test_o_git_que_falha_nao_leva_o_que_outro_pos_ali(self):
        self.abrir()
        (self.d / "de-outro").write_text("x\n")
        self.assertEqual(self.criada.desfazer(git_falhou=True), "")
        self.assertEqual(os.listdir(self.d), ["de-outro"])

    def test_a_pasta_que_o_git_ja_apagou_nao_e_falha(self):
        self.abrir()
        self.d.rmdir()
        self.assertEqual(self.criada.desfazer(git_falhou=True), "")

    def test_sem_a_lista_das_worktrees_a_branch_fica(self):
        self.criada.branch = ("refs/heads/n", "0" * 40)
        with mock.patch.object(MOD, "ler", side_effect=lambda cmd: (int("list" in cmd), "")) as ler:
            self.assertIn("a branch refs/heads/n fica", self.criada.desfazer())
        self.assertEqual([c.args[0][1] for c in ler.call_args_list], ["worktree"])

    def test_dois_sinais_juntos_desfazem_uma_vez_e_com_os_outros_adiados(self):
        """Os dois chegam antes de o primeiro ser tratado: o segundo não derruba o desfazer, nem o git que ele abre."""
        roteiro = f"""import signal, sys
sys.path.insert(0, {str(Path(__file__).resolve().parent)!r})
from apoio_carregar import carregar
m = carregar("forge_copia_dois_sinais", {str(copia.BIN)!r})
desfazer = m.Criacao.desfazer
def olhar(self):
    print(set(m.SINAIS) <= signal.pthread_sigmask(signal.SIG_BLOCK, ()), flush=True)
    return desfazer(self)
m.Criacao.desfazer = olhar
with m.parada(), m.inteira({str(self.d)!r}) as criada:
    criada.abrir()
    with m.sem_sinal():
        signal.raise_signal(signal.SIGTERM)
        signal.raise_signal(signal.SIGHUP)
"""
        r = subprocess.run([sys.executable, "-B", "-I", "-c", roteiro], capture_output=True, text=True, timeout=60)
        self.assertIn(-r.returncode, (signal.SIGTERM, signal.SIGHUP), r.stderr)
        self.assertEqual((r.stdout, "Traceback" in r.stderr), ("True\n", False), r.stderr)
        self.assertFalse(self.d.exists())

    def test_o_que_nao_sai_e_dito_e_segura_a_branch(self):
        self.abrir()
        (self.d / "x").write_text("x\n")
        self.criada.branch, self.criada.registro = ("refs/heads/n", "0" * 40), "/nada/worktrees/n1"
        with mock.patch.object(MOD.shutil, "rmtree"), mock.patch.object(MOD.time, "sleep"), mock.patch.object(MOD, "ler") as ler:
            ficou = self.criada.desfazer()
        self.assertIn("não consegui apagar tudo", ficou)
        self.assertIn("a branch refs/heads/n fica", ficou)
        ler.assert_not_called()  # a branch não se apaga

    def test_o_que_ainda_se_grava_no_meio_tambem_sai(self):
        self.abrir()
        apagar, vezes = shutil.rmtree, []

        def rmtree(*a, **k):
            apagar(*a, **k)
            vezes.append(1)
            if len(vezes) < 3:
                (self.d / "tarde").write_text("x\n")
        with mock.patch.object(MOD.shutil, "rmtree", rmtree):
            self.assertEqual(self.criada.desfazer(), "")
        self.assertFalse(self.d.exists())

    def test_a_trava_e_da_pasta_e_o_filho_nao_a_herda(self):
        self.abrir()
        fd = os.open(self.d, os.O_RDONLY)
        self.addCleanup(os.close, fd)
        with self.assertRaises(BlockingIOError):
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        self.assertFalse(os.get_inheritable(self.criada.fd))

    def test_o_sinal_no_meio_da_nota_espera_o_fim_dela(self):
        with self.assertRaises(MOD.Parada), mock.patch.object(MOD.os, "kill"), mock.patch.object(MOD.signal, "SIG_DFL", signal.SIG_IGN):
            antes = signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(MOD.Parada()))
            self.addCleanup(signal.signal, signal.SIGTERM, antes)
            nota = []
            with MOD.sem_sinal():
                signal.raise_signal(signal.SIGTERM)
                nota.append("feita")
        self.assertEqual(nota, ["feita"])


if __name__ == "__main__":
    unittest.main()
