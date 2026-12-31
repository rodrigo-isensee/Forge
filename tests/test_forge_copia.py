"""bin/forge-copia: a cópia de trabalho só nasce dentro de ~/.forge-contrib; fora dela, recusa."""
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import proc_legivel  # noqa: E402
from ambiente_git import remoto_sem_manutencao, sem_manutencao  # noqa: E402
from apoio_carregar import carregar  # noqa: E402

BIN = Path(__file__).resolve().parent.parent / "bin" / "forge-copia"


def versionar(git, pasta, caminho=".githooks/pre-push"):
    """Commit na branch corrente de `pasta`, pelo `git` do teste, com um hook que deixa a marca `rodou` na raiz da cópia em que roda."""
    hook = pasta / caminho
    hook.parent.mkdir(exist_ok=True)
    hook.write_text("#!/bin/sh\ntouch rodou\n")
    hook.chmod(0o755)
    git(pasta, "add", caminho)
    git(pasta, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "hooks")


class Base(unittest.TestCase):
    def setUp(self):
        proc_legivel.ligar(self)
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.home = Path(t.name).resolve() / "home"
        self.pasta = self.home / ".forge-contrib"
        self.pasta.mkdir(parents=True)
        self.fora = Path(t.name).resolve() / "fora"
        self.fora.mkdir()
        self.casa = {"HOME": str(self.home), "XDG_STATE_HOME": str(self.home / ".local" / "state")}  # a trava nunca é a da máquina (AR-4)
        self.env = sem_manutencao({**os.environ, **self.casa, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"})
        self.origem = self.pasta / "origem"
        self.git(self.pasta, "init", "-q", "-b", "develop", str(self.origem))
        self.git(self.origem, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "i")
        self.git(self.origem, "remote", "add", "origin", str(self.origem))  # sem remoto, o git nem tentaria rastrear
        self.git(self.origem, "update-ref", "refs/remotes/origin/develop", "HEAD")

    def git(self, cwd, *a):
        return subprocess.run(["git", *a], cwd=cwd, env=self.env, capture_output=True, text=True, check=True)

    def copia(self, *a, cwd=None):
        return subprocess.run(["python3", *proc_legivel.programa(BIN), *a], cwd=cwd or self.origem, env=self.env, capture_output=True, text=True)

    def branch_de(self, d):
        return self.git(d, "branch", "--show-current").stdout.strip()


class Cria(Base):
    def test_clone_dentro_cria_branch_a_partir_da_base_sem_rastreio(self):
        d = self.pasta / "c1"
        r = self.copia("clone", str(d), "--branch", "melhoria/x", "--origem", str(self.origem))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.branch_de(d), "melhoria/x")
        self.assertEqual(self.git(d, "rev-parse", "HEAD").stdout, self.git(d, "rev-parse", "origin/develop").stdout)
        cfg = subprocess.run(["git", "config", "--get", "branch.melhoria/x.remote"], cwd=d, env=self.env, capture_output=True)
        self.assertNotEqual(cfg.returncode, 0)  # --no-track: sem upstream

    def test_clone_com_base_que_nao_existe_falha_com_1(self):
        r = self.copia("clone", str(self.pasta / "c3"), "--branch", "melhoria/x", "--origem", str(self.origem), "--base", "origin/nada")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertFalse((self.pasta / "c3").exists(), "COPIA-BASE: a cópia sem base não fica na branch padrão")
        self.assertIn("apaguei a cópia", r.stderr)

    def commit_em(self, branch):
        """Commit novo na origem, na branch dada (criada se falta); devolve o sha."""
        self.git(self.origem, "switch", "-q", "-C", branch)
        self.git(self.origem, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", branch)
        return self.git(self.origem, "rev-parse", "HEAD").stdout.strip()

    def test_clone_que_nasce_na_main_aceita_base_sem_origin(self):
        dev = self.git(self.origem, "rev-parse", "develop").stdout.strip()
        main = self.commit_em("main")  # a origem fica na main: o clone nasce nela e `develop` local não existe
        d = self.pasta / "c4"
        r = self.copia("clone", str(d), "--branch", "melhoria/x", "--origem", str(self.origem), "--base", "develop")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.branch_de(d), "melhoria/x")
        head = self.git(d, "rev-parse", "HEAD").stdout.strip()
        self.assertEqual(head, dev)
        self.assertNotEqual(head, main)

    def test_branch_que_ja_existe_no_remoto_parte_do_head_dela(self):
        remoto = self.commit_em("melhoria/x")
        self.git(self.origem, "switch", "-q", "develop")
        d = self.pasta / "c5"
        r = self.copia("clone", str(d), "--branch", "melhoria/x", "--origem", str(self.origem))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.branch_de(d), "melhoria/x")
        self.assertEqual(self.git(d, "rev-parse", "HEAD").stdout.strip(), remoto)
        self.assertIn("já existe no remoto", r.stderr)
        cfg = subprocess.run(["git", "config", "--get", "branch.melhoria/x.remote"], cwd=d, env=self.env, capture_output=True)
        self.assertNotEqual(cfg.returncode, 0)  # --no-track: sem upstream

    def test_branch_do_remoto_com_base_curta_nasce_no_head_dela_e_diz_o_sha(self):
        """v0481 E14.33: origem na main, --base develop e a branch já no remoto: nasce no head remoto e diz o sha."""
        remoto = self.commit_em("melhoria/y")
        self.commit_em("main")
        d = self.pasta / "c8"
        r = self.copia("clone", str(d), "--branch", "melhoria/y", "--origem", str(self.origem), "--base", "develop")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.git(d, "rev-parse", "HEAD").stdout.strip(), remoto)
        self.assertIn(f"criei melhoria/y em {remoto} (de origin/melhoria/y)", r.stderr)

    def test_clone_pela_base_diz_o_sha_dela(self):
        dev = self.git(self.origem, "rev-parse", "develop").stdout.strip()
        self.commit_em("main")  # o clone nasce na main: `develop` só existe como origin/develop
        r = self.copia("clone", str(self.pasta / "c9"), "--branch", "melhoria/z", "--origem", str(self.origem), "--base", "develop")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f"criei melhoria/z em {dev} (de origin/develop)", r.stderr)

    def test_base_curta_que_nao_resolve_falha_fechado_sem_clone(self):
        d = self.pasta / "c10"
        r = self.copia("clone", str(d), "--branch", "melhoria/x", "--origem", str(self.origem), "--base", "nada")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertFalse(d.exists(), "base que não resolve: o clone não fica")
        self.assertNotIn("forge-copia: criei", r.stderr)

    def test_clone_que_falha_sai_1_antes_de_procurar_a_base(self):
        r = self.copia("clone", str(self.pasta / "c7"), "--branch", "melhoria/x", "--origem", str(self.fora / "nada"))
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertNotIn("não criei", r.stderr)

    def test_switch_que_falha_apaga_a_copia(self):
        d = self.pasta / "c6"
        r = self.copia("clone", str(d), "--branch", "develop/x", "--origem", str(self.origem))  # `develop` no clone impede `develop/x`
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertFalse(d.exists())
        self.assertIn("o git switch falhou a partir de origin/develop", r.stderr)  # FORGE-COPIA-MENSAGEM: a ref tentada

    def test_mensagem_sem_ponto_cita_as_refs_tentadas_sem_origin_duplicado(self):
        r = self.copia("clone", str(self.pasta / "m2"), "--branch", "melhoria/x", "--origem", str(self.origem), "--base", "origin/nada")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("nenhuma destas refs existe no clone: origin/melhoria/x, origin/nada;", r.stderr)
        self.assertNotIn("origin/origin/", r.stderr)
        r = self.copia("clone", str(self.pasta / "m3"), "--branch", "melhoria/x", "--origem", str(self.origem), "--base", "nada")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("refs existe no clone: origin/melhoria/x, nada, origin/nada;", r.stderr)

    def test_worktree_dentro_cria_a_branch(self):
        d = self.pasta / "wt" / "w1"
        r = self.copia("worktree", str(d), "--branch", "melhoria/w", "--base", "origin/develop")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.branch_de(d), "melhoria/w")
        cfg = subprocess.run(["git", "config", "--get", "branch.melhoria/w.remote"], cwd=d, env=self.env, capture_output=True)
        self.assertNotEqual(cfg.returncode, 0)  # --no-track: sem upstream


class Revisao(Base):
    """COPIA-REVISAO: o clone do revisor nasce no head remoto da branch, sem upstream e sem cair na base."""

    def test_clone_de_revisao_parte_do_head_remoto_sem_upstream(self):
        self.git(self.origem, "switch", "-q", "-c", "melhoria/r")
        self.git(self.origem, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "r")
        remoto = self.git(self.origem, "rev-parse", "HEAD").stdout.strip()
        self.git(self.origem, "switch", "-q", "develop")
        d = self.pasta / "x-rev"
        r = self.copia("clone", str(d), "--branch", "melhoria/r", "--origem", str(self.origem), "--revisao")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.branch_de(d), "melhoria/r")
        self.assertEqual(self.git(d, "rev-parse", "HEAD").stdout.strip(), remoto)
        cfg = subprocess.run(["git", "config", "--get", "branch.melhoria/r.remote"], cwd=d, env=self.env, capture_output=True)
        self.assertNotEqual(cfg.returncode, 0)

    def test_branch_fora_do_remoto_nao_cai_na_base(self):
        d = self.pasta / "y-rev"
        r = self.copia("clone", str(d), "--branch", "melhoria/nao-existe", "--origem", str(self.origem), "--revisao")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertFalse(d.exists())
        self.assertIn("nenhuma destas refs existe no clone: origin/melhoria/nao-existe;", r.stderr)
        self.assertNotIn("origin/develop", r.stderr)

    def test_worktree_de_revisao_e_recusada(self):
        d = self.pasta / "wt" / "w-rev"
        r = self.copia("worktree", str(d), "--branch", "melhoria/w", "--revisao")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("--revisao é só do clone", r.stderr)
        self.assertFalse(d.exists())


class LigaHooks(Base):
    """COPIA-LIGA-HOOKS (v052 E900.678): o clone de um repositório com .githooks nasce com eles ligados, só na config dele."""

    def setUp(self):
        super().setUp()
        self.config_global = self.home / "gitconfig"
        self.config_global.touch()
        self.env["GIT_CONFIG_GLOBAL"] = str(self.config_global)

    def clonar(self, *extra, branch="melhoria/h", hook=".githooks/pre-push"):
        if hook:
            versionar(self.git, self.origem, hook)
        d = self.pasta / "wt" / "h"
        r = self.copia("clone", str(d), "--branch", branch, "--origem", str(self.origem), *extra)
        self.assertEqual(r.returncode, 0, r.stderr)
        return d, r.stderr

    def valor(self, d):
        """Os valores de core.hooksPath na config da própria cópia."""
        return [linha.split()[-1] for linha in (d / ".git" / "config").read_text().splitlines() if "hooksPath" in linha]

    def assertAvisa(self, d, saida, motivo):
        self.assertEqual(self.valor(d), [])
        self.assertIn(motivo, saida)
        self.assertIn(f"git -C {d} config core.hooksPath .githooks", saida)
        self.assertNotIn("liguei os hooks", saida)

    def test_clone_nasce_com_os_hooks_ligados_e_o_envio_os_roda(self):
        antes =self.config_global.read_bytes(), (self.origem / ".git" / "config").read_bytes()
        d, saida = self.clonar()
        self.assertEqual(self.valor(d), [".githooks"])
        self.assertIn("liguei os hooks do repositório nesta cópia (core.hooksPath=.githooks)", saida)
        self.assertEqual((self.config_global.read_bytes(), (self.origem / ".git" / "config").read_bytes()), antes)
        self.git(d, "push", "-q", "origin", "melhoria/h")
        self.assertTrue((d / "rodou").exists(), "o pre-push versionado não rodou no envio")

    def test_sem_a_pasta_no_commit_avisa_e_a_copia_segue(self):
        self.assertAvisa(*self.clonar(hook=None), "não tem a pasta .githooks")

    def test_githooks_que_nao_e_pasta_nao_liga(self):
        self.assertAvisa(*self.clonar(hook=".githooks"), "não tem a pasta .githooks")  # um arquivo comum com o nome da pasta

    def test_hooks_da_config_do_usuario_nao_sao_trocados(self):
        self.config_global.write_text("[core]\n\thooksPath = /outra/ferramenta\n")
        self.assertAvisa(*self.clonar(), "já vem da sua config")

    def test_config_do_usuario_que_ja_liga_os_do_repositorio_e_dita(self):
        self.config_global.write_text("[core]\n\thooksPath = ./.githooks/\n")  # a mesma pasta, noutra escrita
        d, saida = self.clonar()
        self.assertEqual(self.valor(d), [])
        self.assertIn("os hooks do repositório já rodam nesta cópia", saida)
        self.assertNotIn("a cópia está sem os hooks", saida)
        self.git(d, "push", "-q", "origin", "melhoria/h")
        self.assertTrue((d / "rodou").exists(), "a saída diz que os hooks rodam, e o pre-push não rodou")

    def test_gravacao_que_falha_avisa_e_a_copia_segue(self):
        falso = self.fora / "git"
        falso.write_text(f'#!/bin/sh\n[ "$1 $2" = "config --file" ] && exit 4\nexec {shutil.which("git")} "$@"\n')
        falso.chmod(0o755)
        self.env["PATH"] = f"{self.fora}:{self.env['PATH']}"
        self.assertAvisa(*self.clonar(), "o git não gravou a config da cópia")

    def test_copia_de_revisao_nasce_sem_os_hooks_da_branch(self):
        self.git(self.origem, "switch", "-q", "-c", "melhoria/r")
        versionar(self.git, self.origem)
        self.git(self.origem, "switch", "-q", "develop")
        d, saida = self.clonar("--revisao", branch="melhoria/r", hook=None)
        self.assertEqual(self.valor(d), [])
        self.assertIn("cópia de revisão: não liguei os hooks", saida)
        self.git(d, "push", "-q", "origin", "HEAD:refs/heads/melhoria/r2")
        self.assertFalse((d / "rodou").exists(), "o envio do revisor rodou o hook da branch")


