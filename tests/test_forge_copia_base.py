"""bin/forge-copia base --atualizar|--desligar (COPIA-BASE-OBJETOS, corte C1 do COPIA-LEVE-DISCO): a base de objetos nua por
repositório, fora do sandbox, com os ataques do desenho (docs/arquitetura/copia-leve-disco.md, linhas C1) antes do código.

O git remoto é falso (AR-4): o `subprocess.run` do módulo troca a URL https do origin por um repositório nu local só no clone
e no fetch, e grava o comando como o módulo o montou; nada vai à rede. O ambiente do teste é limpo (sem GIT_*, sem
SANDBOX_RUNTIME herdado) e a pasta de estado é temporária. O modo local (origin fora do GitHub, v049 E1.3983) roda de verdade,
com o git e o com_teto do módulo; os ataques A1 a A14 são os de docs/security/ameacas/v049-copia-base-origin-proprio.md."""
import contextlib
import fcntl
import hashlib
import io
import os
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import time
import unittest
import zlib
from contextlib import redirect_stderr, redirect_stdout
from importlib.machinery import SourceFileLoader
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import remoto_sem_manutencao, sem_git_herdado  # noqa: E402

BIN = Path(__file__).resolve().parent.parent / "bin" / "forge-copia"
MOD = SourceFileLoader("forge_copia_base", str(BIN)).load_module()
URL = "https://github.com/dono/repo"
ID = hashlib.sha256(URL.encode()).hexdigest()[:16]
REAL, COM_TETO = subprocess.run, MOD.com_teto
PROPRIA = "https://git.exemplo.org:8443/grupo/sub/repo"  # origin fora do GitHub: a base nasce do principal, sem rede


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.tmp = Path(t.name).resolve()
        self.home, self.estado = self.tmp / "home", self.tmp / "estado"
        (self.home / ".forge-contrib").mkdir(parents=True)
        self.env = sem_git_herdado({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LANG": "C.UTF-8"},
                                   HOME=str(self.home), GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
                                   XDG_STATE_HOME=str(self.estado))
        trabalho, self.remoto, self.principal = self.tmp / "trabalho", self.tmp / "remoto.git", self.tmp / "principal"
        self.git(self.tmp, "init", "-q", "-b", "develop", str(trabalho))
        self.c1 = self.commit(trabalho, "c1")
        self.git(self.tmp, "clone", "-q", "--bare", str(trabalho), str(self.remoto))
        remoto_sem_manutencao(self.remoto)
        self.git(self.tmp, "clone", "-q", str(self.remoto), str(self.principal))
        self.git(self.principal, "remote", "set-url", "origin", URL + ".git")
        self.trabalho, self.chamadas, self.todos, self.falha, self.apos_clone = trabalho, [], [], None, None
        self.base = self.estado / "forge" / "objetos" / f"{ID}.git"
        self.novo = Path(f"{self.base}.novo")
        self.urls, self.antes_do_git = {URL, URL + ".git"}, None
        volta = os.getcwd()
        self.addCleanup(os.chdir, volta)
        os.chdir(self.principal)

    def git(self, cwd, *a):
        return REAL(["git", *a], cwd=cwd, env=self.env, capture_output=True, text=True, check=True)

    def commit(self, repo, msg):
        self.git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", msg)
        return self.git(repo, "rev-parse", "HEAD").stdout.strip()

    def falso(self, cmd, *a, **kw):
        """O git remoto falso: só o clone e o fetch na URL do origin vão ao repositório nu local, por file:// (o transporte, como
        na rede: o --reference vale e o objeto que o principal tem não vem do remoto); o resto roda como veio."""
        self.todos.append(list(cmd))
        if self.urls & set(cmd) and ("clone" in cmd or "fetch" in cmd):  # o clone da cópia vem com o .git do origin
            self.chamadas.append(list(cmd))
            if cmd[0] == "/usr/bin/env":
                self.assertEqual(kw.get("timeout"), MOD.TETO_BASE_S, "o git fora do sandbox roda com o teto (qa A1)")
            if self.falha in cmd:
                if "clone" in cmd:  # o clone interrompido deixa um repositório nu pela metade, como o git faz
                    REAL(["git", "init", "-q", "--bare", cmd[-1]], env=self.env, capture_output=True, check=True)
                    remoto_sem_manutencao(cmd[-1])
                    (Path(cmd[-1]) / "metade").write_text("x")
                if self.teto:
                    raise subprocess.TimeoutExpired(cmd, 1)
                return subprocess.CompletedProcess(cmd, 128)
            cmd = [f"file://{self.remoto}" if x in self.urls else "GIT_ALLOW_PROTOCOL=file" if x == "GIT_ALLOW_PROTOCOL=https" else x
                   for x in cmd]
            r = REAL(cmd, *a, **kw)
            if "clone" in cmd and self.apos_clone:
                self.apos_clone(Path(cmd[-1]))
            return r
        return REAL(cmd, *a, **kw)

    def no_grupo(self, cmd, teto):
        """O com_teto: o git na URL do origin vai ao remoto falso; o resto roda no com_teto de verdade (antes_do_git é o ataque)."""
        if self.urls & set(cmd) and ("clone" in cmd or "fetch" in cmd):
            try:
                return self.falso(cmd, timeout=teto).returncode
            except subprocess.TimeoutExpired:
                return 124
        self.todos.append(list(cmd))
        if self.falha in cmd:
            return 124 if self.teto else 128
        if self.antes_do_git:
            self.antes_do_git(cmd)
        return COM_TETO(cmd, teto)

    def rodar(self, *args, falha=None, teto=False, **env):
        self.falha, self.teto, tela = falha, teto, io.StringIO()
        with mock.patch.dict(os.environ, {**self.env, **env}, clear=True), mock.patch.object(MOD, "com_teto", self.no_grupo), \
                mock.patch.object(MOD.subprocess, "run", self.falso), redirect_stderr(tela), redirect_stdout(tela):
            rc = MOD.main(list(args))
        return rc, tela.getvalue()

    def escritas(self):
        """Os git que criam ou buscam objetos, na rede ou no principal."""
        return [c for c in self.todos if {"clone", "fetch", "init"} & set(c)]

    def na_base(self, *a):
        return REAL(["git", "--git-dir", str(self.base), *a], env=self.env, capture_output=True, text=True)

    def solto(self, objetos, nome, conteudo):
        caminho = Path(objetos) / nome[:2] / nome[2:]
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.unlink(missing_ok=True)  # o objeto do clone local pode ser hardlink do remoto: troca o arquivo, não o conteúdo
        caminho.write_bytes(zlib.compress(b"blob %d\0" % len(conteudo) + conteudo))

    def allow(self, arq, livre):
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_text('{"sandbox": {"filesystem": {"allowWrite": ["%s"]}}}' % livre, encoding="utf-8")


class Atualizar(Base):
    def test_cria_a_base_nua_com_os_objetos_do_origin_e_sem_gc(self):
        rc, err = self.rodar("base", "--atualizar")
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.na_base("rev-parse", "--is-bare-repository").stdout.strip(), "true")
        self.assertEqual(self.na_base("cat-file", "-t", self.c1).stdout.strip(), "commit")
        self.assertEqual(self.na_base("config", "gc.auto").stdout.strip(), "0")
        self.assertEqual(self.na_base("config", "maintenance.auto").stdout.strip(), "false")
        self.assertEqual(self.na_base("config", "remote.origin.url").stdout.strip(), URL)
        self.assertEqual(self.na_base("config", "forge.conferida").stdout.strip(), "true")
        self.assertFalse(os.path.lexists(self.novo), "a base só fica pelo rename do .novo")
        clone = self.chamadas[0]
        for item in ("GIT_ALLOW_PROTOCOL=https", "GIT_CONFIG_GLOBAL=/dev/null", "core.hooksPath=/dev/null",
                     "protocol.ext.allow=never", "--dissociate", "--bare"):
            self.assertIn(item, clone)
        self.assertEqual(clone[:2], ["/usr/bin/env", "-i"], "ambiente positivo, nada herdado (AR-3)")

    def test_de_novo_traz_o_commit_novo_do_origin(self):
        self.assertEqual(self.rodar("base", "--atualizar")[0], 0)
        c2 = self.commit(self.trabalho, "c2")
        self.git(self.trabalho, "push", "-q", str(self.remoto), "develop")
        rc, err = self.rodar("base", "--atualizar")
        self.assertEqual(rc, 0, err)
        self.assertIn("fetch", self.chamadas[-1])
        self.assertNotIn("--prune", self.chamadas[-1], "sem prune: a ref que sai do origin fica na base (qa A5)")
        self.assertEqual(len([c for c in self.todos if "fsck" in c]), 1, "a base com forge.conferida não roda o fsck de novo")
        self.assertEqual(self.na_base("rev-parse", "refs/heads/develop").stdout.strip(), c2)

    def test_na_worktree_o_github_segue_pela_rede(self):
        """O .git de uma worktree é um arquivo: só o modo local (E1.3983) pede a pasta de verdade."""
        self.git(self.principal, "worktree", "add", "-q", "--detach", str(self.tmp / "wt"))
        os.chdir(self.tmp / "wt")
        rc, err = self.rodar("base", "--atualizar")
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.na_base("cat-file", "-t", self.c1).stdout.strip(), "commit")

    def test_fetch_que_falha_ou_estoura_o_teto_avisa_e_a_base_segue(self):
        self.assertEqual(self.rodar("base", "--atualizar")[0], 0)
        for teto in (False, True):
            with self.subTest(teto=teto):
                rc, err = self.rodar("base", "--atualizar", falha="fetch", teto=teto)
                self.assertEqual(rc, 1, err)
                self.assertIn("aviso", err)
                self.assertEqual(self.na_base("cat-file", "-t", self.c1).stdout.strip(), "commit")

    def test_desligar_apaga_a_base(self):
        self.assertEqual(self.rodar("base", "--atualizar")[0], 0)
        rc, err = self.rodar("base", "--desligar")
        self.assertEqual(rc, 0, err)
        self.assertFalse(os.path.lexists(self.base))


