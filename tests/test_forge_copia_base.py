"""bin/forge-copia base --atualizar|--desligar (COPIA-BASE-OBJETOS, corte C1 do COPIA-LEVE-DISCO): a base de objetos nua por
repositório, fora do sandbox, com os ataques do desenho (docs/arquitetura/copia-leve-disco.md, linhas C1) antes do código.

O git remoto é falso (AR-4): o `subprocess.run` do módulo troca a URL https do origin por um repositório nu local só no clone
e no fetch, e grava o comando como o módulo o montou; nada vai à rede. O ambiente do teste é limpo (sem GIT_*, sem
SANDBOX_RUNTIME herdado) e a pasta de estado é temporária."""
import fcntl
import hashlib
import io
import os
import shutil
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
        if {URL, URL + ".git"} & set(cmd) and ("clone" in cmd or "fetch" in cmd):  # o clone da cópia vem com o .git do origin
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
            cmd = [f"file://{self.remoto}" if x in (URL, URL + ".git") else "GIT_ALLOW_PROTOCOL=file" if x == "GIT_ALLOW_PROTOCOL=https" else x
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
        """O os.access da pasta de estado, de objetos/ e da base como o sandbox o dá (bind somente leitura: falso); o resto, real."""
        real, casa = os.access, {str(self.estado / "forge"), str(self.base.parent), str(self.base)}
        return mock.patch.object(MOD.os, "access", lambda p, modo, *a, **kw: pode if str(p) in casa else real(p, modo, *a, **kw))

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