class Recusa(Base):
    def recusado(self, destino, *extra):
        r = self.copia("worktree", str(destino), "--branch", "melhoria/z", "--base", "origin/develop", *extra)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("recusado", r.stderr)
        return r

    def test_fora_da_pasta(self):
        self.recusado(self.fora / "w")
        self.assertFalse((self.fora / "w").exists())

    def test_com_ponto_ponto_mesmo_voltando_para_dentro(self):
        self.recusado(f"{self.pasta}/x/../y")

    def test_por_link_simbolico(self):
        (self.pasta / "atalho").symlink_to(self.fora)
        self.recusado(self.pasta / "atalho" / "w")
        self.assertFalse((self.fora / "w").exists())

    def test_a_propria_pasta_liberada(self):
        self.recusado(self.pasta)

    def test_prefixo_parecido_nao_vale(self):
        irmao = self.home / ".forge-contrib-outro"
        irmao.mkdir()
        self.recusado(irmao / "w")

    def test_a_pasta_liberada_vazia_tambem_e_recusada(self):
        vazia = self.home / ".forge-contrib"
        for item in list(vazia.iterdir()):
            item.rename(self.fora / item.name)
        r = self.copia("worktree", str(vazia), "--branch", "melhoria/z", cwd=self.fora / "origem")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("própria pasta", r.stderr)

    def test_destino_ocupado(self):
        (self.pasta / "ocupado").mkdir()
        (self.pasta / "ocupado" / "a").write_text("x")
        self.recusado(self.pasta / "ocupado")

    def test_branch_ou_base_com_cara_de_opcao(self):
        r = self.copia("worktree", str(self.pasta / "w"), "--branch=--detach", "--base", "origin/develop")
        self.assertEqual(r.returncode, 2, r.stderr)
        r = self.copia("worktree", str(self.pasta / "w"), "--branch", "melhoria/q", "--base=--orphan")
        self.assertEqual(r.returncode, 2, r.stderr)

    def test_clone_sem_origem(self):
        r = self.copia("clone", str(self.pasta / "c"), "--branch", "melhoria/q")
        self.assertEqual(r.returncode, 2, r.stderr)

    def test_origem_com_cara_de_opcao(self):
        r = self.copia("clone", str(self.pasta / "c"), "--branch", "melhoria/q", "--origem=--upload-pack=x")
        self.assertEqual(r.returncode, 2, r.stderr)

    def test_nome_de_branch_invalido(self):
        r = self.copia("worktree", str(self.pasta / "w"), "--branch", "a..b")
        self.assertEqual(r.returncode, 2, r.stderr)