class Ataques(Base):
    """Uma linha da tabela "Ataques antes do código" (C1) por teste; cada um cai sem a barreira."""

    def assertNadaRodou(self, rc, err):
        self.assertEqual(rc, 2, err)
        self.assertIn("recusado", err)
        self.assertEqual(self.escritas(), [], "recusa antes de qualquer git que cria ou busca")
        self.assertFalse(os.path.lexists(self.base))

    def test_estado_dentro_do_allow_write_recusa_com_o_motivo(self):
        for casa in (self.home / ".forge-contrib" / "estado", self.principal / "estado"):
            with self.subTest(casa=casa):
                rc, err = self.rodar("base", "--atualizar", XDG_STATE_HOME=str(casa))
                self.assertNadaRodou(rc, err)
                self.assertIn("sandbox deixa o agente escrever", err)
                self.assertFalse((casa / "forge").exists())

    def test_allow_write_do_repositorio_vale_e_item_que_nao_e_texto_e_ignorado(self):
        livre = self.tmp / "livre"
        (self.principal / ".claude").mkdir()
        (self.principal / ".claude" / "settings.json").write_text(
            '{"sandbox": {"filesystem": {"allowWrite": [7, "%s"]}}}' % livre, encoding="utf-8")
        rc, err = self.rodar("base", "--atualizar", XDG_STATE_HOME=str(livre / "estado"))
        self.assertNadaRodou(rc, err)
        self.assertIn(str(livre), err)

    def test_url_fora_da_lista_positiva_recusa_sem_rodar_git(self):
        marca = self.tmp / "ssh-rodou"
        self.git(self.principal, "config", "core.sshCommand", f"touch {marca}")
        for url in ("ext::sh -c touch% /tmp/x", "file:///etc/x", "git@github.com:dono/repo.git", "ssh://git@github.com/dono/repo",
                    "https://github.com/../repo",
                    "https://github.com/dono/repo/../x", "http://github.com/dono/repo", "https://github.com/dono/re po"):
            with self.subTest(url=url):
                self.git(self.principal, "config", "remote.origin.url", url)
                rc, err = self.rodar("base", "--atualizar")
                self.assertNadaRodou(rc, err)
                self.assertIn("lista positiva", err)
        self.assertFalse(marca.exists())

    def test_host_que_so_parece_o_github_vai_ao_modo_local_e_nenhum_git_recebe_a_url(self):
        for url in ("https://github.com.evil/dono/repo", "https://evil/github.com/dono/repo"):
            with self.subTest(url=url):
                self.todos.clear()
                self.git(self.principal, "config", "remote.origin.url", url)
                rc, err = self.rodar("base", "--atualizar")
                self.assertEqual(rc, 0, err)
                self.assertEqual([c for c in self.escritas() if url in c], [])
                self.assertIn("GIT_ALLOW_PROTOCOL=file", [c for c in self.todos if "fetch" in c][0])

    def test_base_de_outro_repositorio_recusa(self):
        self.assertEqual(self.rodar("base", "--atualizar")[0], 0)
        self.na_base("config", "remote.origin.url", "https://github.com/outro/repo")
        self.chamadas.clear()
        rc, err = self.rodar("base", "--atualizar")
        self.assertEqual(rc, 2, err)
        self.assertIn("outro/repo", err)
        self.assertEqual(self.chamadas, [], "nenhum fetch na base de outro")

    def test_link_na_base_em_objetos_ou_no_novo_recusa_sem_tocar_o_alvo(self):
        alvo = self.tmp / "alvo"
        for link in (self.base.parent, self.base, self.novo):
            for modo in ("--atualizar", "--desligar"):
                with self.subTest(link=link.name, modo=modo):
                    alvo.mkdir(exist_ok=True)
                    (alvo / "fica").write_text("x")
                    link.parent.mkdir(parents=True, exist_ok=True)
                    link.symlink_to(alvo, target_is_directory=True)
                    rc, err = self.rodar("base", modo)
                    self.assertEqual(rc, 2, err)
                    self.assertIn("link simbólico", err)
                    self.assertEqual(sorted(os.listdir(alvo)), ["fica"])
                    self.assertEqual(self.chamadas, [])
                    link.unlink()

    def test_dentro_do_sandbox_recusa_sem_base_pela_metade(self):
        rc, err = self.rodar("base", "--atualizar", SANDBOX_RUNTIME="1")
        self.assertNadaRodou(rc, err)
        self.assertIn("fora do sandbox", err)
        self.assertFalse(self.estado.exists())

    def test_pasta_de_estado_que_nao_se_escreve_recusa(self):
        self.estado.write_text("arquivo no lugar da pasta")
        rc, err = self.rodar("base", "--atualizar")
        self.assertEqual(rc, 2, err)
        self.assertIn("não consegui travar", err)
        self.assertEqual(self.chamadas, [])

    def test_outra_atualizacao_rodando_recusa(self):
        self.base.parent.mkdir(parents=True)
        fd = os.open(f"{self.base}.trava", os.O_RDWR | os.O_CREAT, 0o600)
        self.addCleanup(os.close, fd)
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        rc, err = self.rodar("base", "--atualizar")
        self.assertNadaRodou(rc, err)

    def test_novo_de_uma_criacao_interrompida_sai_na_proxima(self):
        self.novo.mkdir(parents=True)
        (self.novo / "metade").write_text("x")
        rc, err = self.rodar("base", "--atualizar")
        self.assertEqual(rc, 0, err)
        self.assertFalse(os.path.lexists(self.novo))
        self.assertFalse((self.base / "metade").exists())

    def test_clone_que_falha_ou_estoura_o_teto_nao_deixa_base_nem_novo(self):
        for teto in (False, True):
            with self.subTest(teto=teto):
                rc, err = self.rodar("base", "--atualizar", falha="clone", teto=teto)
                self.assertEqual(rc, 1, err)
                self.assertFalse(os.path.lexists(self.base))
                self.assertFalse(os.path.lexists(self.novo))


