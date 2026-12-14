"""bin/forge-copia base --atualizar|--desligar (COPIA-BASE-OBJETOS, corte C1 do COPIA-LEVE-DISCO): a base de objetos nua por
repositório, fora do sandbox, com os ataques do desenho (docs/arquitetura/copia-leve-disco.md, linhas C1) antes do código.

O git remoto é falso (AR-4): o `subprocess.run` do módulo troca a URL https do origin por um repositório nu local só no clone
e no fetch, e grava o comando como o módulo o montou; nada vai à rede. O ambiente do teste é limpo (sem GIT_*, sem
SANDBOX_RUNTIME herdado) e a pasta de estado é temporária."""
import fcntl
import hashlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
import zlib
from contextlib import redirect_stderr
from importlib.machinery import SourceFileLoader
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import remoto_sem_manutencao, sem_git_herdado  # noqa: E402

BIN = Path(__file__).resolve().parent.parent / "bin" / "forge-copia"
MOD = SourceFileLoader("forge_copia_base", str(BIN)).load_module()
URL = "https://github.com/dono/repo"
ID = hashlib.sha256(URL.encode()).hexdigest()[:16]
REAL = subprocess.run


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
        if URL in cmd and ("clone" in cmd or "fetch" in cmd):
            self.chamadas.append(list(cmd))
            self.assertEqual(kw.get("timeout"), MOD.TETO_BASE_S, "o git fora do sandbox roda com o teto (qa A1)")
            if self.falha in cmd:
                if "clone" in cmd:  # o clone interrompido deixa um repositório nu pela metade, como o git faz
                    REAL(["git", "init", "-q", "--bare", cmd[-1]], env=self.env, capture_output=True, check=True)
                    remoto_sem_manutencao(cmd[-1])
                    (Path(cmd[-1]) / "metade").write_text("x")
                if self.teto:
                    raise subprocess.TimeoutExpired(cmd, 1)
                return subprocess.CompletedProcess(cmd, 128)
            cmd = [f"file://{self.remoto}" if x == URL else "GIT_ALLOW_PROTOCOL=file" if x == "GIT_ALLOW_PROTOCOL=https" else x
                   for x in cmd]
            r = REAL(cmd, *a, **kw)
            if "clone" in cmd and self.apos_clone:
                self.apos_clone(Path(cmd[-1]))
            return r
        return REAL(cmd, *a, **kw)

    def rodar(self, *args, falha=None, teto=False, **env):
        self.falha, self.teto, err = falha, teto, io.StringIO()
        with mock.patch.dict(os.environ, {**self.env, **env}, clear=True), \
                mock.patch.object(MOD.subprocess, "run", self.falso), redirect_stderr(err):
            rc = MOD.main(list(args))
        return rc, err.getvalue()

    def na_base(self, *a):
        return REAL(["git", "--git-dir", str(self.base), *a], env=self.env, capture_output=True, text=True)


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
        self.assertEqual(self.chamadas, [], "recusa antes de qualquer git na URL")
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
                    "https://github.com.evil/dono/repo", "https://evil/github.com/dono/repo", "https://github.com/../repo",
                    "https://github.com/dono/repo/../x", "http://github.com/dono/repo", "https://github.com/dono/re po"):
            with self.subTest(url=url):
                self.git(self.principal, "config", "remote.origin.url", url)
                rc, err = self.rodar("base", "--atualizar")
                self.assertNadaRodou(rc, err)
                self.assertIn("lista positiva", err)
        self.assertFalse(marca.exists())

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

    def solto(self, objetos, nome, conteudo):
        caminho = Path(objetos) / nome[:2] / nome[2:]
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.unlink(missing_ok=True)  # o objeto do clone local pode ser hardlink do remoto: troca o arquivo, não o conteúdo
        caminho.write_bytes(zlib.compress(b"blob %d\0" % len(conteudo) + conteudo))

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

    def allow(self, arq, livre):
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_text('{"sandbox": {"filesystem": {"allowWrite": ["%s"]}}}' % livre, encoding="utf-8")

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