class Instalar(Base):
    """--instalar com stack falsa (pacote em raiz temporária, sem rede): roda o comando declarado dentro da cópia."""

    def pacote(self, spec, detecta_em=None):
        raiz = self.fora / "raiz"
        (raiz / "bin").mkdir(parents=True)
        (raiz / "bin" / "forge-copia").write_text(BIN.read_text())
        (raiz / "bin" / "forge_disco.py").write_text((BIN.parent / "forge_disco.py").read_text())
        (raiz / "stacks" / "falsa").mkdir(parents=True)
        (raiz / "stacks" / "falsa" / "instalar.json").write_text(spec if isinstance(spec, str) else json.dumps(spec))
        self.bin = raiz / "bin" / "forge-copia"
        if detecta_em:
            (self.origem / detecta_em).write_text("x")
            self.git(self.origem, "add", detecta_em)
            self.git(self.origem, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "d")
            self.git(self.origem, "update-ref", "refs/remotes/origin/develop", "HEAD")

    def roda(self, destino, *extra):
        return subprocess.run(["python3", "-I", str(self.bin), "clone", str(destino), "--branch", "melhoria/i", "--origem", str(self.origem), *extra],
                              cwd=self.origem, env=self.env, capture_output=True, text=True)

    def test_roda_o_comando_declarado_dentro_da_copia(self):
        self.pacote({"detecta": ["marca.txt"], "comandos": [["sh", "-c", "pwd > instalado.txt"]]}, "marca.txt")
        d = self.pasta / "i1"
        r = self.roda(d, "--instalar")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(Path((d / "instalado.txt").read_text().strip()).resolve(), d.resolve())

    def test_sem_pasta_de_stacks_avisa_e_sai_0(self):
        self.pacote({"detecta": ["marca.txt"], "comandos": [["sh", "-c", "touch instalado.txt"]]}, "marca.txt")
        shutil.rmtree(self.bin.parent.parent / "stacks")
        r = self.roda(self.pasta / "i9", "--instalar")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("nenhuma stack detectada", r.stderr)

    def test_pacote_sem_instalar_json_e_ignorado(self):
        self.pacote({"detecta": ["marca.txt"], "comandos": [["sh", "-c", "touch instalado.txt"]]}, "marca.txt")
        (self.bin.parent.parent / "stacks" / "sem").mkdir()
        r = self.roda(self.pasta / "i10", "--instalar")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((self.pasta / "i10" / "instalado.txt").exists())

    def test_worktree_tambem_instala(self):
        self.pacote({"detecta": ["marca.txt"], "comandos": [["sh", "-c", "touch instalado.txt"]]}, "marca.txt")
        d = self.pasta / "wt" / "i8"
        r = subprocess.run(["python3", "-I", str(self.bin), "worktree", str(d), "--branch", "melhoria/i8", "--instalar"],
                           cwd=self.origem, env=self.env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((d / "instalado.txt").exists())

    def test_sem_a_opcao_nao_instala(self):
        self.pacote({"detecta": ["marca.txt"], "comandos": [["sh", "-c", "touch instalado.txt"]]}, "marca.txt")
        self.assertEqual(self.roda(self.pasta / "i2").returncode, 0)
        self.assertFalse((self.pasta / "i2" / "instalado.txt").exists())

    def test_stack_nao_detectada_avisa_e_sai_0(self):
        self.pacote({"detecta": ["marca.txt"], "comandos": [["sh", "-c", "touch instalado.txt"]]})
        r = self.roda(self.pasta / "i3", "--instalar")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("nenhuma stack detectada", r.stderr)
        self.assertFalse((self.pasta / "i3" / "instalado.txt").exists())

    def test_comando_que_falha_sai_1_e_diz_qual(self):
        self.pacote({"detecta": ["marca.txt"], "comandos": [["sh", "-c", "exit 3"]]}, "marca.txt")
        r = self.roda(self.pasta / "i4", "--instalar")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("rc=3", r.stderr)

    def test_comando_ausente_sai_1_com_mensagem(self):
        self.pacote({"detecta": ["marca.txt"], "comandos": [["gerenciador-que-nao-existe", "install"]]}, "marca.txt")
        r = self.roda(self.pasta / "i5", "--instalar")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("indisponível", r.stderr)

    def test_falha_interrompe_os_comandos_seguintes(self):
        self.pacote({"detecta": ["marca.txt"], "comandos": [["sh", "-c", "exit 1"], ["sh", "-c", "touch depois.txt"]]}, "marca.txt")
        self.roda(self.pasta / "i6", "--instalar")
        self.assertFalse((self.pasta / "i6" / "depois.txt").exists())

    def test_spec_invalida_sai_1(self):
        for spec in ("nao e json", {"detecta": ["marca.txt"], "comandos": ["sh -c touch x"]}, {"comandos": []},
                     {"detecta": "marca.txt", "comandos": [["sh", "-c", "true"]]}):
            self.pacote(spec, "marca.txt")
            r = self.roda(self.pasta / "i7", "--instalar")
            self.assertEqual(r.returncode, 1, r.stderr)
            self.assertIn("inválido", r.stderr)
            shutil.rmtree(self.pasta / "i7", ignore_errors=True)
            shutil.rmtree(self.fora / "raiz")

    def test_nao_afrouxa_a_recusa_de_pasta(self):
        self.pacote({"detecta": ["marca.txt"], "comandos": [["sh", "-c", "touch instalado.txt"]]}, "marca.txt")
        r = self.roda(self.fora / "c", "--instalar")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertFalse((self.fora / "c").exists())

    def test_instalacao_roda_sem_credencial_no_ambiente(self):
        self.pacote({"detecta": ["marca.txt"], "comandos": [["sh", "-c", "env > ambiente.txt"]]}, "marca.txt")
        cred = {n: "f" for n in ("GH_TOKEN", "GITHUB_TOKEN", "GH_ENTERPRISE_TOKEN", "GITHUB_ENTERPRISE_TOKEN", "GIT_ASKPASS", "SSH_AUTH_SOCK")}
        self.env.update({**cred, "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "user.name", "GIT_CONFIG_VALUE_0": "v"})
        d = self.pasta / "i11"
        r = self.roda(d, "--instalar")
        self.assertEqual(r.returncode, 0, r.stderr)
        nomes = {l.split("=", 1)[0] for l in (d / "ambiente.txt").read_text().splitlines()}
        self.assertIn("HOME", nomes)
        for n in (*cred, "GIT_CONFIG_COUNT", "GIT_CONFIG_KEY_0", "GIT_CONFIG_VALUE_0"):
            self.assertNotIn(n, nomes)

    def test_instalacao_tira_config_injetada_e_nomes_de_segredo(self):
        self.pacote({"detecta": ["marca.txt"], "comandos": [["sh", "-c", "env > ambiente.txt"]]}, "marca.txt")
        falsas = ("GIT_CONFIG_PARAMETERS", "FOO_TOKEN", "bar_secret_x", "MEU_PASSWORD", "TOKEN")
        self.env.update({n: "f" for n in falsas}, MINHA_VAR="ok", GIT_CONFIG_PARAMETERS="'user.name'='f'")  # formato válido do git
        d = self.pasta / "i13"
        self.assertEqual(self.roda(d, "--instalar").returncode, 0)
        nomes = {l.split("=", 1)[0] for l in (d / "ambiente.txt").read_text().splitlines()}
        self.assertIn("MINHA_VAR", nomes)
        for n in falsas:
            self.assertNotIn(n, nomes)

    def test_ambiente_da_instalacao_mantem_o_resto(self):
        self.pacote({"detecta": ["marca.txt"], "comandos": [["sh", "-c", 'echo "$MINHA_VAR" > v.txt']]}, "marca.txt")
        self.env["MINHA_VAR"] = "ok"
        d = self.pasta / "i12"
        self.assertEqual(self.roda(d, "--instalar").returncode, 0)
        self.assertEqual((d / "v.txt").read_text().strip(), "ok")

    def test_pacotes_reais_declaram_instalar_valido(self):
        stacks = list((BIN.parent.parent / "stacks").iterdir())
        self.assertGreaterEqual(len(stacks), 2)
        for stack in stacks:
            spec = json.loads((stack / "instalar.json").read_text())
            self.assertIsInstance(spec["detecta"], list, stack.name)
            self.assertTrue(spec["detecta"] and spec["comandos"], stack.name)
            self.assertTrue(all(isinstance(c, list) and c and all(isinstance(x, str) for x in c) for c in spec["comandos"]), stack.name)

    def test_todo_instalar_json_usa_modo_congelado_ou_hash_e_detecta_o_lockfile(self):
        for stack in (BIN.parent.parent / "stacks").iterdir():
            spec = json.loads((stack / "instalar.json").read_text())
            self.assertTrue(all("lock" in f for f in spec["detecta"]), f"{stack.name}: detecta tem de apontar o lockfile")
            todos = spec["comandos"] + [c for lista in spec.get("por_lockfile", {}).values() for c in lista]  # C5
            instala = [c for c in todos if "install" in c or c[:2] == ["npm", "ci"]]
            self.assertTrue(instala, stack.name)
            for c in instala:
                if c[0] == "pnpm" or c[0] == "npm":
                    self.assertTrue("--frozen-lockfile" in c or c[:2] == ["npm", "ci"], f"{stack.name}: {c}")
                    if c[:2] == ["npm", "ci"]:
                        self.assertIn("--ignore-scripts", c, stack.name)  # npm roda os scripts das dependências por padrão
                else:
                    self.assertTrue("--no-deps" in c or "--require-hashes" in c, f"{stack.name}: {c}")
                    if "-r" in c:
                        self.assertIn("--require-hashes", c, stack.name)
                        self.assertIn("--no-deps", c, stack.name)
                    else:
                        self.assertIn("--no-deps", c, stack.name)  # pacote local sem resolver dependência


PWD_C5 = ["sh", "-c", "pwd > instalado.txt"]


class Subpasta(Base):
    """C5 do COPIA-LEVE-DISCO: o lockfile na raiz ou numa subpasta direta e a instalação nela; ataques: link (para fora ou mais
    fundo), dois lockfiles (ordem fixa: raiz, subpastas em ordem alfabética, ordem de `detecta`) e nome de pasta com shell."""
    pacote = Instalar.pacote
    roda = Instalar.roda

    def arquivos(self, *caminhos, links=()):
        """Cria os lockfiles (e os links, pares caminho -> alvo) na origem e os commita na develop."""
        for c in caminhos:
            (self.origem / c).parent.mkdir(parents=True, exist_ok=True)
            (self.origem / c).write_text("x")
        for c, alvo in links:
            (self.origem / c).parent.mkdir(parents=True, exist_ok=True)
            os.symlink(alvo, self.origem / c)
        self.git(self.origem, "add", "-A")
        self.git(self.origem, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "lock")
        self.git(self.origem, "update-ref", "refs/remotes/origin/develop", "HEAD")

    def instala(self, nome, spec=None):
        self.pacote(spec or {"detecta": ["marca.lock"], "comandos": [PWD_C5]})
        d = self.pasta / nome
        r = self.roda(d, "--instalar")
        return d, r

    def test_lockfile_em_subpasta_instala_nela(self):
        self.arquivos("web/marca.lock")
        d, r = self.instala("s1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(Path((d / "web" / "instalado.txt").read_text().strip()).resolve(), (d / "web").resolve())
        self.assertFalse((d / "instalado.txt").exists())

    def test_raiz_vem_antes_da_subpasta_e_avisa_a_ignorada(self):
        self.arquivos("marca.lock", "web/marca.lock")
        d, r = self.instala("s2")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((d / "instalado.txt").exists())
        self.assertFalse((d / "web" / "instalado.txt").exists())
        self.assertIn("ignorei web/marca.lock", r.stderr)

    def test_duas_subpastas_instala_so_na_primeira_em_ordem_alfabetica(self):
        self.arquivos("b/marca.lock", "a/marca.lock")
        d, r = self.instala("s3")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((d / "a" / "instalado.txt").exists())
        self.assertFalse((d / "b" / "instalado.txt").exists())
        self.assertIn("ignorei b/marca.lock", r.stderr)

    def test_subpasta_que_e_link_para_fora_nao_instala(self):
        (self.fora / "ext").mkdir()
        (self.fora / "ext" / "marca.lock").write_text("x")
        self.arquivos(links=[("web", str(self.fora / "ext"))])
        d, r = self.instala("s4")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("nenhuma stack detectada", r.stderr)
        self.assertFalse((self.fora / "ext" / "instalado.txt").exists())

    def test_subpasta_link_para_mais_fundo_nao_instala(self):
        self.arquivos("pacotes/x/marca.lock", links=[("web", "pacotes/x")])
        d, r = self.instala("s5")
        self.assertIn("nenhuma stack detectada", r.stderr)
        self.assertFalse((d / "pacotes" / "x" / "instalado.txt").exists())

    def test_lockfile_que_e_link_nao_conta(self):
        (self.fora / "marca.lock").write_text("x")
        self.arquivos(links=[("web/marca.lock", str(self.fora / "marca.lock")), ("marca.lock", str(self.fora / "marca.lock"))])
        d, r = self.instala("s6")
        self.assertIn("nenhuma stack detectada", r.stderr)
        self.assertFalse((d / "web" / "instalado.txt").exists() or (d / "instalado.txt").exists())

    def test_nome_de_pasta_com_shell_nao_executa(self):
        nome = "$(touch pwned);touch pwned2"
        self.arquivos(f"{nome}/marca.lock")
        d, r = self.instala("s7")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((d / nome / "instalado.txt").exists())
        for pasta in (d, d / nome, self.origem):
            self.assertFalse((pasta / "pwned").exists() or (pasta / "pwned2").exists(), pasta)

    def test_comandos_por_lockfile_e_ordem_de_detecta(self):
        spec = {"detecta": ["a.lock", "b.lock"], "comandos": [["sh", "-c", "echo geral > feito.txt"]],
                "por_lockfile": {"b.lock": [["sh", "-c", "echo b > feito.txt"]]}}
        self.arquivos("web/b.lock", "api/a.lock", "api/b.lock")
        d, r = self.instala("s8", spec)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((d / "api" / "feito.txt").read_text().strip(), "geral")  # api antes de web; a.lock antes de b.lock
        self.assertIn("ignorei api/b.lock", r.stderr)
        self.assertFalse((d / "web" / "feito.txt").exists())

    def test_comando_do_lockfile_proprio(self):
        spec = {"detecta": ["a.lock", "b.lock"], "comandos": [["sh", "-c", "echo geral > feito.txt"]],
                "por_lockfile": {"b.lock": [["sh", "-c", "echo b > feito.txt"]]}}
        self.arquivos("web/b.lock")
        d, r = self.instala("s9", spec)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((d / "web" / "feito.txt").read_text().strip(), "b")

    def test_spec_invalida_do_c5_sai_1(self):
        self.arquivos("marca.lock")
        for i, spec in enumerate(({"detecta": ["web/marca.lock"], "comandos": [PWD_C5]},
                                  {"detecta": ["marca.lock"], "comandos": [PWD_C5], "por_lockfile": [PWD_C5]},
                                  {"detecta": ["marca.lock"], "comandos": [PWD_C5], "por_lockfile": {"marca.lock": ["sh -c true"]}},
                                  {"detecta": ["marca.lock"], "comandos": ""})):
            (self.fora / "raiz").exists() and shutil.rmtree(self.fora / "raiz")
            d, r = self.instala(f"s10-{i}", spec)
            self.assertEqual(r.returncode, 1, (spec, r.stderr))
            self.assertIn("inválido", r.stderr)

    def test_node_react_instala_o_package_lock_com_npm_ci(self):
        spec = json.loads((BIN.parent.parent / "stacks" / "node-react" / "instalar.json").read_text())
        self.assertEqual(spec["detecta"], ["pnpm-lock.yaml", "package-lock.json"])  # ordem fixa: pnpm antes do npm
        self.assertEqual(spec["por_lockfile"], {"package-lock.json": [["npm", "ci", "--ignore-scripts"]]})

    def test_package_lock_em_subpasta_instala_sem_rodar_script_de_dependencia(self):
        """Sonda S1 da segurança (v049): dependência local com script de pós-instalação que grava $MARCA; sem rede."""
        marca = self.fora / "marca"
        script = "node -e \"require('fs').writeFileSync(process.env.MARCA, 'x')\""
        (self.origem / "web" / "dep").mkdir(parents=True)
        (self.origem / "web" / "dep" / "package.json").write_text(json.dumps(
            {"name": "dep", "version": "1.0.0", "scripts": {"postinstall": script}}))
        (self.origem / "web" / "package.json").write_text(json.dumps(
            {"name": "app", "version": "1.0.0", "dependencies": {"dep": "file:dep"}}))
        (self.origem / "web" / "package-lock.json").write_text(json.dumps(
            {"name": "app", "version": "1.0.0", "lockfileVersion": 3, "requires": True, "packages": {
                "": {"name": "app", "version": "1.0.0", "dependencies": {"dep": "file:dep"}},
                "dep": {"version": "1.0.0", "hasInstallScript": True},
                "node_modules/dep": {"resolved": "dep", "link": True}}}))
        self.arquivos()
        self.env.update({"MARCA": str(marca), "npm_config_audit": "false", "npm_config_fund": "false",
                         "npm_config_offline": "true", "npm_config_cache": str(self.fora / "cache")})
        d, r = self.instala("s11", (BIN.parent.parent / "stacks" / "node-react" / "instalar.json").read_text())
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((d / "web" / "node_modules" / "dep").exists(), r.stderr)  # instalou na subpasta
        self.assertFalse(marca.exists(), "o script de pós-instalação da dependência rodou")


def disco(usado, livre):
    return shutil._ntuple_diskusage(usado + livre, usado, livre)


class Disco(unittest.TestCase):
    """MP6: disco falso (shutil.disk_usage trocado no processo), sem encher disco de verdade; o git do clone também é falso."""

    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.home = Path(t.name).resolve()
        (self.home / ".forge-contrib").mkdir()
        self.mod = carregar("forge_copia_teste", BIN)
        self.gits = []
        for alvo in (mock.patch.dict(os.environ, {"HOME": str(self.home)}),
                     mock.patch.object(self.mod, "git", lambda *a, cwd=None: self.gits.append(a) or 0),
                     mock.patch.object(self.mod, "ponto_de_partida", lambda *a: "origin/develop")):  # o clone falso não tem refs
            alvo.start()
            self.addCleanup(alvo.stop)

    def copiar(self, uso):
        erro = io.StringIO()
        with mock.patch("shutil.disk_usage", **uso), redirect_stderr(erro):
            rc = self.mod.main(["clone", str(self.home / ".forge-contrib" / "c"), "--branch", "melhoria/q", "--origem", "o"])
        return rc, erro.getvalue()

    def test_acima_do_limiar_recusa_e_manda_limpar_sem_chamar_o_git(self):
        rc, erro = self.copiar({"return_value": disco(91, 9)})
        self.assertEqual((rc, self.gits), (2, []), erro)
        self.assertIn("91% de uso, acima de 90%", erro)
        self.assertIn("--limpar", erro)

    def test_no_limiar_cria(self):
        rc, erro = self.copiar({"return_value": disco(90, 10)})
        self.assertEqual(rc, 0, erro)
        self.assertEqual(self.gits[0][0], "clone")

    def test_disco_ilegivel_recusa(self):
        rc, erro = self.copiar({"side_effect": OSError("sem statvfs")})
        self.assertEqual((rc, self.gits), (2, []), erro)
        self.assertIn("não consegui medir o disco", erro)

    def test_disco_sem_espaco_ocupavel_conta_como_cheio(self):
        rc, erro = self.copiar({"return_value": disco(0, 0)})
        self.assertEqual((rc, self.gits), (2, []), erro)

    def test_destino_novo_mede_o_pai_que_existe(self):
        medidos = []
        rc, erro = self.copiar({"side_effect": lambda p: medidos.append(p) or disco(1, 99)})
        self.assertEqual((rc, medidos), (0, [str(self.home / ".forge-contrib")]), erro)

    def test_o_limiar_mora_so_no_forge_disco(self):
        self.assertEqual(self.mod.LIMIAR_DISCO, 90)
        for nome in ("forge-copia", "forge-placar"):
            self.assertNotRegex((BIN.parent / nome).read_text(), r"\b90\s*%|>\s*90\b")


GH_ESTADOS = ('#!/bin/sh\n[ -f "$GH_FALHA" ] && exit 1\n'
              'case "$*" in *"--state merged"*isCrossRepository*) cat "$GH_MESCLADOS" 2>/dev/null; exit 0 ;; esac\n'
              'case "$*" in *isCrossRepository*) ;; *) exit 1 ;; esac\n'
              'cat "$GH_ESTADOS" 2>/dev/null\nexit 0\n')  # linhas "<estado|número> <isCrossRepository>", como o --jq do forge-copia


class Limpar(Base):
    """LIMPEZA-AO-FIM-DO-ITEM: `forge-copia limpar` apaga a cópia do item acabado (PR fechado, mesclado ou `vazio: sim`), só limpa e com tudo
    na origem; o `gh` falso, no PATH, devolve os estados do arquivo GH_ESTADOS (sem rede, R-CUSTO)."""
    def setUp(self):
        super().setUp()
        fal = self.home.parent / "falsos"
        fal.mkdir()
        (fal / "gh").write_text(GH_ESTADOS)
        (fal / "gh").chmod(0o755)
        self.estados = self.home.parent / "estados"
        self.mesclados = self.home.parent / "mesclados"  # linhas "<número> <isCrossRepository>" do --state merged
        self.env.update(PATH=f"{fal}:{os.environ['PATH']}", GH_ESTADOS=str(self.estados), GH_FALHA=str(self.home.parent / "gh-falha"),
                        GH_MESCLADOS=str(self.mesclados))
        self.estados.write_text("CLOSED false\n")

    def clone(self):
        d = self.pasta / "wt" / "c1"
        self.assertEqual(self.copia("clone", str(d), "--branch", "melhoria/x", "--origem", str(self.origem)).returncode, 0)
        return d

    def fica(self, d, motivo):
        r = self.copia("limpar", str(d))
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn(motivo, r.stderr)
        self.assertTrue(d.is_dir())

    def test_clone_de_pr_fechado_sem_merge_e_apagado(self):
        d = self.clone()
        r = self.copia("limpar", str(d))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(d.exists())

    def test_clone_que_nasceu_com_os_hooks_ligados_e_apagado(self):
        """COPIA-LIGA-HOOKS: a limpeza aceita o valor que o clone grava (que ele grava, quem prova é o LigaHooks)."""
        versionar(self.git, self.origem)
        self.test_clone_de_pr_fechado_sem_merge_e_apagado()

    def test_worktree_de_pr_fechado_sai_e_a_branch_fica(self):
        d = self.pasta / "wt" / "w1"
        self.assertEqual(self.copia("worktree", str(d), "--branch", "melhoria/w").returncode, 0)
        r = self.copia("limpar", str(d))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(d.exists())
        self.assertNotIn(str(d), self.git(self.origem, "worktree", "list").stdout)
        self.assertEqual(self.git(self.origem, "branch", "--list", "melhoria/w").stdout.strip(), "melhoria/w")

    def test_copia_suja_fica(self):
        d = self.clone()
        (d / "novo").write_text("x\n")
        (self.home.parent / "gh-falha").write_text("")  # a cópia suja fica antes de qualquer consulta ao gh
        self.fica(d, "mudança ou arquivo novo")

    def test_worktree_suja_fica(self):
        d = self.pasta / "wt" / "w2"
        self.copia("worktree", str(d), "--branch", "melhoria/w2")
        (d / "novo").write_text("x\n")
        self.fica(d, "mudança ou arquivo novo")

    def test_stash_fica(self):
        d = self.clone()
        (d / "s").write_text("x\n")
        self.git(d, "add", "s")
        self.git(d, "-c", "user.name=t", "-c", "user.email=t@t", "stash", "-q")
        self.fica(d, "stash")

    def test_commit_fora_da_origem_fica(self):
        d = self.clone()
        self.git(d, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "local")
        self.fica(d, "commit fora da origem")

    def test_worktree_com_commit_fora_da_origem_fica(self):
        nu = self.fora / "nu.git"  # servidor à parte: com o origin no próprio principal, a branch da worktree já estaria nele
        self.git(self.origem, "clone", "-q", "--bare", ".", str(nu))
        remoto_sem_manutencao(nu)
        self.git(self.origem, "remote", "set-url", "origin", str(nu))
        d = self.pasta / "wt" / "w3"
        self.copia("worktree", str(d), "--branch", "melhoria/w3")
        self.git(d, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "local")
        self.fica(d, "commit fora da origem")

    def mesclado(self, d, n="7", apagar=True):
        """COPIA-LIMPAR-PR-MESCLADO: commit enviado na branch; o refs/pull/<n>/head do origin vai um commit além (só lá, como o do
        GitHub); o merge com squash não leva o commit à develop e, com `apagar`, a branch remota sai (fetch --prune)."""
        quem = ("-c", "user.name=t", "-c", "user.email=t@t")
        (d / "so-na-branch").write_text("x\n")
        self.git(d, "add", "so-na-branch")
        self.git(d, *quem, "commit", "-q", "-m", "b")
        self.git(d, "push", "-q", "origin", "melhoria/x")
        head = self.git(d, "rev-parse", "HEAD").stdout.strip()
        alem = self.git(self.origem, *quem, "commit-tree", f"{head}^{{tree}}", "-p", head, "-m", "pr").stdout.strip()
        self.git(self.origem, "update-ref", f"refs/pull/{n}/head", alem)
        if apagar:
            self.git(self.origem, "branch", "-q", "-D", "melhoria/x")
            self.git(d, "fetch", "-q", "--prune", "origin")
        self.estados.write_text("MERGED false\n")
        self.mesclados.write_text(f"{n} false\n")

    def test_clone_contido_no_pr_mesclado_e_apagado(self):
        d = self.clone()
        self.mesclado(d)
        r = self.copia("limpar", str(d))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(d.exists())

    def test_o_pr_mesclado_que_nao_contem_o_head_nao_vale(self):
        d = self.clone()
        self.mesclado(d)
        self.git(self.origem, "update-ref", "refs/pull/6/head", "develop")  # o 6 é mais antigo e não contém o HEAD; o 7, sim
        self.mesclados.write_text("6 false\n7 false\n")
        r = self.copia("limpar", str(d))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(d.exists())

    def test_commit_alem_do_pr_mesclado_fica(self):
        d = self.clone()
        self.mesclado(d)
        self.git(d, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "depois do merge")
        self.fica(d, "commit fora da origem")

    def test_mudanca_nao_salva_com_pr_mesclado_fica(self):
        d = self.clone()
        self.mesclado(d)
        (d / "novo").write_text("x\n")
        self.fica(d, "mudança ou arquivo novo")

    def test_pr_mesclado_de_fork_nao_vale(self):
        d = self.clone()
        self.mesclado(d)
        self.mesclados.write_text("7 true\n")
        self.fica(d, "commit fora da origem")

    def test_pr_mesclado_sem_o_ref_no_origin_fica(self):
        d = self.clone()
        self.mesclado(d)
        self.mesclados.write_text("8 false\n")  # o gh lista o 8, mas o origin não tem refs/pull/8/head
        self.fica(d, "commit fora da origem")

    def test_com_a_branch_remota_viva_vale_a_regra_de_sempre(self):
        d = self.clone()
        self.mesclado(d, apagar=False)
        self.git(self.origem, "update-ref", "refs/heads/melhoria/x", "develop")  # a remota existe, atrás do commit local
        self.git(d, "fetch", "-q", "--force", "origin", "+refs/heads/melhoria/x:refs/remotes/origin/melhoria/x")
        self.fica(d, "commit fora da origem")

    def test_clone_com_worktree_ligada_fica(self):
        d = self.clone()
        self.git(d, "worktree", "add", "-q", "-b", "outra", str(self.pasta / "wt" / "lig"), "origin/develop")
        self.fica(d, "tem worktree ligada; ele fica")  # o motivo inteiro: o do registro em worktrees/ também diz "worktree ligada"

    def test_pr_aberto_fica(self):
        self.estados.write_text("CLOSED false\nOPEN false\n")
        self.fica(self.clone(), "PR aberto")

    def test_pr_fechado_de_fork_com_o_mesmo_nome_nao_encerra_o_item(self):
        self.estados.write_text("CLOSED true\n")  # A1: o PR fechado vem de fork; a branch tem commit e não há `vazio: sim`
        d = self.clone()
        (d / "so-na-branch").write_text("x\n")
        self.git(d, "add", "so-na-branch")
        self.git(d, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "b")
        self.git(d, "push", "-q", "origin", "melhoria/x")
        self.fica(d, "vazio: sim")

    def test_escrita_durante_a_consulta_ao_gh_fica(self):
        d = self.clone()
        mod = carregar("forge_copia_corrida", BIN)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.origem)  # o limpar confere o origin da pasta corrente

        def escreve(*_):  # A2: alguém escreve na cópia enquanto o gh responde
            (d / "novo").write_text("x\n")

        erro = io.StringIO()
        with mock.patch.dict(os.environ, self.casa), mock.patch.object(mod, "fim_do_item", side_effect=escreve), \
                redirect_stderr(erro):
            rc = mod.main(["limpar", str(d)])
        self.assertEqual(rc, 2, erro.getvalue())
        self.assertIn("mudou durante a consulta ao gh", erro.getvalue())
        self.assertTrue((d / "novo").is_file())

    def test_gh_que_falha_fica(self):
        (self.home.parent / "gh-falha").write_text("")
        self.fica(self.clone(), "gh pr list")

    def test_sem_pr_e_sem_vazio_sim_fica(self):
        self.estados.write_text("")
        d = self.clone()
        (d / "so-na-branch").write_text("x\n")
        self.git(d, "add", "so-na-branch")
        self.git(d, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "b")
        self.git(d, "push", "-q", "origin", "melhoria/x")
        self.fica(d, "vazio: sim")

    def test_sem_pr_com_vazio_sim_e_apagado(self):
        self.estados.write_text("")
        d = self.clone()
        quem = ("-c", "user.name=t", "-c", "user.email=t@t")
        for repo, msg in ((self.origem, "na develop"), (d, "na branch")):
            (repo / "f").write_text("igual\n")
            self.git(repo, "add", "f")
            self.git(repo, *quem, "commit", "-q", "-m", msg)
        self.git(d, "push", "-q", "origin", "melhoria/x")
        self.git(d, "fetch", "-q", "origin")
        r = self.copia("limpar", str(d))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(d.exists())

    def test_fora_da_pasta_ou_a_propria_pasta(self):
        fora = self.fora / "c"  # cópia limpa e de PR fechado, só que fora da pasta liberada
        self.git(self.fora, "clone", "-q", str(self.origem), str(fora))
        self.git(fora, "switch", "-q", "-c", "melhoria/f")
        for alvo in (fora, self.pasta):
            with self.subTest(alvo=alvo):
                r = self.copia("limpar", str(alvo))
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn("fica fora de", r.stderr)
                self.assertTrue(alvo.is_dir())

    def test_pasta_que_nao_e_raiz_de_copia_fica(self):
        d = self.clone()
        (d / "sub").mkdir()
        self.fica(d / "sub", "raiz de uma cópia git")

    def test_head_solto_fica(self):
        """FORGE-COPIA-CAMINHO-REAL: em --detach fora da base (num commit que só a branch remota tem), o clone não é o do fechamento."""
        quem = ("-c", "user.name=t", "-c", "user.email=t@t")
        self.git(self.origem, "switch", "-q", "-c", "melhoria/y")
        self.git(self.origem, *quem, "commit", "-q", "--allow-empty", "-m", "y")
        self.git(self.origem, "switch", "-q", "develop")
        d = self.d2()
        self.git(d, "switch", "-q", "--detach", "origin/melhoria/y")
        self.fica(d, "não está em origin/develop")

    def d2(self):
        d = self.pasta / "wt" / "fechar"
        r = self.copia("clone", str(d), "--origem", str(self.origem), "--d2")
        self.assertEqual(r.returncode, 0, r.stderr)
        return d

    def test_clone_em_detach_do_fechamento_e_apagado_sem_ler_o_gh(self):
        self.estados.write_text("OPEN false\n")  # o clone em --detach não é de item: o PR aberto da branch não o segura
        d = self.d2()
        r = self.copia("limpar", str(d))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("em --detach", r.stdout)
        self.assertFalse(d.exists())

    def test_clone_em_detach_sujo_ou_com_stash_fica(self):
        for nome, motivo in (("novo", "mudança ou arquivo novo"), ("stash", "stash")):
            with self.subTest(nome=nome):
                d = self.d2()
                (d / "s").write_text("x\n")
                if nome == "stash":
                    self.git(d, "add", "s")
                    self.git(d, "-c", "user.name=t", "-c", "user.email=t@t", "stash", "-q")
                self.fica(d, motivo)
                shutil.rmtree(d)

    def test_clone_em_detach_com_commit_so_no_reflog_fica_mesmo_com_pr_mesclado(self):
        """O commit que só o reflog do clone em --detach guarda não conta como na origem por um PR mesclado (sem branch de item)."""
        d = self.d2()
        self.git(d, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "so local")
        self.git(d, "push", "-q", "origin", "HEAD:refs/pull/7/head")
        self.git(d, "switch", "-q", "--detach", "origin/develop")
        self.mesclados.write_text("7 false\n")
        self.fica(d, "commit fora da origem")

    def test_clone_em_detach_com_commit_so_no_reflog_fica(self):
        """Sonda S1 da segurança (a38c417): o commit no HEAD solto que a volta à base deixa só no reflog não se perde."""
        d = self.d2()
        self.git(d, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "so local")
        self.git(d, "switch", "-q", "--detach", "origin/develop")
        self.fica(d, "commit fora da origem")

    def test_clone_de_branch_com_commit_so_no_reflog_fica(self):
        """O commit que saiu da branch por reset e ficou só no reflog não se perde (mesmo com o PR fechado)."""
        d = self.clone()
        self.git(d, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "so local")
        self.git(d, "reset", "-q", "--hard", "HEAD~1")
        self.fica(d, "commit fora da origem")

    def test_clone_com_arquivo_ignorado_fica(self):
        """Achado do QA (a38c417): o arquivo ignorado (.git/info/exclude) some com a pasta; o clone fica, em --detach ou na branch."""
        for nome, d in (("detach", self.d2()), ("branch", self.clone())):
            with self.subTest(nome=nome):
                (d / ".git" / "info" / "exclude").write_text(".env.local\n")
                (d / ".env.local").write_text("x\n")
                self.fica(d, "ou ignorado")

    def ignorar(self, d, padrao, *arquivos):
        (d / ".git" / "info" / "exclude").write_text(padrao + "\n")
        for arq in arquivos:
            (d / arq).parent.mkdir(parents=True, exist_ok=True)
            (d / arq).write_bytes(b"\x00")

    def test_clone_com_pycache_gerado_e_apagado(self):
        """COPIA-LIMPAR-PYCACHE (E1.374, sonda: clone --d2, import que deixa bin/__pycache__, limpar saía 2): o bytecode ignorado não segura."""
        for nome, d in (("detach", self.d2()), ("branch", self.clone())):
            with self.subTest(nome=nome):
                self.ignorar(d, "__pycache__/", "bin/__pycache__/forge_disco.cpython-312.pyc", "__pycache__/a.cpython-312.pyc")
                r = self.copia("limpar", str(d))
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertFalse(d.exists())

    def test_o_que_nao_e_bytecode_ignorado_no_pycache_fica(self):
        """COPIA-LIMPAR-PYCACHE: só o `__pycache__/*.pyc` ignorado sai da conta; o resto do ignorado, e o bytecode não ignorado, seguram."""
        casos = (("notas no pycache", "__pycache__/", "bin/__pycache__/notas.txt", "ou ignorado"),
                 ("pyc fora do pycache", "*.pyc", "bin/c.pyc", "ou ignorado"),
                 ("pyc na raiz", "*.pyc", "c.pyc", "ou ignorado"),
                 ("pycache não ignorado", "nada", "bin/__pycache__/m.cpython-312.pyc", "mudança ou arquivo novo"))
        for nome, padrao, arq, motivo in casos:
            with self.subTest(nome=nome):
                d = self.d2()
                self.ignorar(d, padrao, arq, "bin/__pycache__/ok.cpython-312.pyc" if padrao == "__pycache__/" else arq)
                self.fica(d, motivo)
                shutil.rmtree(d)

    def test_clone_de_item_em_detach_com_pr_aberto_fica(self):
        """Sonda S1 do review (a38c417): o clone de item posto em --detach na base não é o do fechamento; o item não acabou."""
        self.estados.write_text("OPEN false\n")
        d = self.clone()
        self.git(d, "push", "-q", "origin", "melhoria/x")
        self.git(d, "switch", "-q", "--detach", "origin/develop")
        self.fica(d, "clone de item fica")

    def test_clone_em_detach_com_origin_escrito_de_outro_jeito_e_apagado(self):
        """Achado A2 do review (a38c417): o origin com a barra final é o mesmo repositório, como no url_normal do forge-fechar."""
        d = self.d2()
        self.git(d, "remote", "set-url", "origin", f"{self.origem}/")
        r = self.copia("limpar", str(d))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(d.exists())

    def test_worktree_em_detach_fica(self):
        d = self.pasta / "wt" / "wd"
        self.git(self.origem, "worktree", "add", "-q", "--detach", str(d), "origin/develop")
        self.fica(d, "a worktree fica")

    def test_clone_em_detach_de_outro_repositorio_fica(self):
        d = self.d2()
        outro = self.fora / "outro"
        self.git(self.fora, "init", "-q", str(outro))
        self.git(outro, "remote", "add", "origin", "https://example.invalid/outro.git")
        r = self.copia("limpar", str(d), cwd=outro)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("clone de outro repositório fica", r.stderr)
        self.assertTrue(d.is_dir())

    def test_clone_pelo_link_fica_no_caminho_pedido_e_o_limpar_aceita_os_dois(self):
        """FORGE-COPIA-CAMINHO-REAL: o ~/.forge-contrib é link para a pasta real; o clone fica no caminho pedido e o limpar o acha por
        qualquer um dos dois."""
        casa = self.home.parent / "casa"
        casa.mkdir()
        (casa / ".forge-contrib").symlink_to(self.pasta)
        self.env["HOME"] = str(casa)
        for i, limpo_por in enumerate(("pedido", "real")):
            with self.subTest(limpo_por=limpo_por):
                pedido = casa / ".forge-contrib" / "wt" / f"l{i}"
                r = self.copia("clone", str(pedido), "--branch", f"melhoria/l{i}", "--origem", str(self.origem))
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertIn(f"em {pedido}\n", r.stderr)
                self.assertNotIn(str(self.pasta / "wt"), r.stderr)
                r = self.copia("limpar", str(pedido if limpo_por == "pedido" else self.pasta / "wt" / f"l{i}"))
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertFalse(pedido.exists())

    def test_criar_sem_branch_e_recusado(self):
        r = self.copia("clone", str(self.pasta / "c9"), "--origem", str(self.origem))
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("pede --branch", r.stderr)

    def test_base_com_cara_de_opcao_e_recusada(self):
        d = self.clone()
        r = self.copia("limpar", str(d), "--base=--x")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("base começa com", r.stderr)
        self.assertTrue(d.is_dir())

    def test_worktree_travada_fica_com_codigo_1(self):
        d = self.pasta / "wt" / "w4"
        self.copia("worktree", str(d), "--branch", "melhoria/w4")
        self.git(self.origem, "worktree", "lock", str(d))
        r = self.copia("limpar", str(d))
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertTrue(d.is_dir())

    def test_rm_que_falha_sai_1_e_diz(self):
        d = self.clone()
        mod = carregar("forge_copia_limpar", BIN)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.origem)  # o limpar confere o origin da pasta corrente
        erro = io.StringIO()
        with mock.patch.dict(os.environ, self.casa), mock.patch.object(mod, "fim_do_item", return_value=None), \
                mock.patch.object(mod.shutil, "rmtree", side_effect=OSError(13, "negado")), redirect_stderr(erro):
            rc = mod.main(["limpar", str(d)])
        self.assertEqual(rc, 1, erro.getvalue())
        self.assertIn("não consegui apagar", erro.getvalue())
        sobra, = (d.parent / ".lixo").iterdir()  # inteira e já conferida: o varrer --apagar a termina
        self.assertIn(f"está em .lixo/{sobra.name!r}", erro.getvalue())
        self.assertTrue(sobra.name.endswith("-ok") and (sobra / ".git").is_dir(), sobra)

    # COPIA-LIMPAR-SECO: o --seco faz a mesma conferência do limpar e nunca apaga nem renomeia nada.
    def arvore(self, d):
        """Cada caminho da cópia e da pasta .git do repositório de origem (a da worktree mora lá) com o inode, o tamanho e o mtime:
        o --seco que apaga, renomeia ou reescreve muda o retrato."""
        retrato = set()
        for topo in (d, self.origem / ".git"):
            for pasta, subpastas, arquivos in os.walk(topo):
                for nome in subpastas + arquivos:
                    st = os.lstat(os.path.join(pasta, nome))
                    retrato.add((os.path.join(pasta, nome), st.st_ino, st.st_size, st.st_mtime_ns))
        self.assertGreater(len([c for c in retrato if c[0].startswith(str(d) + os.sep)]), 0)  # o retrato nunca sai sem a cópia
        return retrato

    def seco(self, d, rc):
        antes = self.arvore(d)
        r = self.copia("limpar", "--seco", str(d))
        self.assertEqual(r.returncode, rc, r.stderr)
        self.assertEqual(self.arvore(d), antes)
        return r

    def test_seco_diz_que_sairia_sem_apagar_e_o_limpar_concorda(self):
        d = self.clone()
        r = self.seco(d, 0)
        self.assertIn(f"a cópia {str(d)!r} da branch 'melhoria/x' (item acabou) sairia", r.stdout)
        self.assertIn("nada apagado", r.stdout)
        self.assertEqual(self.copia("limpar", str(d)).returncode, 0)
        self.assertFalse(d.exists())

    def test_seco_na_worktree_sairia_e_ela_segue_ligada(self):
        d = self.pasta / "wt" / "w5"
        self.copia("worktree", str(d), "--branch", "melhoria/w5")
        self.assertIn("sairia", self.seco(d, 0).stdout)
        self.assertIn(str(d), self.git(self.origem, "worktree", "list").stdout)
        self.assertTrue((self.origem / ".git" / "worktrees" / "w5").is_dir())

    def test_a1_seco_com_trabalho_diz_o_motivo_de_ficar_e_nada_muda(self):
        quem = ("-c", "user.name=t", "-c", "user.email=t@t")
        trabalhos = {
            "mudança ou arquivo novo": lambda d: (d / "novo").write_text("x\n"),
            "stash": lambda d: ((d / "s").write_text("x\n"), self.git(d, "add", "s"), self.git(d, *quem, "stash", "-q")),
            "commit fora da origem": lambda d: self.git(d, *quem, "commit", "-q", "--allow-empty", "-m", "local"),
        }
        for motivo, trabalho in trabalhos.items():
            with self.subTest(motivo=motivo):
                d = self.pasta / "wt" / motivo.split()[0]
                self.assertEqual(self.copia("clone", str(d), "--branch", "melhoria/x", "--origem", str(self.origem)).returncode, 0)
                trabalho(d)
                r = self.seco(d, 2)
                self.assertIn("recusado:", r.stderr)
                self.assertIn(motivo, r.stderr)
                self.assertNotIn("sairia", r.stdout)

    def test_seco_com_pr_aberto_diz_o_motivo_do_limpar(self):
        self.estados.write_text("OPEN false\n")
        self.assertIn("a branch tem PR aberto", self.seco(self.clone(), 2).stderr)

    def test_a10_seco_com_nome_hostil_nao_roda_shell_e_mostra_com_repr(self):
        branch, d = "melhoria/$(touch${IFS}pwned)", self.pasta / "wt" / "-x $(touch pwned) a"
        self.assertEqual(self.copia("clone", str(d), "--branch", branch, "--origem", str(self.origem)).returncode, 0)
        r = self.seco(d, 0)
        self.assertIn(f"a cópia {str(d)!r} da branch {branch!r} (item acabou) sairia", r.stdout)
        self.assertEqual([p for p in self.home.parent.rglob("pwned")] + [p for p in Path.cwd().glob("pwned")], [])

    def test_seco_fora_do_limpar_e_recusado(self):
        d = self.pasta / "wt" / "c9"
        r = self.copia("clone", str(d), "--branch", "melhoria/x", "--origem", str(self.origem), "--seco")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("--seco é só do limpar", r.stderr)
        self.assertFalse(d.exists())

class NomeNaoUtf8(Base):
    """COPIA-LIMPAR-NOME-NAO-UTF8 (v049 E1.961): arquivo com nome que não é UTF-8 na cópia não derruba o limpar nem o varrer com
    UnicodeDecodeError; a cópia fica (rc 2), como com qualquer arquivo não limpo, e o nome cru nunca sai na tela."""
    NOME = b"\xff\xfe.txt"
    clone, fica, d2, ignorar, arvore, seco = Limpar.clone, Limpar.fica, Limpar.d2, Limpar.ignorar, Limpar.arvore, Limpar.seco

    def setUp(self):
        """O gh falso do Limpar (sem rede, R-CUSTO): a branch tem PR fechado, o item acabou."""
        super().setUp()
        fal = self.home.parent / "falsos"
        fal.mkdir()
        (fal / "gh").write_text(GH_ESTADOS)
        (fal / "gh").chmod(0o755)
        estados = self.home.parent / "estados"
        estados.write_text("CLOSED false\n")
        self.env.update(PATH=f"{fal}:{os.environ['PATH']}", GH_ESTADOS=str(estados), GH_FALHA=str(self.home.parent / "gh-falha"),
                        GH_MESCLADOS=str(self.home.parent / "mesclados"), XDG_STATE_HOME=str(self.home.parent / "estado"))

    def criar(self, pasta, nome=NOME):
        """O arquivo com o nome em bytes, criado por os.open (o Path em str não leva byte que não é UTF-8)."""
        os.makedirs(pasta, exist_ok=True)
        os.close(os.open(os.path.join(os.fsencode(pasta), nome), os.O_WRONLY | os.O_CREAT, 0o600))

    def sem_traceback(self, r):
        for texto in ("Traceback", "UnicodeDecodeError", "UnicodeEncodeError"):
            self.assertNotIn(texto, r.stderr + r.stdout)

    def test_ataque_1_limpar_com_arquivo_de_nome_nao_utf8_fica(self):
        d = self.clone()
        self.criar(d)
        r = self.copia("limpar", str(d))
        self.sem_traceback(r)
        self.fica(d, "mudança ou arquivo novo (ou ignorado); ela fica")
        self.assertTrue(os.path.lexists(os.path.join(os.fsencode(d), self.NOME)))

    def test_ataque_2_seco_diz_o_mesmo_motivo_e_nada_muda(self):
        d = self.clone()
        self.criar(d)
        r = self.seco(d, 2)
        self.sem_traceback(r)
        self.assertIn("mudança ou arquivo novo (ou ignorado); ela fica", r.stderr)
        self.assertNotIn("sairia", r.stdout)

    def test_ataque_3_pyc_de_nome_nao_utf8_no_pycache_ignorado_fica(self):
        """Decisão: o Python só gera bytecode com nome UTF-8 (o nome do módulo); o .pyc de nome não UTF-8 não é o gerado e segura."""
        for nome, d in (("detach", self.d2()), ("branch", self.clone())):
            with self.subTest(nome=nome):
                self.ignorar(d, "__pycache__/", "bin/__pycache__/ok.cpython-312.pyc")
                self.criar(d / "bin" / "__pycache__", b"m\xff.cpython-312.pyc")
                r = self.copia("limpar", str(d))
                self.sem_traceback(r)
                self.fica(d, "ou ignorado")

    def test_ataque_4_copia_limpa_sem_arquivo_estranho_sai(self):
        d = self.clone()
        r = self.copia("limpar", str(d))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(d.exists())

    def test_ataque_6_nome_com_quebra_de_linha_e_nao_utf8_segura_inteiro(self):
        d = self.clone()
        self.criar(d, b"a\n\xff")
        r = self.copia("limpar", str(d))
        self.sem_traceback(r)
        self.fica(d, "mudança ou arquivo novo")

    def varrer(self):
        """O varrer --seco no principal; a trava e a sombra ficam fora da máquina (XDG_STATE_HOME do setUp, AR-4)."""
        r = self.copia("varrer", "--seco")
        self.sem_traceback(r)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("nada apagado", r.stdout)
        return r.stdout

    def test_ataque_5_varrer_com_entrada_de_nome_nao_utf8_lista_com_repr(self):
        self.criar(self.pasta / "wt")
        saida = self.varrer()
        self.assertIn(f"fica {os.fsdecode(self.NOME)!r}: não é uma cópia git", saida)

    def test_ataque_7_varrer_com_copia_de_nome_nao_utf8_suja_fica_sem_nome_cru(self):
        d = self.clone()
        self.criar(d)
        estranha = os.path.join(os.fsencode(d.parent), b"c\xff")
        os.rename(os.fsencode(d), estranha)
        for c in (b"HEAD", b"index", b"logs/HEAD"):  # o último uso vai 2 h atrás: o uso recente não esconde a sujeira (A5)
            os.utime(os.path.join(estranha, b".git", c), (1, 1))
        saida = self.varrer()
        self.assertIn(f"fica {os.fsdecode(os.path.basename(estranha))!r}: a cópia ", saida)
        self.assertIn("mudança ou arquivo novo (ou ignorado); ela fica", saida)


class VarrerPorFd(Base):
    """COPIA-VARRER-FD (v049 E1.976, A1 da segurança da release-0.49.3): o `varrer --apagar` move a cópia só pelo fd da pasta das cópias
    (aberta sem seguir link) e pelo do .lixo dela; a pasta trocada por link no meio nunca leva uma pasta de fora para o .lixo nem para a
    área gravável, e a pasta que não abre deixa tudo como está (sai 2). Cada teste é um ataque; do 1 ao 5, caem sem a correção."""
    def setUp(self):
        super().setUp()
        fal = self.home.parent / "falsos"  # o gh falso do Limpar (sem rede, R-CUSTO): o PR da branch está fechado
        fal.mkdir()
        (fal / "gh").write_text(GH_ESTADOS)
        (fal / "gh").chmod(0o755)
        (self.home.parent / "estados").write_text("CLOSED false\n")
        self.env.update(PATH=f"{fal}:{os.environ['PATH']}", GH_ESTADOS=str(self.home.parent / "estados"),
                        XDG_STATE_HOME=str(self.home.parent / "estado"))  # a trava do --apagar nunca é a da máquina (AR-4)
        self.wt, self.guardada = self.pasta / "wt", self.fora / "wt-real"
        self.espelho = self.fora / "espelho"  # a pasta de fora que o link aponta, com uma `c1` de mesmo nome
        (self.espelho / "c1").mkdir(parents=True)
        (self.espelho / "c1" / "dado").write_text("x\n")
        d = self.wt / "c1"
        self.assertEqual(self.copia("clone", str(d), "--branch", "melhoria/x", "--origem", str(self.origem)).returncode, 0)
        for c in ("HEAD", "index", "logs/HEAD"):  # o último uso 2 h atrás: o uso recente não segura a cópia (A5)
            os.utime(d / ".git" / c, (1, 1))

    def trocar(self, rename):
        """A pasta das cópias sai do lugar e um link para o espelho entra no nome dela (o que um agente no sandbox faz)."""
        rename(self.wt, self.guardada)
        os.symlink(self.espelho, self.wt)

    def destrocar(self, rename):
        os.unlink(self.wt)
        rename(self.guardada, self.wt)

    def no_processo(self, depois_do_1o=None, antes_do_1o=None):
        """Roda o `varrer --apagar` no processo; a ação `antes_do_1o` roda logo antes do rename da cópia para o .lixo e `depois_do_1o`,
        logo depois; devolve (rc, saída, [a c1 do espelho estava no lugar depois de cada rename])."""
        mod = carregar("forge_copia_fd", BIN)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.origem)
        original, no_lugar, saida = os.rename, [], io.StringIO()

        def rename(src, dst, **kw):
            primeiro = not no_lugar and kw.get("dst_dir_fd") is not None
            if primeiro and antes_do_1o:
                antes_do_1o(original)
            r = original(src, dst, **kw)
            no_lugar.append((self.espelho / "c1" / "dado").is_file())
            if primeiro and depois_do_1o:
                depois_do_1o(original)
            return r
        with mock.patch.dict(os.environ, self.env, clear=True), mock.patch.object(os, "rename", side_effect=rename), \
                redirect_stdout(saida), redirect_stderr(io.StringIO()):
            rc = mod.main(["varrer", "--apagar"])
        return rc, saida.getvalue(), no_lugar

    def assertEspelhoIntacto(self):
        self.assertEqual(sorted(os.listdir(self.espelho)), ["c1"])
        self.assertEqual((self.espelho / "c1" / "dado").read_text(), "x\n")

    def test_ataque_1_troca_por_link_logo_antes_do_rename_nao_move_a_pasta_de_fora(self):
        rc, saida, no_lugar = self.no_processo(antes_do_1o=self.trocar)
        self.assertEqual(rc, 0, saida)
        self.assertTrue(no_lugar and all(no_lugar), no_lugar)  # nem por um instante a pasta de fora foi para o .lixo
        self.assertEspelhoIntacto()
        self.assertIn("fica 'c1': ", saida)
        self.assertTrue((self.guardada / "c1" / ".git").is_dir())  # a cópia volta ao nome pelo fd, na pasta de verdade

    def test_ataque_2_troca_dupla_nunca_traz_a_pasta_de_fora_para_a_area_gravavel(self):
        rc, saida, no_lugar = self.no_processo(antes_do_1o=self.trocar, depois_do_1o=self.destrocar)
        self.assertEqual(rc, 0, saida)
        self.assertTrue(all(no_lugar), no_lugar)
        self.assertEspelhoIntacto()
        self.assertEqual(sorted(n for n in os.listdir(self.wt) if n != ".lixo"), [])  # nada de fora entrou em wt/
        self.assertEqual(os.listdir(self.wt / ".lixo"), [])
        self.assertIn("apagada 'c1': ", saida)  # a cópia conferida duas vezes, e só ela, saiu

    def test_ataque_3_pasta_das_copias_que_ja_e_link_recusa_e_nada_muda(self):
        os.rename(self.wt, self.guardada)
        self.wt.symlink_to(self.guardada)
        r = self.copia("varrer", "--apagar")
        self.assertEqual(r.returncode, 2, r.stderr + r.stdout)
        self.assertIn("sem seguir link", r.stderr)
        self.assertTrue((self.guardada / "c1" / ".git").is_dir())
        self.assertFalse((self.guardada / ".lixo").exists())

    def test_ataque_4_pasta_das_copias_que_nao_abre_deixa_a_copia(self):
        abrir, pasta = os.open, str(self.wt)

        def open_(caminho, flags, *a, **kw):
            if caminho == pasta:
                raise PermissionError(13, "negado", caminho)
            return abrir(caminho, flags, *a, **kw)
        with mock.patch.object(os, "open", side_effect=open_):
            rc, saida, no_lugar = self.no_processo()
        self.assertEqual(rc, 2, saida)
        self.assertEqual(no_lugar, [])
        self.assertTrue((self.wt / "c1" / ".git").is_dir())

    def test_ataque_5_troca_por_link_depois_do_rename_com_copia_limpa_plantada_nao_apaga_a_suja(self):
        """O agente suja a cópia já no .lixo e troca a pasta por um link para o espelho, onde planta uma cópia limpa no caminho do .lixo:
        o git, que confere por caminho, veria a limpa; a cópia de verdade, suja, volta ao nome pelo fd."""
        def plantar(rename):
            novo = os.listdir(self.wt / ".lixo")[0]
            shutil.copytree(self.wt / ".lixo" / novo, self.espelho / ".lixo" / novo, symlinks=True)
            (self.wt / ".lixo" / novo / "escrito-no-meio").write_text("x\n")
            self.trocar(rename)
        rc, saida, no_lugar = self.no_processo(depois_do_1o=plantar)
        self.assertEqual(rc, 0, saida)
        self.assertTrue(all(no_lugar), no_lugar)  # a volta ao nome nunca vai pelo link para fora
        self.assertIn("fica 'c1': a pasta das cópias mudou durante a varredura; mudou no rename e voltou ao nome 'c1'", saida)
        self.assertTrue((self.guardada / "c1" / "escrito-no-meio").is_file())
        self.assertEqual(os.listdir(self.guardada / ".lixo"), [])

    def test_ataque_6_lixo_trocado_por_link_recusa_e_a_copia_fica(self):
        alvo = self.fora / "importante"
        alvo.mkdir()
        (self.wt / ".lixo").symlink_to(alvo)
        r = self.copia("varrer", "--apagar")
        self.assertEqual(r.returncode, 2, r.stderr + r.stdout)
        self.assertIn(".lixo", r.stderr)
        self.assertTrue((self.wt / "c1" / ".git").is_dir())
        self.assertEqual(os.listdir(alvo), [])

    def test_ataque_7_sem_troca_a_copia_limpa_sai_pelo_fd_e_o_lixo_fica_vazio(self):
        r = self.copia("varrer", "--apagar")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("apagada 'c1': ", r.stdout)
        self.assertFalse((self.wt / "c1").exists())
        self.assertEqual(os.listdir(self.wt / ".lixo"), [])
        self.assertEspelhoIntacto()


class Projeto(Base):
    """MODELO-COPIAS-EM-PASTA-PROPRIA: num projeto (.forge/config.json, sem .claude-plugin/), a cópia é um clone em <projeto>/.forge/wt,
    gravável no sandbox dele e fora do git por um .gitignore `*`; o projeto não usa ~/.forge-contrib (R-LIMITES); o Forge segue nela."""
    def repo(self, pasta, *marcas):
        pasta.mkdir()
        self.git(pasta, "init", "-q", "-b", "develop")
        for m in marcas:
            (pasta / m).parent.mkdir(parents=True, exist_ok=True)
            (pasta / m).write_text("{}\n")
        self.git(pasta, "add", "-A")
        self.git(pasta, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "i")
        self.git(pasta, "remote", "add", "origin", str(pasta))
        self.git(pasta, "update-ref", "refs/remotes/origin/develop", "HEAD")
        return pasta

    def setUp(self):
        super().setUp()
        self.proj = self.repo(self.fora / "proj", ".forge/config.json")
        self.wt = self.proj / ".forge" / "wt"

    def clonar(self, destino, cwd=None, branch="melhoria/p"):
        return self.copia("clone", str(destino), "--branch", branch, "--origem", str(self.proj), cwd=cwd or self.proj)

    def test_clone_fica_em_forge_wt_e_fora_do_git_do_projeto(self):
        r = self.clonar(self.wt / "i1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.branch_de(self.wt / "i1"), "melhoria/p")
        self.assertEqual((self.wt / ".gitignore").read_text(), "*\n")
        self.assertEqual(self.git(self.proj, "status", "--porcelain").stdout, "")

    def test_projeto_recusa_a_pasta_do_forge(self):
        r = self.clonar(self.pasta / "wt" / "p1")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("fica fora de", r.stderr)
        self.assertFalse((self.pasta / "wt" / "p1").exists())

    def test_de_dentro_de_uma_copia_vale_a_pasta_do_projeto(self):
        self.assertEqual(self.clonar(self.wt / "i1").returncode, 0)
        r = self.clonar(self.wt / "i2", cwd=self.wt / "i1", branch="melhoria/q")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse((self.wt / "i1" / ".forge" / "wt").exists())

    def test_gitignore_que_ja_existe_nao_e_tocado(self):
        self.wt.mkdir(parents=True)
        (self.wt / ".gitignore").write_text("x\n")
        self.assertEqual(self.clonar(self.wt / "i1").returncode, 0)
        self.assertEqual((self.wt / ".gitignore").read_text(), "x\n")

    def versionar_link(self, caminho, alvo):
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.symlink_to(alvo)
        self.git(self.proj, "add", "-A")
        self.git(self.proj, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "link")

    def test_s1_forge_wt_como_link_para_a_pasta_do_forge_e_recusado(self):
        (self.pasta / "wt").mkdir()
        self.versionar_link(self.wt, self.pasta / "wt")
        r = self.clonar(self.wt / "x")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("fica fora de", r.stderr)
        self.assertEqual(list((self.pasta / "wt").iterdir()), [])

    def test_s2_gitignore_link_solto_e_recusado_sem_gravar_fora(self):
        alvo = self.fora / "alvo_fora"
        self.versionar_link(self.wt / ".gitignore", alvo)
        r = self.clonar(self.wt / "i1")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("link simbólico", r.stderr)
        self.assertFalse(alvo.exists())
        self.assertFalse((self.wt / "i1").exists())

    def test_o_forge_segue_com_a_pasta_do_home(self):
        forge = self.repo(self.fora / "forge", ".forge/config.json", ".claude-plugin/plugin.json")
        r = self.clonar(forge / ".forge" / "wt" / "f1", cwd=forge)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertEqual(self.clonar(self.pasta / "wt" / "f2", cwd=forge).returncode, 0)
        self.assertFalse((self.pasta / ".gitignore").exists())
        self.assertFalse((forge / ".forge" / "wt").exists())

    def test_fora_de_git_vale_a_pasta_do_home(self):
        solta = self.fora / "solta"
        (solta / ".forge").mkdir(parents=True)
        (solta / ".forge" / "config.json").write_text("{}\n")
        self.env["GIT_CEILING_DIRECTORIES"] = str(self.fora)
        r = self.clonar(self.pasta / "wt" / "s1", cwd=solta)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_limpar_apaga_a_copia_do_projeto(self):
        fal = self.home.parent / "falsos"
        fal.mkdir()
        (fal / "gh").write_text(GH_ESTADOS)
        (fal / "gh").chmod(0o755)
        (self.home.parent / "estados").write_text("CLOSED false\n")
        self.env.update(PATH=f"{fal}:{os.environ['PATH']}", GH_ESTADOS=str(self.home.parent / "estados"), GH_FALHA=str(fal / "nao"))
        self.assertEqual(self.clonar(self.wt / "c1").returncode, 0)
        r = self.copia("limpar", str(self.wt / "c1"), cwd=self.proj)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse((self.wt / "c1").exists())


PEDIDO_DO_BRIEF = ("---\nid: {id}\n---\n# Pedido P\n\n## Escopo\n- E1. X · `confirmado`\n\n## Etapas\n- E1.1 (dev-exemplo): o recurso X.\n\n"
                   "## Decisões do usuário (registro literal)\nDECISÃO DO DONO (2026-01-01): \"A\".\n")


class BriefComum:
    """O preparo do `brief gerar` das duas classes abaixo, sem test_* (cada classe roda só os seus; A2 do review do PR 1272)."""

    def setUp(self):
        from test_pre_envio_brief import fc
        self.fc = fc
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.tmp = Path(t.name).resolve()
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.raiz = self.tmp / "repo"
        (self.raiz / "docs" / "pedidos").mkdir(parents=True)
        ambiente = mock.patch.dict(os.environ, {"HOME": str(self.home)})
        ambiente.start()
        self.addCleanup(ambiente.stop)

    def sugerida(self, forge, branch="melhoria/x", papel="tech-lead", raiz=None):
        with mock.patch.object(self.fc, "e_o_forge", return_value=forge):
            return self.fc.copia_sugerida(raiz or self.raiz, branch, papel)

    def gerar(self, id_="p", branch="melhoria/x", etapa="codigo"):
        (self.raiz / "docs" / "pedidos" / "p.md").write_text(PEDIDO_DO_BRIEF.format(id=id_), encoding="utf-8")
        fc = self.fc
        with mock.patch.object(fc, "e_o_forge", return_value=True), mock.patch.object(fc, "pareceres_da_etapa", return_value=[]), \
                mock.patch.object(fc, "estado_da_branch", return_value=([], [])), mock.patch.object(fc, "pr_da_branch", return_value=({}, None)), \
                mock.patch.object(fc, "portao_na_branch", return_value=(None, None)), \
                mock.patch.object(fc, "base_sha_real", return_value="b" * 40), redirect_stderr(io.StringIO()):
            return fc.montar_brief(self.raiz, "p", "forge:dev-exemplo", branch, "develop", etapa=etapa, cobre="E1.1")


class BriefSugereACopia(BriefComum, unittest.TestCase):
    """CLONE-NOME-UNICO (E172.7): o `brief gerar` sugere a cópia só do agente (branch e papel), livre na hora; e BRIEF-PEDIDO-ID-CRU:
    o `id:` do pedido fora da forma sai como PREENCHER (ia cru, com crase, ao `comece por` e às `decisões:`), e o selo recusa PREENCHER."""

    def test_no_forge_o_nome_leva_branch_e_papel_na_pasta_das_copias(self):
        self.assertEqual(self.sugerida(True), str(self.home / ".forge-contrib" / "wt" / "x-tech-lead"))

    def test_nome_tomado_sugere_o_seguinte_livre(self):
        tomada = self.home / ".forge-contrib" / "wt" / "x-tech-lead"
        tomada.mkdir(parents=True)
        (tomada / "a").write_text("")
        self.assertEqual(self.sugerida(True), str(tomada) + "-2")

    def test_papeis_diferentes_na_mesma_branch_tem_copias_diferentes(self):
        self.assertNotEqual(self.sugerida(True, papel="qa"), self.sugerida(True, papel="tech-lead"))

    def test_no_projeto_a_pasta_e_a_do_projeto_tambem_de_dentro_de_uma_copia(self):
        esperado = str(self.raiz / ".forge" / "wt" / "x-qa")
        self.assertEqual(self.sugerida(False, papel="qa"), esperado)
        self.assertEqual(self.sugerida(False, papel="qa", raiz=self.raiz / ".forge" / "wt" / "outra"), esperado)

    def test_branch_ou_papel_fora_da_forma_nao_sugere(self):
        self.assertIsNone(self.sugerida(True, branch="-x"))
        self.assertIsNone(self.sugerida(True, branch="melhoria/a..b"))
        self.assertIsNone(self.sugerida(True, papel="Tech`lead"))
        self.assertIsNone(self.sugerida(True, papel=None))

    def test_sem_o_forge_copia_ao_lado_nao_sugere(self):
        with mock.patch.object(self.fc, "PLUGIN", self.tmp):
            self.assertIsNone(self.sugerida(True))

    def test_brief_gerado_traz_a_copia_sugerida(self):
        saida, rc, erros = self.gerar()
        self.assertEqual(rc, 0, erros)
        copia = self.home / ".forge-contrib" / "wt" / "x-dev-exemplo"
        self.assertIn(f"- cópia só sua (novo) (CLONE-NOME-UNICO): `{copia}`, criada com `forge-copia clone {copia} --branch melhoria/x "
                      "--papel dev-exemplo --instalar` e o --origem do repositório (no Forge, worktree no lugar de clone); "
                      "as dependências vêm pelo --instalar: nunca as instale nem as copie à mão; nunca a cópia de outro agente", saida.split("## Ler", 1)[1].split("\n## ", 1)[0])

    def test_brief_de_parecer_cria_o_clone_de_revisao(self):
        """COPIA-REVISAO (A1 do review do #889): o portão parte do head remoto da branch, pelo `--revisao`, sem git clone à mão."""
        copia = self.home / ".forge-contrib" / "wt" / "x-dev-exemplo"
        for etapa in ("review", "seguranca", "qa"):
            with self.subTest(etapa):
                saida, rc, erros = self.gerar(etapa=etapa)
                self.assertEqual(rc, 0, erros)
                ler = saida.split("## Ler", 1)[1].split("\n## ", 1)[0]
                self.assertIn(f"`forge-copia clone {copia} --branch melhoria/x --papel dev-exemplo --revisao --instalar` e o --origem do repositório "
                              "(o head remoto da branch, nunca git clone à mão)", ler)
                self.assertNotIn("worktree no lugar de clone", ler)
        self.assertNotIn("--revisao", self.gerar(etapa="codigo")[0])

    def test_brief_sem_a_linha_com_caminho_fora_da_forma(self):
        os.environ["HOME"] = str(self.tmp / "com espaço")
        saida, rc, erros = self.gerar()
        self.assertEqual(rc, 0, erros)
        self.assertNotIn("CLONE-NOME-UNICO", saida)

    def test_brief_de_parecer_sem_a_linha_com_caminho_fora_da_forma(self):
        """COPIA-REVISAO (A1 da segurança do #892): o ramo de revisão também recusa o caminho fora da forma de shell."""
        os.environ["HOME"] = str(self.tmp / "com espaço")
        for etapa in ("review", "seguranca", "qa"):
            with self.subTest(etapa):
                saida, rc, erros = self.gerar(etapa=etapa)
                self.assertEqual(rc, 0, erros)
                self.assertNotIn("CLONE-NOME-UNICO", saida)
                self.assertNotIn("--revisao", saida)

    def test_brief_sem_branch_nao_sugere_copia(self):
        saida, rc, erros = self.gerar(branch=None)
        self.assertEqual(rc, 0, erros)
        self.assertNotIn("CLONE-NOME-UNICO", saida)

    def test_id_do_pedido_com_crase_nao_vai_cru_ao_brief(self):
        saida, rc, erros = self.gerar(id_="p`rm")
        self.assertEqual(rc, 0, erros)
        self.assertNotIn("p`rm", saida)
        self.assertIn(f"- comece por `forge-check proximo {self.fc.PREENCHER} --etapa E1.1`", saida)
        self.assertIn(f"- decisões: pedido {self.fc.PREENCHER} até ", saida)

    def test_id_do_pedido_com_hifen_no_inicio_nao_vira_opcao(self):
        for id_ in ("--lote", "-h"):
            with self.subTest(id_=id_):
                saida, rc, erros = self.gerar(id_=id_)
                self.assertEqual(rc, 0, erros)
                self.assertNotIn(f"proximo {id_}", saida)
                self.assertIn(f"- comece por `forge-check proximo {self.fc.PREENCHER} --etapa E1.1`", saida)


class BriefCitaACopiaJaCriada(BriefComum, unittest.TestCase):
    """BRIEF-COPIA-JA-CRIADA (v049 E1.670): a cópia do mesmo papel que já existe na branch e limpa (o Jarvis a cria antes de
    delegar) sai no brief como já criada, e não a -2; suja, em outra branch, pasta comum dentro de outro repositório, link no nome
    do papel ou clone de outro origin não conta."""

    ORIGIN = "https://exemplo.invalid/fabrica.git"

    def git(self, cwd, *a):
        env = sem_manutencao({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.home), "LANG": "C.UTF-8",
                              "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"})
        subprocess.run(["git", *AUTOR, *a], cwd=cwd, env=env, capture_output=True, text=True, check=True)

    def setUp(self):
        super().setUp()
        self.wt = self.home / ".forge-contrib" / "wt"
        self.wt.mkdir(parents=True)
        self.origem = self.tmp / "origem"
        self.git(self.tmp, "init", "-q", "-b", "develop", str(self.origem))
        self.git(self.origem, "commit", "-q", "--allow-empty", "-m", "i")
        self.git(self.origem, "remote", "add", "origin", self.ORIGIN)
        self.git(self.tmp, "init", "-q", "-b", "develop", str(self.raiz))  # o repositório do pedido, do mesmo origin
        self.git(self.raiz, "remote", "add", "origin", self.ORIGIN)
        self.git(self.raiz, "commit", "-q", "--allow-empty", "-m", "i")

    def worktree(self, nome, branch="melhoria/x"):
        """A worktree do repositório do pedido (a do Jarvis no Forge); a de outro repositório não é a cópia do papel (S4)."""
        self.git(self.raiz, "worktree", "add", "-q", "-b", branch, str(self.wt / nome))
        return self.wt / nome

    def ler(self, etapa="codigo"):
        saida, rc, erros = self.gerar(etapa=etapa)
        self.assertEqual(rc, 0, erros)
        return saida.split("## Ler", 1)[1].split("\n## ", 1)[0]

    def test_copia_do_papel_na_branch_e_limpa_sai_como_ja_criada(self):
        copia = self.worktree("x-dev-exemplo")
        ler = self.ler()
        self.assertIn(f"- cópia só sua (já criada) (CLONE-NOME-UNICO): `{copia}`, já na branch melhoria/x e limpa; trabalhe nela, "
                      "sem criar outra; nunca a cópia de outro agente", ler)
        self.assertNotIn(f"{copia}-2", ler)

    def test_a_ja_criada_pode_ser_a_de_sufixo(self):
        self.worktree("x-dev-exemplo", branch="melhoria/outra")
        copia = self.worktree("x-dev-exemplo-2")
        self.assertIn(f"(já criada) (CLONE-NOME-UNICO): `{copia}`", self.ler())

    def test_copia_suja_nao_conta(self):
        copia = self.worktree("x-dev-exemplo")
        (copia / "novo.txt").write_text("x")
        ler = self.ler()
        self.assertIn(f"(novo) (CLONE-NOME-UNICO): `{copia}-2`", ler)
        self.assertNotIn("já criada", ler)

    def test_copia_em_outra_branch_nao_conta(self):
        copia = self.worktree("x-dev-exemplo", branch="melhoria/outra")
        ler = self.ler()
        self.assertIn(f"(novo) (CLONE-NOME-UNICO): `{copia}-2`", ler)
        self.assertNotIn("já criada", ler)

    def test_pasta_comum_dentro_de_repositorio_na_branch_nao_conta(self):
        self.git(self.tmp, "init", "-q", "-b", "melhoria/x", str(self.wt))
        self.git(self.wt, "remote", "add", "origin", self.ORIGIN)  # do mesmo origin: só o topo a recusa
        (self.wt / "x-dev-exemplo").mkdir()
        (self.wt / "x-dev-exemplo" / "a").write_text("a")
        self.git(self.wt, "add", ".")
        self.git(self.wt, "commit", "-q", "-m", "a")
        ler = self.ler()
        self.assertIn(f"(novo) (CLONE-NOME-UNICO): `{self.wt / 'x-dev-exemplo'}-2`", ler)
        self.assertNotIn("já criada", ler)

    def reusada(self, papel):
        with mock.patch.object(self.fc, "e_o_forge", return_value=True):
            return self.fc.copia_sugerida(self.raiz, "melhoria/x", papel, True)

    def test_link_no_nome_do_papel_nao_conta(self):
        """S1 do review do PR 1272: o link para worktree limpa na branch fora da pasta das cópias nunca é a cópia do papel; o brief
        manda criar a -2. Sonda: worktree limpa em melhoria/x fora de wt, `ln -s` dela para wt/x-dev-exemplo; `forge-check brief gerar` de código para dev-exemplo"""
        fora = self.tmp / "fora"
        self.git(self.origem, "worktree", "add", "-q", "-b", "melhoria/x", str(fora))
        atalho = self.wt / "x-dev-exemplo"
        atalho.symlink_to(fora)
        ler = self.ler()
        self.assertIn(f"(novo) (CLONE-NOME-UNICO): `{atalho}-2`", ler)
        self.assertNotIn("já criada", ler)

    def test_link_para_a_copia_de_outro_agente_nao_conta(self):
        """S1 da segurança do PR 1272: o link no nome do papel para a cópia de outro agente não é a cópia do papel. Sonda:
        `ln -s wt/x-developer wt/x-qa-engineer` (x-developer worktree limpa em melhoria/x); `copia_sugerida(raiz, "melhoria/x", "qa-engineer", True)`"""
        self.worktree("x-developer")
        atalho = self.wt / "x-qa-engineer"
        atalho.symlink_to(self.wt / "x-developer")
        self.assertEqual(self.reusada("qa-engineer"), f"{atalho}-2")
        self.assertEqual(self.reusada("developer"), str(self.wt / "x-developer"))  # a cópia de verdade segue valendo para o dono

    def test_clone_de_outro_origin_nao_conta(self):
        """S2 da segurança do PR 1272: clone de outro remoto, na branch e limpo, não é a cópia do papel (o trabalho iria a ele).
        Sonda: `git clone -b melhoria/x <outro-repo> wt/x-devops-engineer`; `copia_sugerida(raiz, "melhoria/x", "devops-engineer", True)`"""
        outro = self.tmp / "outro"
        self.git(self.tmp, "init", "-q", "-b", "melhoria/x", str(outro))
        self.git(outro, "commit", "-q", "--allow-empty", "-m", "o")
        for papel in ("dev-exemplo", "devops-engineer"):
            self.git(self.tmp, "clone", "-q", "-b", "melhoria/x", str(outro), str(self.wt / f"x-{papel}"))
        copia = self.wt / "x-dev-exemplo"
        ler = self.ler()
        self.assertIn(f"(novo) (CLONE-NOME-UNICO): `{copia}-2`", ler)
        self.assertNotIn("já criada", ler)
        self.assertEqual(self.reusada("devops-engineer"), str(self.wt / "x-devops-engineer-2"))

    def test_clone_do_mesmo_origin_conta(self):
        """O clone (não só a worktree) do mesmo origin, com a URL em outra grafia (barra final), é a cópia já criada."""
        copia = self.wt / "x-dev-exemplo"
        self.git(self.tmp, "clone", "-q", str(self.origem), str(copia))
        self.git(copia, "switch", "-q", "-c", "melhoria/x")
        self.git(copia, "remote", "set-url", "origin", self.ORIGIN + "/")
        self.assertIn(f"(já criada) (CLONE-NOME-UNICO): `{copia}`", self.ler())

    def clone_do_developer(self):
        """wt/x-developer: clone do mesmo origin em melhoria/x, limpo, com o arquivo `a` commitado."""
        dev = self.wt / "x-developer"
        self.git(self.tmp, "clone", "-q", str(self.origem), str(dev))
        self.git(dev, "remote", "set-url", "origin", self.ORIGIN)
        self.git(dev, "switch", "-q", "-c", "melhoria/x")
        (dev / "a").write_text("a")
        self.git(dev, "add", "a")
        self.git(dev, "commit", "-q", "-m", "a")
        return dev

    def test_gitfile_para_o_git_de_outro_agente_nao_conta(self):
        """S3 da segurança do PR 1272: a pasta com `.git` (gitfile) para o `.git` do clone de outro agente e os arquivos da árvore
        não é a cópia do papel (o commit cairia no repositório e na ref dele). Sonda: wt/x-architect com `.git` =
        `gitdir: wt/x-developer/.git` e os arquivos da árvore; `copia_sugerida(raiz, "melhoria/x", "architect", True)`"""
        dev = self.clone_do_developer()
        pasta = self.wt / "x-architect"
        pasta.mkdir()
        (pasta / ".git").write_text(f"gitdir: {dev / '.git'}\n")
        (pasta / "a").write_text("a")
        self.assertEqual(self.reusada("architect"), f"{pasta}-2")
        self.assertEqual(self.reusada("developer"), str(dev))  # o clone próprio segue valendo para o dono

    def test_worktree_do_clone_de_outro_agente_nao_conta(self):
        """S4 da segurança do PR 1272: a worktree do clone de outro agente (repositório dele, não o do pedido) não é a cópia do papel.
        Sonda: `git -C wt/x-developer worktree add wt/x-designer melhoria/x` (developer em --detach); `copia_sugerida(raiz, "melhoria/x", "designer", True)`"""
        dev = self.clone_do_developer()
        self.git(dev, "switch", "-q", "--detach")
        self.git(dev, "worktree", "add", "-q", str(self.wt / "x-designer"), "melhoria/x")
        self.assertEqual(self.reusada("designer"), str(self.wt / "x-designer-2"))

    def test_gitfile_para_a_worktree_de_outro_agente_no_pedido_nao_conta(self):
        """A pasta com gitfile para a worktree de outro agente no repositório do pedido tem o git-common-dir dele, mas não é uma
        worktree registrada: não é a cópia do papel (o commit moveria a branch e o índice da outra)."""
        self.worktree("x-developer")
        admin = self.raiz / ".git" / "worktrees" / "x-developer"
        self.assertTrue((admin / "HEAD").is_file())
        pasta = self.wt / "x-architect"
        pasta.mkdir()
        (pasta / ".git").write_text(f"gitdir: {admin}\n")
        self.assertEqual(self.reusada("architect"), f"{pasta}-2")
        self.assertEqual(self.reusada("developer"), str(self.wt / "x-developer"))

    def test_sem_origin_no_repositorio_do_pedido_nada_conta(self):
        """Falha fechada: sem o origin do repositório do pedido não há com o que comparar; a cópia, também sem origin, não sai
        como já criada (dois origins ausentes não são o mesmo)."""
        copia = self.worktree("x-dev-exemplo")
        self.git(self.raiz, "remote", "remove", "origin")
        self.git(self.origem, "remote", "remove", "origin")
        self.assertIn(f"(novo) (CLONE-NOME-UNICO): `{copia}-2`", self.ler())

    def test_parecer_nao_reusa_a_copia_e_cria_o_clone_de_revisao(self):
        copia = self.worktree("x-dev-exemplo")
        ler = self.ler(etapa="review")
        self.assertIn(f"`forge-copia clone {copia}-2 --branch melhoria/x --papel dev-exemplo --revisao --instalar`", ler)
        self.assertNotIn("já criada", ler)


# v048 E4.1: a origem local clona do remoto dela (FORGE-COPIA-ORIGEM-LOCAL), a worktree parte da branch remota e desfaz a branch
# que criou quando falha (FORGE-COPIA-FALHA-SEM-DESFAZER) e o clone D2 nasce destacado na base (FORGE-COPIA-D2).
AUTOR = ("-c", "user.name=t", "-c", "user.email=t@t")


class Comum(Base):
    def commit(self, repo, branch, msg):
        """Commit novo em `repo`, na branch dada (criada se falta); devolve o sha."""
        self.git(repo, "switch", "-q", "-C", branch)
        self.git(repo, *AUTOR, "commit", "-q", "--allow-empty", "-m", msg)
        return self.git(repo, "rev-parse", "HEAD").stdout.strip()

    def head(self, d):
        return self.git(d, "rev-parse", "HEAD").stdout.strip()

    def tem_ref(self, repo, ref):
        return self.git(repo, "for-each-ref", ref).stdout.strip() != ""


class OrigemLocal(Comum):
    """O repositório principal não faz fetch no sandbox: a develop dele fica velha e a branch remota falta nele."""

    def setUp(self):
        super().setUp()
        self.remoto = self.fora / "remoto"
        self.git(self.fora, "clone", "-q", str(self.origem), str(self.remoto))
        self.dev_remota = self.commit(self.remoto, "develop", "nova no remoto")
        self.branch_remota = self.commit(self.remoto, "melhoria/r", "r")
        self.git(self.remoto, "switch", "-q", "develop")
        self.git(self.origem, "remote", "set-url", "origin", str(self.remoto))

    def test_pasta_local_clona_da_url_do_remoto_e_parte_da_develop_dele(self):
        d = self.pasta / "o1"
        r = self.copia("clone", str(d), "--branch", "melhoria/x", "--origem", str(self.origem))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.head(d), self.dev_remota)
        self.assertIn("clono do remoto origin dela", r.stderr)

    def test_branch_so_no_remoto_parte_do_head_remoto(self):
        d = self.pasta / "o2"
        r = self.copia("clone", str(d), "--branch", "melhoria/r", "--origem", str(self.origem))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.head(d), self.branch_remota)

    def test_url_relativa_vale_a_partir_da_origem(self):
        self.git(self.origem, "remote", "set-url", "origin", "../../../fora/remoto")
        d = self.pasta / "o3"
        r = self.copia("clone", str(d), "--branch", "melhoria/x", "--origem", str(self.origem), cwd=self.fora)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.head(d), self.dev_remota)

    def test_pasta_local_sem_remoto_origin_e_recusada(self):
        self.git(self.origem, "remote", "remove", "origin")
        d = self.pasta / "o4"
        r = self.copia("clone", str(d), "--branch", "melhoria/x", "--origem", str(self.origem))
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("pasta local sem remoto origin", r.stderr)
        self.assertFalse(d.exists())