class Veneno(Base):
    """E1.2154 (A1 e S1 da segurança no PR 1487): o principal, que o agente escreve, não põe objeto falso na base."""

    def test_objeto_trocado_no_principal_nao_chega_a_base(self):
        (self.trabalho / "f.txt").write_text("do remoto\n")
        self.git(self.trabalho, "add", "f.txt")
        self.commit(self.trabalho, "c2")
        self.git(self.trabalho, "push", "-q", str(self.remoto), "develop")
        self.git(self.principal, "fetch", "-q", str(self.remoto), "develop:refs/remotes/origin/develop")
        blob = self.git(self.trabalho, "rev-parse", "HEAD:f.txt").stdout.strip()
        self.solto(self.principal / ".git" / "objects", blob, b"falso\n")
        self.assertEqual(self.git(self.principal, "cat-file", "-p", blob).stdout, "falso\n", "a sonda S1 armada")
        rc, err = self.rodar("base", "--atualizar")
        self.assertEqual(rc, 1, err)
        self.assertIn("não confere com o hash", err)
        self.assertFalse(os.path.lexists(self.base))
        self.assertFalse(os.path.lexists(self.novo))

    def test_novo_que_depende_do_principal_nao_vira_base(self):
        self.apos_clone = lambda novo: (novo / "objects" / "info" / "alternates").write_text(f"{self.principal}/.git/objects\n")
        rc, err = self.rodar("base", "--atualizar")
        self.assertEqual(rc, 1, err)
        self.assertIn("alternates", err)
        self.assertFalse(os.path.lexists(self.base))
        self.assertFalse(os.path.lexists(self.novo))

    def test_base_sem_a_marca_passa_pelo_fsck_antes_do_fetch(self):
        self.assertEqual(self.rodar("base", "--atualizar")[0], 0)
        self.na_base("config", "--unset", "forge.conferida")
        rc, err = self.rodar("base", "--atualizar")
        self.assertEqual(rc, 0, err)
        self.assertEqual(len([c for c in self.todos if "fsck" in c]), 2)
        self.assertEqual(self.na_base("config", "forge.conferida").stdout.strip(), "true")
        self.na_base("config", "--unset", "forge.conferida")
        self.solto(self.base / "objects", "ab" * 20, b"nao confere\n")
        self.chamadas.clear()
        rc, err = self.rodar("base", "--atualizar")
        self.assertEqual(rc, 1, err)
        self.assertIn("--desligar", err)
        self.assertEqual(self.chamadas, [], "a base que não confere não recebe fetch")
        self.assertEqual(self.na_base("config", "forge.conferida").stdout.strip(), "")


class Cruzamento(Base):
    """E1.2154 (A2 da segurança; A2 e A3 do QA): a pasta de estado e o allowWrite se cruzam nas duas direções, em todo settings
    que dá allowWrite, também por link."""

    def assertRecusa(self, **env):
        rc, err = self.rodar("base", "--atualizar", **env)
        self.assertEqual(rc, 2, err)
        self.assertIn("se cruzam", err)
        self.assertEqual(self.chamadas, [])
        self.assertFalse(os.path.lexists(self.base))

    def test_allow_write_dentro_da_pasta_de_estado_recusa_em_todo_settings(self):
        dentro = self.estado / "forge" / "objetos"
        for arq in (self.principal / ".claude" / "settings.json", self.principal / ".claude" / "settings.local.json",
                    self.home / ".claude" / "settings.json"):
            with self.subTest(arq=arq):
                self.allow(arq, dentro)
                self.assertRecusa()
                arq.unlink()

    def test_allow_write_do_settings_do_forge_vale(self):
        forge = self.tmp / "forge"
        self.allow(forge / ".claude" / "settings.json", self.estado)
        with mock.patch.object(MOD, "__file__", str(forge / "bin" / "forge-copia")):
            self.assertRecusa()

    def test_link_vale_pelo_caminho_real(self):
        (self.tmp / "ln").symlink_to(self.principal, target_is_directory=True)
        with self.subTest("XDG_STATE_HOME por link para o repositório"):
            self.assertRecusa(XDG_STATE_HOME=str(self.tmp / "ln" / "estado"))
        self.estado.mkdir()
        (self.tmp / "ln-estado").symlink_to(self.estado, target_is_directory=True)
        self.allow(self.principal / ".claude" / "settings.json", self.tmp / "ln-estado")
        with self.subTest("allowWrite por link para a pasta de estado"):
            self.assertRecusa()

    def test_trava_como_link_recusa_sem_tocar_o_alvo(self):
        alvo = self.tmp / "alvo-trava"
        alvo.write_text("fica")
        self.base.parent.mkdir(parents=True)
        Path(f"{self.base}.trava").symlink_to(alvo)
        for modo in ("--atualizar", "--desligar"):
            with self.subTest(modo=modo):
                rc, err = self.rodar("base", modo)
                self.assertEqual(rc, 2, err)
                self.assertEqual(self.chamadas, [])
                self.assertEqual(alvo.read_text(), "fica")


class Clone(Base):
    """C2 do COPIA-LEVE-DISCO (E1.2170, COPIA-CLONE-BASE): o clone da cópia lê os objetos da base conferida por
    --reference-if-able. Uma linha C2 da tabela "Ataques antes do código" por teste; cada um cai sem a barreira."""

    def setUp(self):
        super().setUp()
        (self.trabalho / "f.txt").write_text("do remoto\n")
        self.git(self.trabalho, "add", "f.txt")
        self.c2 = self.commit(self.trabalho, "c2")  # só no remoto e na base: o principal ficou no c1
        self.git(self.trabalho, "push", "-q", str(self.remoto), "develop")

    def com_base(self):
        rc, err = self.rodar("base", "--atualizar")
        self.assertEqual(rc, 0, err)
        self.chamadas.clear()

    def clonar(self, nome="copia", origem=None, *extra, **env):
        destino = self.home / ".forge-contrib" / nome
        rc, err = self.rodar("clone", str(destino), *(extra or ("--branch", "melhoria/x")), "--origem", str(origem or self.principal),
                             **env)
        return rc, err, destino

    def da_copia(self, destino, *a):
        return REAL(["git", "-C", str(destino), *a], env=self.env, capture_output=True, text=True)

    def referencia(self):
        clone = [c for c in self.chamadas if "clone" in c][-1]
        return clone[clone.index("--reference-if-able") + 1] if "--reference-if-able" in clone else None

    def alternates(self, destino):
        arq = destino / ".git" / "objects" / "info" / "alternates"
        return arq.read_text().split() if arq.exists() else []

    def assertClonaSemBase(self, motivo, origem=None, nome="copia", **env):
        rc, err, destino = self.clonar(nome, origem, **env)
        self.assertEqual(rc, 0, err)
        self.assertIsNone(self.referencia(), "sem a base conferida, nada de --reference")
        self.assertEqual(self.alternates(destino), [])
        self.assertIn("aviso", err)
        self.assertIn(motivo, err)
        self.assertEqual((destino / "f.txt").read_text(), "do remoto\n", "o clone de hoje, com o conteúdo do origin")

    def base_solta(self):
        """A base com os objetos soltos, fora do pacote (o git lê o pacote antes do solto): devolve o blob de f.txt, que a sonda troca."""
        fora = self.tmp / "pacotes"
        fora.mkdir()
        for pacote in (self.base / "objects" / "pack").glob("pack-*"):
            shutil.move(pacote, fora / pacote.name)
        for pacote in fora.glob("*.pack"):
            with open(pacote, "rb") as f:
                REAL(["git", "--git-dir", str(self.base), "unpack-objects", "-q"], stdin=f, env=self.env, check=True)
        return self.git(self.trabalho, "rev-parse", "HEAD:f.txt").stdout.strip()

    def test_com_a_base_conferida_a_copia_le_os_objetos_dela(self):
        self.com_base()
        rc, err, destino = self.clonar()
        self.assertEqual(rc, 0, err)
        self.assertNotIn("aviso", err)
        self.assertEqual(self.referencia(), str(self.base))
        self.assertEqual(self.alternates(destino), [str(self.base / "objects")])
        self.assertEqual(list((destino / ".git" / "objects" / "pack").glob("*.pack")), [], "nada do histórico repetido na cópia")
        self.assertEqual(self.da_copia(destino, "rev-parse", "HEAD").stdout.strip(), self.c2)

    def test_a_referencia_e_so_a_base_de_estado_nunca_o_principal_outra_copia_ou_argumento(self):
        self.com_base()
        rc, err, outra = self.clonar("outra")
        self.assertEqual(rc, 0, err)
        for nome, origem, extra in (("pelo-principal", self.principal, ()), ("pela-url", URL, ()),
                                    ("com-base", self.principal, ("--branch", "melhoria/y", "--base", "develop"))):
            with self.subTest(nome=nome):
                rc, err, destino = self.clonar(nome, origem, *extra)
                self.assertEqual(rc, 0, err)
                self.assertEqual(self.referencia(), str(self.base))
                self.assertEqual(self.alternates(destino), [str(self.base / "objects")])
                for alheio in (self.principal, outra):
                    self.assertNotIn(str(alheio), " ".join(self.chamadas[-1]))

    def test_origin_fora_da_lista_positiva_nao_usa_base_mesmo_com_a_marca(self):
        self.com_base()
        fora = f"file://{self.remoto}"
        falsa = self.estado / "forge" / "objetos" / (hashlib.sha256(fora.encode()).hexdigest()[:16] + ".git")
        shutil.copytree(self.base, falsa)  # uma base com a marca no <id> do origin fora da lista: nunca vale
        rc, err, destino = self.clonar(origem=fora)
        self.assertEqual(rc, 0, err)
        self.assertNotIn("--reference-if-able", next(c for c in reversed(self.todos) if "clone" in c))
        self.assertEqual(self.alternates(destino), [])
        self.assertIn("https://github.com/<dono>/<repo>", err)

    def test_sem_base_clona_como_hoje_e_avisa(self):
        self.assertClonaSemBase("não existe")

    def test_base_ilegivel_clona_como_hoje_e_avisa(self):
        self.base.parent.mkdir(parents=True)
        self.base.write_text("arquivo no lugar da base")
        self.assertClonaSemBase("não se lê")

    def test_base_sem_a_marca_e_com_objeto_falso_nao_e_referencia(self):
        self.com_base()
        self.na_base("config", "--unset", "forge.conferida")
        blob = self.git(self.trabalho, "rev-parse", "HEAD:f.txt").stdout.strip()
        self.solto(self.base / "objects", blob, b"falso\n")
        self.assertClonaSemBase("forge.conferida")

    def test_base_que_e_link_nao_e_referencia(self):
        self.com_base()
        longe = self.tmp / "longe.git"
        self.base.rename(longe)
        self.base.symlink_to(longe, target_is_directory=True)
        self.assertClonaSemBase("link")

    def test_objetos_que_e_link_nao_e_referencia(self):
        self.com_base()
        longe = self.tmp / "objetos-longe"
        self.base.parent.rename(longe)
        self.base.parent.symlink_to(longe, target_is_directory=True)
        self.assertClonaSemBase("link")

    def test_pasta_de_estado_que_o_sandbox_escreve_nao_vale_no_clone_em_todo_settings(self):
        """S1 da segurança (PR 1488, A1): o allowWrite que cobre a pasta de estado depois da marca. O --atualizar recusa, e o clone
        também deixa a base, com o blob de f.txt trocado nela: a cópia sai com o conteúdo do origin."""
        self.com_base()
        self.solto(self.base / "objects", self.base_solta(), b"falso\n")
        forge, dentro = self.tmp / "forge", self.estado / "forge" / "objetos"
        for n, arq in enumerate((forge / ".claude" / "settings.json", self.principal / ".claude" / "settings.json",
                                 self.principal / ".claude" / "settings.local.json", self.home / ".claude" / "settings.json")):
            with self.subTest(arq=arq), mock.patch.object(MOD, "__file__", str(forge / "bin" / "forge-copia")):
                self.allow(arq, dentro)
                rc, err = self.rodar("base", "--atualizar")
                self.assertEqual(rc, 2, err)
                self.assertIn("se cruzam", err)
                self.assertClonaSemBase("se cruzam", nome=f"copia-{n}")
                arq.unlink()

    def test_allow_write_da_origem_local_vale_no_clone_rodado_de_fora_dela(self):
        """A1 da segurança (PR 1488): o clone rodado de fora de um repositório confere também o settings da --origem local."""
        self.com_base()
        self.allow(self.principal / ".claude" / "settings.json", self.estado)
        os.chdir(self.home)
        self.assertClonaSemBase("se cruzam")

    def test_allow_write_do_repositorio_vale_no_clone_rodado_de_uma_subpasta(self):
        """A1 da segurança (PR 1488): de uma subpasta, o settings que conta é o da raiz do repositório de onde o clone roda."""
        self.com_base()
        self.allow(self.principal / ".claude" / "settings.json", self.estado)
        (self.principal / "sub").mkdir()
        os.chdir(self.principal / "sub")
        self.assertClonaSemBase("se cruzam", origem=URL)

    def escreve_o_estado(self, pode):
        """O os.access da pasta de estado e do que há nela como o sandbox o dá (bind somente leitura: falso); o resto, real."""
        real, casa = os.access, self.estado / "forge"
        return mock.patch.object(MOD.os, "access", lambda p, modo, *a, **kw: pode if casa in (Path(p), *Path(p).parents)
                                 else real(p, modo, *a, **kw))

    def test_dentro_do_sandbox_a_base_que_ele_escreve_nao_vale_de_fora_do_repositorio_nem_de_outra_copia(self):
        """S3 e S4 da segurança (PR 1488, A3): o allowWrite do settings.local.json do principal cobre a pasta de estado, e o clone
        com --origem https roda de fora de repositório (S3) ou da cópia do agente (S4), que não veem esse settings. Dentro do
        sandbox, a base que o próprio processo pode escrever não vale, de qualquer pasta corrente."""
        self.com_base()
        rc, err, minha = self.clonar("minha", URL)  # a cópia do agente, clonada antes, sem o settings.local.json
        self.assertEqual(rc, 0, err)
        self.allow(self.principal / ".claude" / "settings.local.json", self.estado / "forge" / "objetos")
        self.solto(self.base / "objects", self.base_solta(), b"falso\n")
        for sonda, pasta in (("S3", self.home), ("S4", minha)):
            with self.subTest(sonda), self.escreve_o_estado(True):
                os.chdir(pasta)
                self.assertClonaSemBase("se cruzam", origem=URL, nome=f"copia-{sonda}", SANDBOX_RUNTIME="1")

    def test_dentro_do_sandbox_a_base_que_ele_nao_escreve_vale(self):
        """A3 da segurança (PR 1488): o bind somente leitura do sandbox na pasta de estado deixa a base valer no clone."""
        self.com_base()
        with self.escreve_o_estado(False):
            rc, err, destino = self.clonar(SANDBOX_RUNTIME="1")
        self.assertEqual(rc, 0, err)
        self.assertNotIn("aviso", err)
        self.assertEqual(self.referencia(), str(self.base))

    def test_base_com_alternates_ou_objects_como_link_nao_e_referencia(self):
        """S2 da segurança (PR 1488, A2): o blob de f.txt sai da base e vai trocado para mal/objects, que o alternates da base lista;
        a base que depende de outra pasta de objetos não vale, como no conferir do C1."""
        self.com_base()
        blob = self.base_solta()
        (self.base / "objects" / blob[:2] / blob[2:]).unlink()
        mal = self.tmp / "mal" / "objects"
        self.solto(mal, blob, b"falso\n")
        alternates = self.base / "objects" / "info" / "alternates"
        alternates.parent.mkdir(exist_ok=True)
        alternates.write_text(f"{mal}\n")
        with self.subTest("alternates na base"):
            self.assertClonaSemBase("alternates")
        alternates.unlink()
        self.solto(self.base / "objects", blob, b"do remoto\n")
        longe = self.tmp / "objects-longe"
        (self.base / "objects").rename(longe)
        (self.base / "objects").symlink_to(longe, target_is_directory=True)
        with self.subTest("objects/ da base como link"):
            self.assertClonaSemBase("alternates", nome="copia-link")

    def test_o_clone_nao_grava_a_arvore_da_branch_padrao_antes_do_switch(self):
        """A1 do review (PR 1488, achado do C0b): o clone sai sem checkout, e só o switch grava a árvore do ponto pedido; vale na
        branch nova, na branch padrão (seguir_a_branch) e no --d2, cada um com a árvore inteira e o status limpo no fim."""
        def so_o_git(destino):
            self.assertEqual([p.name for p in destino.iterdir()], [".git"], "a árvore da branch padrão foi gravada no clone")
        self.apos_clone = so_o_git
        for nome, extra in (("nova", ("--branch", "melhoria/x")), ("padrao", ("--branch", "develop")), ("d2", ("--d2",))):
            with self.subTest(nome=nome):
                rc, err, destino = self.clonar(nome, None, *extra)
                self.assertEqual(rc, 0, err)
                self.assertEqual((destino / "f.txt").read_text(), "do remoto\n")
                self.assertEqual(self.da_copia(destino, "status", "--porcelain").stdout, "")

    def test_base_corrompida_o_clone_traz_o_que_falta_do_origin(self):
        self.com_base()
        for pacote in (self.base / "objects" / "pack").glob("*.pack"):
            pacote.chmod(0o644)  # o git grava o pacote só leitura: fora de root, o write sem isto dá PermissionError (CI)
            pacote.write_bytes(pacote.read_bytes()[:100])
        rc, err, destino = self.clonar()
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.alternates(destino), [str(self.base / "objects")])
        self.assertEqual((destino / "f.txt").read_text(), "do remoto\n")
        self.assertEqual(self.da_copia(destino, "log", "--format=%H").stdout.split(), [self.c2, self.c1])

    def test_commit_novo_na_copia_fica_nela_e_a_base_nao_muda(self):
        self.com_base()
        antes = self.na_base("count-objects", "-v").stdout
        rc, err, destino = self.clonar()
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.alternates(destino), [str(self.base / "objects")])
        novo = self.commit(destino, "da cópia")
        self.assertEqual(self.da_copia(destino, "cat-file", "-t", novo).stdout.strip(), "commit")
        self.assertNotEqual(self.na_base("cat-file", "-e", novo).returncode, 0)
        self.assertEqual(self.na_base("count-objects", "-v").stdout, antes)

    def test_gc_numa_copia_nao_tira_objeto_da_base_nem_da_outra_copia(self):
        self.com_base()
        antes = self.na_base("count-objects", "-v").stdout
        (rc_a, err_a, a), (rc_b, err_b, b) = self.clonar("a"), self.clonar("b")
        self.assertEqual((rc_a, rc_b), (0, 0), err_a + err_b)
        self.assertEqual(self.alternates(b), [str(self.base / "objects")])
        self.commit(a, "da cópia a")
        self.git(a, "gc", "-q", "--prune=now")
        self.assertEqual(self.na_base("count-objects", "-v").stdout, antes)
        self.assertEqual(self.da_copia(b, "fsck", "--full").returncode, 0)

    def test_limpar_e_a_sombra_do_varrer_contam_o_commit_que_so_a_base_tem(self):
        self.com_base()
        rc, err, destino = self.clonar("fechamento", None, "--d2")
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.alternates(destino), [str(self.base / "objects")])
        self.git(destino, "remote", "set-url", "origin", URL + ".git")  # o falso trocou a URL no clone
        rc, err = self.rodar("limpar", str(destino), "--seco")
        self.assertEqual(rc, 0, f"o commit que só a base tem conta como na origem: {err}")
        (destino / ".git" / "objects" / "info" / "alternates").write_text(f"{self.tmp}/nada/objects\n")  # alternates reescrito
        with mock.patch.dict(os.environ, self.env, clear=True):
            with MOD.sombra(str(destino), False, str(self.principal / ".git")) as g:
                rc = REAL([*g, "cat-file", "-e", self.c2], capture_output=True).returncode
        self.assertEqual(rc, 0, "a sombra lista a base: o alternates da cópia não muda o veredito")