class Worktree(Comum):
    def test_branch_que_ja_existe_no_remoto_parte_do_head_dela(self):
        remoto = self.commit(self.origem, "outra", "remota")
        self.git(self.origem, "switch", "-q", "develop")
        self.git(self.origem, "update-ref", "refs/remotes/origin/melhoria/w", remoto)
        d = self.pasta / "wt" / "w1"
        r = self.copia("worktree", str(d), "--branch", "melhoria/w")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.head(d), remoto)
        self.assertIn("já existe no remoto", r.stderr)

    def test_worktree_que_falha_apaga_a_branch_que_criou(self):
        (self.pasta / "arq").write_text("x")
        r = self.copia("worktree", str(self.pasta / "arq" / "w"), "--branch", "melhoria/w")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertFalse(self.tem_ref(self.origem, "refs/heads/melhoria/w"), "a branch criada pela worktree que falhou não fica")
        self.assertIn("apaguei a branch melhoria/w", r.stderr)

    def test_branch_que_ja_existia_fica_quando_a_worktree_falha(self):
        self.git(self.origem, "branch", "melhoria/w", "develop")
        r = self.copia("worktree", str(self.pasta / "wt" / "w2"), "--branch", "melhoria/w")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertTrue(self.tem_ref(self.origem, "refs/heads/melhoria/w"), "só a branch nova sai; a que já existia fica")
        self.assertIn("não criei a worktree de melhoria/w: a branch já existe", r.stderr)

    def test_branch_criada_por_outro_no_meio_fica_e_a_worktree_sai_1(self):
        """Outro processo cria a branch logo antes de a worktree criá-la (git de embrulho no PATH): ela fica e nada a apaga."""
        real = shutil.which("git", path=self.env["PATH"])
        fal, marca = self.pasta / "fal", self.pasta / "marca"
        fal.mkdir()
        (fal / "git").write_text(
            '#!/bin/sh\ncase " $* " in *" update-ref -m "*|*" worktree add "*)\n'
            f'  [ -e "{marca}" ] || {{ : > "{marca}"; "{real}" branch melhoria/w develop; }} ;;\nesac\nexec "{real}" "$@"\n')
        (fal / "git").chmod(0o755)
        self.env["PATH"] = f"{fal}:{self.env['PATH']}"
        r = self.copia("worktree", str(self.pasta / "wt" / "w4"), "--branch", "melhoria/w")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertTrue(marca.exists(), "o embrulho não rodou")
        self.assertTrue(self.tem_ref(self.origem, "refs/heads/melhoria/w"), "a branch do outro processo fica")
        self.assertNotIn("apaguei", r.stderr)

    def test_base_que_nao_existe_sai_1_com_as_refs_tentadas(self):
        r = self.copia("worktree", str(self.pasta / "wt" / "w3"), "--branch", "melhoria/w", "--base", "nada")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("nenhuma destas refs existe no clone: origin/melhoria/w, nada, origin/nada", r.stderr)
        self.assertFalse(self.tem_ref(self.origem, "refs/heads/melhoria/w"))