class Proprio(Base):
    """v049 E1.3983 (corte K1): o origin fora do GitHub. A base nasce do `.git` do principal, pelo fetch local, sem rede."""

    def setUp(self):
        super().setUp()
        self.origin(PROPRIA)

    def origin(self, url):
        self.git(self.principal, "remote", "set-url", "origin", url)
        self.base = self.estado / "forge" / "objetos" / (hashlib.sha256(url.encode()).hexdigest()[:16] + ".git")
        self.novo, self.urls = Path(f"{self.base}.novo"), {url}

    def blob_no_principal(self, conteudo="do remoto\n"):
        """Um commit do origin com f.txt, trazido ao principal: (commit, blob)."""
        (self.trabalho / "f.txt").write_text(conteudo)
        self.git(self.trabalho, "add", "f.txt")
        c = self.commit(self.trabalho, "f")
        self.git(self.trabalho, "push", "-q", str(self.remoto), "develop")
        self.git(self.principal, "fetch", "-q", str(self.remoto), "develop:refs/remotes/origin/develop")
        return c, self.git(self.trabalho, "rev-parse", "HEAD:f.txt").stdout.strip()

    def outro(self):
        """Outro repositório, com outro histórico e outro origin: (pasta, commit)."""
        pasta = self.tmp / "outro"
        self.git(self.tmp, "init", "-q", "-b", "develop", str(pasta))
        c = self.commit(pasta, "outro")
        self.git(pasta, "update-ref", "refs/remotes/origin/develop", c)
        self.git(pasta, "remote", "add", "origin", "https://git.exemplo.org/outro/repo")
        return pasta, c

    def refs(self):
        return self.na_base("for-each-ref", "--format=%(refname)").stdout.split()

    def assertSemBase(self, rc, err, motivo):
        self.assertEqual(rc, 1, err)
        self.assertIn(motivo, err)
        self.assertFalse(os.path.lexists(self.base))
        self.assertFalse(os.path.lexists(self.novo))


class AtualizarProprio(Proprio):
    def test_cria_do_principal_sem_rede_e_sem_nada_dele_alem_dos_objetos(self):
        rc, err = self.rodar("base", "--atualizar")
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.refs(), ["refs/heads/develop"], "sem o HEAD do origin")
        self.assertEqual(self.na_base("rev-parse", "refs/heads/develop").stdout.strip(), self.c1)
        for chave, valor in (("gc.auto", "0"), ("maintenance.auto", "false"), ("remote.origin.url", PROPRIA),
                             ("forge.conferida", "true"), ("core.bare", "true")):
            self.assertEqual(self.na_base("config", "--local", chave).stdout.strip(), valor, chave)  # o ambiente do teste tem gc.auto 0
        self.assertEqual(self.chamadas, [], "nenhum git recebe a URL")
        self.assertFalse(os.path.lexists(self.novo))
        self.assertFalse((self.base / "hooks").exists(), "--template= : nenhum gancho nem arquivo do modelo do git")
        fetch, = (c for c in self.todos if "fetch" in c)
        self.assertEqual(fetch[:2], ["/usr/bin/env", "-i"])
        self.assertEqual([x for x in fetch if x.startswith("GIT_ALLOW_PROTOCOL=")][-1], "GIT_ALLOW_PROTOCOL=file")
        self.assertIn(str(self.principal / ".git"), fetch)
        for cmd in self.todos:
            self.assertFalse([x for x in cmd if "--reference" in x or x == "clone"], "nunca --reference nem clone do principal")

    def test_a_copia_nova_le_a_base_e_nao_repete_o_historico(self):
        self.blob_no_principal()
        self.assertEqual(self.rodar("base", "--atualizar")[0], 0)
        destino = self.home / ".forge-contrib" / "copia"
        rc, err = self.rodar("clone", str(destino), "--branch", "melhoria/x", "--origem", str(self.principal))
        self.assertEqual(rc, 0, err)
        self.assertNotIn("aviso", err)
        self.assertEqual((destino / ".git/objects/info/alternates").read_text().split(), [str(self.base / "objects")])
        self.assertEqual([p for p in (destino / ".git/objects").rglob("*") if p.is_file() and p.name != "alternates"], [])
        self.assertEqual((destino / "f.txt").read_text(), "do remoto\n")

    def test_de_novo_traz_o_commit_novo_sem_refazer_o_fsck(self):
        self.assertEqual(self.rodar("base", "--atualizar")[0], 0)
        c2, _ = self.blob_no_principal()
        rc, err = self.rodar("base", "--atualizar")
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.na_base("rev-parse", "refs/heads/develop").stdout.strip(), c2)
        self.assertEqual(len([c for c in self.todos if "fsck" in c]), 1)
        self.assertEqual(len([c for c in self.todos if "init" in c]), 1)

    def test_ref_que_vira_pasta_no_origin_nao_prende_a_base(self):
        """A12: a branch `a` apagada e recriada como `a/b`."""
        self.git(self.principal, "update-ref", "refs/remotes/origin/a", self.c1)
        self.assertEqual(self.rodar("base", "--atualizar")[0], 0)
        self.git(self.principal, "update-ref", "-d", "refs/remotes/origin/a")
        self.git(self.principal, "update-ref", "refs/remotes/origin/a/b", self.c1)
        rc, err = self.rodar("base", "--atualizar")
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.refs(), ["refs/heads/a/b", "refs/heads/develop"])

    def test_tag_e_branch_locais_do_principal_nao_entram(self):
        """A11: --no-tags e só refs/remotes/origin."""
        self.git(self.principal, "tag", "local")
        self.git(self.principal, "branch", "minha")
        self.assertEqual(self.rodar("base", "--atualizar")[0], 0)
        self.assertEqual(self.refs(), ["refs/heads/develop"])