class D2(Comum):
    def test_clone_d2_nasce_destacado_na_develop_sem_branch(self):
        self.commit(self.origem, "main", "main")  # o clone nasce na main: a develop só existe como origin/develop
        dev = self.git(self.origem, "rev-parse", "develop").stdout.strip()
        d = self.pasta / "d2"
        r = self.copia("clone", str(d), "--origem", str(self.origem), "--d2")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.head(d), dev)
        self.assertEqual(self.branch_de(d), "", "o clone D2 fica destacado")
        self.assertIn(f"criei o clone D2 destacado em {dev} (de origin/develop)", r.stderr)

    def test_branch_remota_chamada_none_nao_desvia_o_d2(self):
        dev = self.git(self.origem, "rev-parse", "develop").stdout.strip()
        self.commit(self.origem, "None", "none")
        self.git(self.origem, "switch", "-q", "develop")
        d = self.pasta / "d2n"
        r = self.copia("clone", str(d), "--origem", str(self.origem), "--d2")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.head(d), dev)

    def test_d2_sem_a_base_apaga_o_clone(self):
        d = self.pasta / "d2b"
        r = self.copia("clone", str(d), "--origem", str(self.origem), "--d2", "--base", "origin/nada")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertFalse(d.exists())
        self.assertIn("não criei o clone D2: nenhuma destas refs existe no clone: origin/nada;", r.stderr)

    def test_d2_com_branch_revisao_ou_worktree_e_recusado(self):
        for extra in (["clone", "--origem", str(self.origem), "--branch", "melhoria/x"],
                      ["clone", "--origem", str(self.origem), "--revisao"], ["worktree"]):
            with self.subTest(extra=extra):
                d = self.pasta / "d2r"
                r = self.copia(extra[0], str(d), *extra[1:], "--d2")
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn("--d2 é só do clone", r.stderr)
                self.assertFalse(d.exists())

    def test_d2_em_destino_ocupado_sugere_nome_unico(self):
        (self.pasta / "d2").mkdir()
        (self.pasta / "d2" / "x").write_text("x")
        r = self.copia("clone", str(self.pasta / "d2"), "--origem", str(self.origem), "--d2")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn(f"use o nome único {self.pasta / 'd2-2'}", r.stderr)


if __name__ == "__main__":
    unittest.main()