class AtaquesProprio(Proprio, Ataques):
    """A13 e A14: as guardas da base de objetos valem iguais com o origin próprio (os mesmos testes do GitHub)."""

    def test_base_de_outro_repositorio_recusa(self):
        self.assertEqual(self.rodar("base", "--atualizar")[0], 0)
        self.na_base("config", "remote.origin.url", "https://u:valor-ficticio@git.exemplo.org/outro/repo")
        self.todos.clear()
        rc, err = self.rodar("base", "--atualizar")
        self.assertEqual(rc, 2, err)
        self.assertIn("git.exemplo.org/outro/repo", err)
        self.assertNotIn("valor-ficticio", err)
        self.assertEqual(self.escritas(), [])

    def test_clone_que_falha_ou_estoura_o_teto_nao_deixa_base_nem_novo(self):
        for falha in ("init", "gc.auto", "fetch", "fsck"):
            for teto in (False, True):
                with self.subTest(falha=falha, teto=teto):
                    rc, err = self.rodar("base", "--atualizar", falha=falha, teto=teto)
                    self.assertSemBase(rc, err, "aviso")
                    self.assertNotIn("nenhuma ref", err, "o motivo é a falha, não a base vazia")

    def test_morte_antes_da_troca_de_nome_nao_deixa_base_e_a_rodada_seguinte_cria(self):
        with mock.patch.object(MOD.os, "rename", side_effect=KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
            self.rodar("base", "--atualizar")
        self.assertFalse(os.path.lexists(self.base))
        self.assertTrue(self.novo.exists(), "a sonda armada: o corte deixou o .novo")
        rc, err = self.rodar("base", "--atualizar")
        self.assertEqual(rc, 0, err)
        self.assertFalse(os.path.lexists(self.novo))
        self.assertEqual(self.refs(), ["refs/heads/develop"])


class CruzamentoProprio(Proprio, Cruzamento):
    """A14 com o origin próprio."""


class Principal(Proprio):
    """O que o agente escreve no `.git` do principal, e o que a base faz com isso (A1 a A3, A7 a A9)."""

    def test_git_dentro_do_git_nao_e_servido(self):
        """A1: sem o --strict, o upload-pack serve o .git/.git/ plantado."""
        pasta, plantado = self.outro()
        shutil.copytree(pasta / ".git", self.principal / ".git" / ".git")
        rc, err = self.rodar("base", "--atualizar")
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.na_base("rev-parse", "refs/heads/develop").stdout.strip(), self.c1)
        self.assertNotEqual(self.na_base("cat-file", "-e", plantado).returncode, 0)

    def assertNadaNasceu(self):
        rc, err = self.rodar("base", "--atualizar")
        self.assertEqual(rc, 2, err)
        self.assertIn("pasta de verdade", err)
        self.assertEqual(self.escritas(), [])
        self.assertFalse((self.estado / "forge" / "objetos").exists())

    def test_git_com_commondir_link_ou_arquivo_recusa(self):
        """A2: o commondir plantado faria a URL e as refs saírem de outro repositório."""
        pasta, _ = self.outro()
        dele, longe = self.principal / ".git", self.tmp / "git-longe"
        with self.subTest("commondir"):
            (dele / "commondir").write_text(f"{pasta}/.git\n")
            self.assertNadaNasceu()
            (dele / "commondir").unlink()
        dele.rename(longe)
        with self.subTest("link"):
            dele.symlink_to(longe, target_is_directory=True)
            self.assertNadaNasceu()
            dele.unlink()
        with self.subTest("arquivo"):
            dele.write_text(f"gitdir: {longe}\n")
            self.assertNadaNasceu()

    def test_commondir_que_aparece_depois_da_url_nao_chega_ao_fetch(self):
        """A2: a segunda conferência, logo antes do fetch, na criação e na atualização."""
        pasta, _ = self.outro()
        commondir = self.principal / ".git" / "commondir"

        def planta(cmd):
            if "init" in cmd or "fsck" in cmd:
                commondir.write_text(f"{pasta}/.git\n")
        self.antes_do_git = planta
        self.assertSemBase(*self.rodar("base", "--atualizar"), "pasta de verdade")
        self.assertEqual([c for c in self.todos if "fetch" in c], [])
        self.antes_do_git = None
        commondir.unlink()
        self.assertEqual(self.rodar("base", "--atualizar")[0], 0)
        self.na_base("config", "--unset", "forge.conferida")  # o fsck volta a rodar, e o ataque entra nele
        self.todos.clear()
        self.antes_do_git = planta
        rc, err = self.rodar("base", "--atualizar")
        self.assertEqual(rc, 1, err)
        self.assertEqual([c for c in self.todos if "fetch" in c], [])
        self.assertEqual(self.refs(), ["refs/heads/develop"])

    def test_commondir_que_some_antes_da_conferencia_nao_da_a_url(self):
        """A2: o commondir só no instante do rev-parse; a URL sai do .git conferido, e a base é a deste origin."""
        pasta, _ = self.outro()
        commondir, real = self.principal / ".git" / "commondir", self.falso

        def pisca(cmd, *a, **kw):
            if "--git-common-dir" not in cmd:
                return real(cmd, *a, **kw)
            commondir.write_text(f"{pasta}/.git\n")
            r = real(cmd, *a, **kw)
            self.assertIn(str(pasta), r.stdout, "a sonda armada")
            commondir.unlink()
            return r
        self.falso = pisca
        rc, err = self.rodar("base", "--atualizar")
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.na_base("config", "remote.origin.url").stdout.strip(), PROPRIA)

    def test_principal_raso_ou_sem_refs_do_origin_nao_vira_base_vazia(self):
        """A3: o fetch e o fsck dão 0 sem nenhuma ref; a base vazia não vale."""
        self.blob_no_principal()
        with self.subTest("sem refs"):
            self.git(self.principal, "remote", "set-head", "origin", "-d")
            self.git(self.principal, "update-ref", "-d", "refs/remotes/origin/develop")
            self.assertSemBase(*self.rodar("base", "--atualizar"), "nenhuma ref")
        with self.subTest("raso"):
            self.principal = self.tmp / "raso"
            self.git(self.tmp, "clone", "-q", "--depth", "1", f"file://{self.remoto}", str(self.principal))
            self.assertTrue((self.principal / ".git" / "shallow").exists(), "a sonda armada")
            self.origin(PROPRIA)
            os.chdir(self.principal)
            self.assertSemBase(*self.rodar("base", "--atualizar"), "nenhuma ref")

    def pack_trocado(self, blob, falso):
        """Um pack com o conteúdo falso cujo índice diz que ele é o `blob` (formato v2, um objeto só)."""
        pacotes = self.principal / ".git" / "objects" / "pack"

        def git(entrada, *a):
            return REAL(["git", *a], cwd=self.trabalho, env=self.env, input=entrada, capture_output=True, check=True).stdout
        pack = git(git(falso, "hash-object", "-w", "--stdin"), "pack-objects", "-q", str(pacotes / "pack")).decode().strip()
        idx, sha = pacotes / f"pack-{pack}.idx", bytes.fromhex(blob)
        dado = idx.read_bytes()
        corpo = dado[:8] + b"".join(struct.pack(">I", i >= sha[0]) for i in range(256)) + sha + dado[8 + 1024 + 20:-20]
        idx.chmod(0o644)
        idx.write_bytes(corpo + hashlib.sha1(corpo).digest())

    def test_objeto_falso_do_principal_nao_entra_na_base(self):
        """A7: solto, por alternates do principal e por índice de pack trocado, na criação e na base já conferida."""
        objetos = self.principal / ".git" / "objects"
        for incremento, forma in ((i, f) for i in (False, True) for f in ("solto", "alternates", "pack")):
            with self.subTest(forma=forma, incremento=incremento):
                if incremento:
                    self.assertEqual(self.rodar("base", "--atualizar")[0], 0)
                antes = self.na_base("rev-parse", "refs/heads/develop").stdout
                _, blob = self.blob_no_principal(f"do remoto {forma} {incremento}\n")
                legitimo, alternates = objetos / blob[:2] / blob[2:], objetos / "info" / "alternates"
                guardado = legitimo.read_bytes()
                legitimo.unlink()
                if forma == "solto":
                    self.solto(objetos, blob, b"falso\n")
                elif forma == "alternates":
                    self.solto(self.tmp / "mal", blob, b"falso\n")
                    alternates.write_text(f"{self.tmp}/mal\n")
                else:
                    self.pack_trocado(blob, b"falso\n")
                self.assertEqual(self.git(self.principal, "cat-file", "-p", blob).stdout, "falso\n", "a sonda armada")
                rc, err = self.rodar("base", "--atualizar")
                self.assertEqual(rc, 1, err)
                self.assertFalse(os.path.lexists(self.novo))
                if incremento:
                    self.assertEqual(self.na_base("rev-parse", "refs/heads/develop").stdout, antes, "a ref não anda")
                    self.assertNotIn("falso", self.na_base("cat-file", "-p", blob).stdout)
                    self.assertEqual(self.rodar("base", "--desligar")[0], 0)
                else:
                    self.assertFalse(os.path.lexists(self.base))
                alternates.unlink(missing_ok=True)
                shutil.rmtree(objetos / "pack")
                (objetos / "pack").mkdir()
                legitimo.parent.mkdir(exist_ok=True)
                legitimo.unlink(missing_ok=True)
                legitimo.write_bytes(guardado)

    def hostil(self):
        """A config do principal com as chaves que rodam programa, direta e por include, gravando a marca."""
        marca, dele, gancho, ganchos = self.tmp / "marca", self.principal / ".git", self.tmp / "gancho", self.tmp / "ganchos"
        gancho.write_text(f'#!/bin/sh\ntouch {marca}\nexec "$@"\n')
        gancho.chmod(0o755)
        ganchos.mkdir()
        shutil.copy(gancho, ganchos / "reference-transaction")
        chaves = (("uploadpack.packObjectsHook", gancho), ("core.fsmonitor", gancho), ("core.alternateRefsCommand", gancho),
                  ("core.sshCommand", gancho), ("core.hooksPath", ganchos), ("remote.x.uploadpack", f"{gancho} git-upload-pack"),
                  ("remote.x.url", self.remoto), ("remote.x.promisor", "true"), ("core.repositoryformatversion", "1"),
                  ("extensions.partialclone", "x"))
        for arq in (dele / "config", dele / "incluida"):
            for chave, valor in chaves:
                self.git(self.tmp, "config", "--file", str(arq), chave, str(valor))
        self.git(self.tmp, "config", "--file", str(dele / "config"), "include.path", "incluida")
        return marca, gancho

    def com_upload_pack(self, de, para):
        self.assertIn(de, MOD.UPLOAD_PACK)
        return mock.patch.object(MOD, "UPLOAD_PACK", MOD.UPLOAD_PACK.replace(de, para))

    def test_config_hostil_do_principal_nao_executa_nada(self):
        """A8, com controle positivo: o mesmo gancho em escopo protegido, e a busca preguiçosa ligada, gravam a marca."""
        _, blob = self.blob_no_principal()
        marca, gancho = self.hostil()
        with self.subTest("com todos os objetos"):
            rc, err = self.rodar("base", "--atualizar")
            self.assertEqual(rc, 0, err)
            self.assertFalse(marca.exists())
        with self.subTest("controle: o gancho em escopo protegido"):
            protegido = self.tmp / "protegido"
            protegido.write_text(f"[uploadpack]\n\tpackObjectsHook = {gancho}\n")
            self.assertEqual(self.rodar("base", "--desligar")[0], 0)
            with self.com_upload_pack("GIT_CONFIG_GLOBAL=/dev/null", f"GIT_CONFIG_GLOBAL={protegido}"):
                self.rodar("base", "--atualizar")
            self.assertTrue(marca.exists(), "o gancho não funciona, e o teste não prova nada")
            marca.unlink()
        self.assertEqual(self.rodar("base", "--desligar")[0], 0)
        (self.principal / ".git" / "objects" / blob[:2] / blob[2:]).unlink()
        with self.subTest("com objeto ausente"):
            self.assertSemBase(*self.rodar("base", "--atualizar"), "aviso")
            self.assertFalse(marca.exists())
        with self.subTest("controle: a busca preguiçosa ligada"):
            with self.com_upload_pack("GIT_NO_LAZY_FETCH=1", "GIT_NO_LAZY_FETCH=0"):
                self.rodar("base", "--atualizar")
            self.assertTrue(marca.exists(), "o programa do remoto não funciona, e o teste não prova nada")

    def vivos(self):
        """As linhas de comando dos processos que citam a pasta deste teste (o próprio teste não a cita)."""
        achados = []
        for p in Path("/proc").glob("[0-9]*/cmdline"):
            with contextlib.suppress(OSError):
                achados.append(p.read_bytes())
        return [linha for linha in achados if str(self.tmp).encode() in linha]

    def fifo(self):
        """O FIFO que prende o git. No fim, solta o git que a falha do teste deixaria preso (ele seguraria a saída de quem o roda):
        abrir a outra ponta acorda o leitor, sem kill, porque no sandbox o /proc mostra pids de outro namespace."""
        caminho = self.principal / ".git" / "objects" / "info" / "alternates"

        def soltar():
            if caminho.exists():
                ponta = os.open(caminho, os.O_RDWR | os.O_NONBLOCK)
                caminho.unlink()
                os.close(ponta)
        self.addCleanup(soltar)
        return caminho

    def assertNenhumVivo(self):
        fim = time.monotonic() + 10
        while self.vivos() and time.monotonic() < fim:
            time.sleep(0.05)
        self.assertEqual(self.vivos(), [])

    def test_fifo_no_principal_para_no_teto_sem_deixar_processo(self):
        """A9: o git preso num FIFO sai com o grupo inteiro. O FIFO nasce no fetch: há versão do git que já para nele no rev-parse."""
        fifo = self.fifo()
        self.antes_do_git = lambda cmd: os.mkfifo(fifo) if "fetch" in cmd else None
        with mock.patch.object(MOD, "TETO_BASE_S", 1):
            self.assertSemBase(*self.rodar("base", "--atualizar"), "124")
        self.assertNenhumVivo()

    def test_leitura_da_raiz_que_prende_para_no_teto_e_recusa(self):
        """A9: o rev-parse no principal também tem teto; sem a raiz, nada roda."""
        real = self.falso

        def preso(cmd, *a, **kw):
            if "--show-toplevel" not in cmd:
                return real(cmd, *a, **kw)
            return REAL(["sleep", "30"], **kw)
        self.falso, inicio = preso, time.monotonic()
        with mock.patch.object(MOD, "TETO_BASE_S", 1):
            rc, err = self.rodar("base", "--atualizar")
        self.assertEqual(rc, 2, err)
        self.assertIn("não disse a raiz", err)
        self.assertLess(time.monotonic() - inicio, 20)
        self.assertEqual(self.escritas(), [])
        self.assertFalse(self.estado.exists())

    def test_corte_do_atalho_nao_deixa_o_git_vivo(self):
        """A9: o `timeout` do atalho manda SIGTERM ao script (o terminal que fecha, SIGHUP); o git, em sessão própria, sai com ele."""
        fifo = self.fifo()
        fora = tempfile.TemporaryDirectory()  # o vivos() procura a pasta do teste na linha de comando, e o script não conta
        self.addCleanup(fora.cleanup)
        script = Path(fora.name) / "corte.py"
        script.write_text(f"""import os, signal, sys
from importlib.machinery import SourceFileLoader
MOD = SourceFileLoader("forge_copia_corte", {str(BIN)!r}).load_module()
for s in (signal.SIGTERM, signal.SIGHUP):
    signal.signal(s, signal.SIG_DFL)  # quem roda o teste pode ignorar o SIGHUP
real = MOD.com_teto
def com_teto(cmd, teto):
    if "fetch" in cmd and not os.path.exists({str(fifo)!r}):
        os.mkfifo({str(fifo)!r})
    return real(cmd, teto)
MOD.com_teto = com_teto
sys.exit(MOD.main(["base", "--atualizar"]))
""")
        for sinal in (signal.SIGTERM, signal.SIGHUP):
            with self.subTest(sinal=sinal):
                fifo.unlink(missing_ok=True)
                p = subprocess.Popen([sys.executable, "-B", "-I", str(script)], cwd=self.principal, env=self.env,
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                self.addCleanup(p.wait)
                self.addCleanup(p.kill)
                fim = time.monotonic() + 30
                while not any(b"upload-pack" in c for c in self.vivos()) and time.monotonic() < fim:
                    time.sleep(0.05)
                self.assertTrue(self.vivos(), "a sonda armada: o git preso no FIFO")
                p.send_signal(sinal)
                self.assertEqual(p.wait(30), 128 + sinal)
                self.assertNenhumVivo()
                self.assertFalse(os.path.lexists(self.base))

    def test_sinal_dentro_do_popen_ainda_mata_o_grupo(self):
        """A9: o sinal que chega antes de o Popen devolver o pid não deixa o git órfão."""
        real, criados = subprocess.Popen, []

        def popen(*a, **kw):
            criados.append(real(*a, **kw))
            os.kill(os.getpid(), signal.SIGTERM)
            return criados[0]
        inicio = time.monotonic()
        with mock.patch.object(MOD.subprocess, "Popen", popen), self.assertRaises(SystemExit) as saida:
            COM_TETO(["sleep", "30"], 60)
        self.assertEqual(saida.exception.code, 128 + signal.SIGTERM)
        self.assertEqual(criados[0].returncode, -signal.SIGKILL)
        self.assertLess(time.monotonic() - inicio, 20)

    def test_sinal_ignorado_segue_ignorado_e_o_tratador_de_antes_volta(self):
        antes = signal.signal(signal.SIGHUP, signal.SIG_IGN)  # o nohup
        self.addCleanup(signal.signal, signal.SIGHUP, antes)
        termo = signal.getsignal(signal.SIGTERM)
        self.assertEqual(COM_TETO(["/bin/sh", "-c", f"kill -HUP {os.getpid()}; exit 3"], 30), 3)
        self.assertEqual(signal.getsignal(signal.SIGHUP), signal.SIG_IGN)
        self.assertEqual(signal.getsignal(signal.SIGTERM), termo)


class Lista(Proprio):
    """A4 a A6: que URL entra no modo local, e o que sai na tela."""
    FORA = ("https://github.com:443/dono/repo", "https://www.github.com/dono/repo", "https://github.com/a/b/c",
            "https://GitHub.com/dono/repo", "https://github.com./dono/repo", "https://api.github.com:443/a/b",
            "ext::sh -c x", "file:///etc/x", "ssh://git@git.exemplo.org/a/b", "git@git.exemplo.org:a/b", "http://git.exemplo.org/a/b",
            "https://usuario@git.exemplo.org/a/b", "https://git.exemplo.org/../b", "https://git.exemplo.org/a/../b",
            "https://git.exemplo.org/a%2fb/c", "https://git.exemplo.org/a/b?c=d", "https://git.exemplo.org/a/b#c",
            "https://-git.exemplo.org/a/b", "https://git.exemplo.org/-a/b", "https://git.exemplo.org/a/b\nc",
            "https://git.exemplo.org/a", "https://git.exemplo.org:123456/a/b", "https:///a/b")

    def test_url_fora_da_lista_nao_cria_nem_serve_base(self):
        for url in self.FORA:
            with self.subTest(url=url):
                self.git(self.principal, "config", "remote.origin.url", url)
                rc, err = self.rodar("base", "--atualizar")
                self.assertEqual(rc, 2, err)
                self.assertIn("lista positiva", err)
                self.assertEqual(self.escritas(), [])
                falsa = self.estado / "forge" / "objetos" / (hashlib.sha256(url.encode()).hexdigest()[:16] + ".git")
                falsa.mkdir(parents=True)
                (falsa / "config").write_text("[forge]\n\tconferida = true\n")
                with mock.patch.dict(os.environ, self.env, clear=True):
                    base, motivo = MOD.base_conferida(url, str(self.principal))
                self.assertIsNone(base)
                self.assertIn("lista positiva", motivo)
                shutil.rmtree(self.estado)

    def test_url_da_lista_cria_e_serve_a_base(self):
        for url in ("https://git.exemplo.org/a/b", "https://git.exemplo.org/grupo/sub/repo.x", "https://10.0.0.1:8443/a/b", "https://g/a/b"):
            with self.subTest(url=url):
                self.origin(url)
                rc, err = self.rodar("base", "--atualizar")
                self.assertEqual(rc, 0, err)
                with mock.patch.dict(os.environ, self.env, clear=True):
                    self.assertEqual(MOD.base_conferida(url + ".git", str(self.principal)), (str(self.base), None))

    def test_github_sem_rede_nao_cai_no_modo_local(self):
        """A4: a falha da rede nunca troca de modo, na criação nem na atualização."""
        self.origin(URL)
        self.assertSemBase(*self.rodar("base", "--atualizar", falha="clone"), "aviso")
        self.assertEqual(self.rodar("base", "--atualizar")[0], 0)
        rc, err = self.rodar("base", "--atualizar", falha="fetch")
        self.assertEqual(rc, 1, err)
        self.assertEqual([c for c in self.todos if "GIT_ALLOW_PROTOCOL=file" in c or "init" in c], [])

    def test_credencial_da_url_nunca_sai_na_tela(self):
        """A6: no aviso do clone e na recusa da base; também a senha com @."""
        for n, url in enumerate(("https://usuario:valor-ficticio@git.exemplo.org/a/b", "https://usuario:valor@ficticio@git.exemplo.org/a/b")):
            with self.subTest(url=url):
                self.origin(url)
                rc, err = self.rodar("base", "--atualizar")
                self.assertEqual(rc, 2, err)
                rc, saida = self.rodar("clone", str(self.home / ".forge-contrib" / f"c{n}"), "--branch", "melhoria/x", "--origem",
                                       str(self.principal))
                self.assertEqual(rc, 0, saida)
                for texto in (err, saida):
                    self.assertIn("https://***@git.exemplo.org/a/b", texto)
                    self.assertNotIn("ficticio", texto)
                    self.assertNotIn("usuario:", texto)


class Disco(Proprio):
    """A10: com o disco acima do limiar, a base não nasce nem cresce, nos dois modos; o --desligar segue valendo."""

    def test_disco_cheio_ou_ilegivel_nao_roda_git_e_a_base_segue(self):
        for url in (PROPRIA, URL):
            for uso in ({"return_value": MOD.LIMIAR_DISCO + 1}, {"side_effect": OSError("x")}):
                with self.subTest(url=url, uso=uso):
                    self.origin(url)
                    self.todos.clear()
                    with mock.patch.object(MOD, "uso_do_disco", **uso):
                        self.assertSemBase(*self.rodar("base", "--atualizar"), "disco")
                    self.assertEqual(self.escritas(), [])
                    self.assertEqual(self.rodar("base", "--atualizar")[0], 0)
                    self.todos.clear()
                    with mock.patch.object(MOD, "uso_do_disco", **uso):
                        rc, err = self.rodar("base", "--atualizar")
                        self.assertEqual(rc, 1, err)
                        self.assertEqual(self.escritas(), [])
                        self.assertEqual(self.refs(), ["refs/heads/develop"])
                        self.assertEqual(self.rodar("base", "--desligar")[0], 0)
                    self.assertFalse(os.path.lexists(self.base))

    def test_no_limiar_ainda_cria(self):
        with mock.patch.object(MOD, "uso_do_disco", return_value=MOD.LIMIAR_DISCO):
            self.assertEqual(self.rodar("base", "--atualizar")[0], 0)


class Opcoes(Base):
    def test_base_pede_um_so_modo_e_nenhum_destino(self):
        for args in (("base",), ("base", "--atualizar", "--desligar"), ("base", "x", "--atualizar"),
                     ("clone", "x", "--atualizar"), ("varrer", "--seco", "--desligar")):
            with self.subTest(args=args):
                rc, err = self.rodar(*args)
                self.assertEqual(rc, 2, err)
                self.assertEqual(self.chamadas, [])
                self.assertFalse(self.estado.exists())


if __name__ == "__main__":
    unittest.main()
