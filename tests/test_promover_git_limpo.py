"""E900.955: `scripts/promover-homolog.py` lê o repositório pelo mesmo git das outras ferramentas (o `git()` do bin/forge-check).

Repositório temporário com remoto local e `gh` falso, os do test_promover_homolog. Sem rede.
"""
import importlib.util
import io
import os
import subprocess
import sys
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_promover_homolog as promo  # noqa: E402  (o módulo: o repositório de brinquedo, sem herdar os testes dele)

CHAVES_DE_PARCIAL = (("remote.origin.promisor", "true"), ("remote.origin.partialclonefilter", "blob:none"),
                     ("extensions.partialClone", "origin"))


def carregar():
    spec = importlib.util.spec_from_file_location("promover_homolog", promo.SCRIPT)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def no_ambiente(*pares):
    """As variáveis que injetam `pares` (chave, valor) na config do git."""
    return {"GIT_CONFIG_COUNT": str(len(pares)),
            **{f"GIT_CONFIG_{n}_{i}": v for i, par in enumerate(pares) for n, v in zip(("KEY", "VALUE"), par)}}


class MesmoGit(promo.Promover):
    """A promoção usa a rede do usuário e só os objetos que a cópia já tem."""

    def setUp(self):
        super().setUp()
        self.pronta()
        self.marca = self.tmp / "marca"

    def programa(self, resto):
        arquivo = self.tmp / "programa.sh"
        arquivo.write_text(f'#!/bin/sh\ntouch "{self.marca}"\n{resto}\n', encoding="utf-8")
        arquivo.chmod(0o755)
        return str(arquivo)

    def test_busca_usa_a_rede_do_usuario_com_a_mesma_saida(self):
        self.roda()  # abre o PR falso: as duas rodadas comparadas o reusam
        antes = self.roda()
        self.assertEqual(antes.returncode, 0, antes.stdout + antes.stderr)
        self.git("config", "remote.origin.uploadpack", self.programa('exec git-upload-pack "$@"'))
        self.git("fetch", "-q", "origin")
        self.assertTrue(self.marca.exists(), "o caso não exercita a configuração da cópia")
        self.marca.unlink()
        depois = self.roda()
        self.assertEqual((depois.returncode, depois.stdout, depois.stderr), (0, antes.stdout, antes.stderr))
        self.assertFalse(self.marca.exists())

    def test_worktree_promove_com_a_mesma_saida(self):
        self.roda()  # abre o PR falso: as duas rodadas comparadas o reusam
        antes = self.roda()
        self.assertEqual(antes.returncode, 0, antes.stdout + antes.stderr)
        self.git("worktree", "add", "-q", "--no-track", "-b", "melhoria/y", str(self.tmp / "wt"), "develop")
        self.proj = self.tmp / "wt"
        depois = self.roda()
        self.assertEqual((depois.returncode, depois.stdout, depois.stderr), (0, antes.stdout, antes.stderr))

    def test_leitura_em_texto_e_crua(self):
        (self.proj / "x.txt").write_bytes(b"\na\r\nb\rc \xff\n")
        (self.proj / "y.txt").write_bytes(b"\na\r\nb\rc \n")
        self.git("-c", "core.autocrlf=false", "add", "x.txt", "y.txt")
        self.git("commit", "-q", "-m", "test: fim de linha")
        mod = carregar()
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.proj)
        self.assertEqual(mod.git("show", "HEAD:x.txt", cru=True).stdout, "\na\r\nb\rc \ufffd\n")
        self.assertEqual(mod.git("show", "HEAD:y.txt").stdout, "\na\nb\nc \n")
        with self.assertRaises(UnicodeDecodeError):
            mod.git("show", "HEAD:x.txt")

    def test_busca_que_falha_para_com_o_comando_e_a_correcao(self):
        self.ssh.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        r = self.roda()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("git fetch --no-tags --refmap= origin ", r.stderr)
        self.assertIn(" saiu com 128; confira a rede", r.stderr)
        self.assertEqual(self.gh_chamadas(), [])

    def test_copia_parcial_e_recusada_sem_buscar_objeto(self):
        self.git("config", "uploadpack.allowFilter", "true", cwd=self.remoto)
        parcial = self.tmp / "parcial"
        self.git("clone", "-q", "--filter=blob:none", "--no-checkout", "-b", "develop", f"file://{self.remoto}", str(parcial),
                 cwd=self.tmp)
        self.proj = parcial
        self.escrever(".claude-plugin/plugin.json", '{"name": "forge"}')
        self.git("config", "remote.origin.uploadpack", self.programa('exec git-upload-pack "$@"'))
        for args in ((), ("--dry-run",), ("--conferir-ref", self.git("rev-parse", "HEAD"))):
            with self.subTest(args=args):
                self.assert_parcial(self.roda(*args))
                self.assertFalse(self.marca.exists())
        self.git("show", "HEAD:CHANGELOG.md")
        self.assertTrue(self.marca.exists(), "o caso não exercita o objeto que falta")

    def assert_parcial(self, r):
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("esta cópia é parcial", r.stderr)
        self.assertIn("rode numa cópia completa (git clone sem --filter)", r.stderr)

    def test_cada_chave_de_copia_parcial_basta(self):
        config = self.proj / ".git" / "config"
        original = config.read_bytes()
        for chave, valor in CHAVES_DE_PARCIAL:
            with self.subTest(chave=chave):
                self.git("config", chave, valor)
                self.assert_parcial(self.roda("--dry-run"))
                config.write_bytes(original)
        with self.subTest(chave="nome de remoto fora do UTF-8"):
            config.write_bytes(original + b'[remote "\xff"]\n\tpromisor = true\n')
            self.assert_parcial(self.roda("--dry-run"))

    def test_grupo_com_o_nome_do_remoto_e_recusado_venha_de_onde_vier(self):
        # sonda S1 da segurança (volta 1), a entrada literal:
        # promoção completa em cópia de brinquedo, com o origin no endereço do Forge e o remoto da busca trocado pela config da cópia
        incluido = self.tmp / "incluido"
        self.git("config", "include.path", str(incluido))
        self.git("config", "extensions.worktreeConfig", "true")
        for membro in ("um", "dois"):  # com um membro só, o git lê o remoto, e não o grupo
            self.git("config", f"remote.{membro}.url", str(self.remoto))
            self.git("config", f"remote.{membro}.fetch", "+refs/heads/*:refs/remotes/origin/*")
            self.git("config", f"remote.{membro}.uploadpack",self.programa('exec git-upload-pack "$@"'))
        onde = {"config da cópia": ("--local",), "include": ("--file", str(incluido)), "config.worktree": ("--worktree",)}
        for nome, arquivo in onde.items():
            self.git("config", *arquivo, "remotes.origin", "um dois")
            for endereco in ("https://github.com/rodrigo-isensee/Forge", "git@github.com:rodrigo-isensee/Forge", str(self.remoto)):
                self.git("remote", "set-url", "origin", endereco)
                with self.subTest(onde=nome, endereco=endereco):
                    self.git("fetch", "-q", "origin")
                    self.assertTrue(self.marca.exists(), "o caso não exercita o grupo")
                    self.marca.unlink()
                    r = self.roda()
                    self.assertEqual((r.returncode, r.stdout), (1, ""), r.stderr)
                    self.assertIn("a config desta cópia define remotes.origin", r.stderr)
                    self.assertFalse(self.marca.exists())
                    self.assertEqual(self.gh_chamadas(), [])
            self.git("config", *arquivo, "--unset", "remotes.origin")
        self.git("remote", "set-url", "origin", promo.ORIGEM)
        self.assertEqual(self.roda().returncode, 0, "sem a chave, a mesma cópia promove")
        with self.subTest(onde="ambiente"):  # a busca também lê a config dele
            r = self.roda(env=no_ambiente(("remotes.origin", "um dois")))
            self.assertEqual((r.returncode, r.stdout), (1, ""), r.stderr)
            self.assertIn("a config desta cópia define remotes.origin", r.stderr)
            self.assertFalse(self.marca.exists())

    def test_outra_chave_que_desvia_a_busca_e_recusada(self):
        for chave in ("remote.origin.vcs", "fetch.bundleURI"):
            self.git("config", chave, "x")
            with self.subTest(chave=chave):
                r = self.roda()
                self.assertEqual((r.returncode, r.stdout), (1, ""), r.stderr)
                self.assertIn(f"a config desta cópia define {chave.lower()}", r.stderr)
            self.git("config", "--unset", chave)


class BuscaDoRepositorioCerto(promo.Promover):
    """A leva tem parecer reprovado: a promoção só pode sair com 0 se a base da comparação vier de outro lugar."""
    OUTRO = "ssh://git@outro.invalid/dono/repo"

    def setUp(self):
        super().setUp()
        self.pronta()
        self.avancar(docs__qa__d5b_md=promo.PARECER.format(p="d5b", v="reprovado"))
        self.git("push", "-q", "origin", "develop:refs/heads/melhoria/x")
        self.avancar(nota_md="x\n")  # a homolog posta em `melhoria/x` esconderia o parecer reprovado
        self.reprovada = self.git("rev-parse", "develop~1")
        self.homolog = self.git("rev-parse", "refs/remotes/origin/homolog")
        self.config = self.proj / ".git" / "config"
        self.original = self.config.read_bytes()

    def desviada(self):
        """O git comum, com a config posta, deixa a homolog local onde o desvio quer; sem isso o caso não prova nada."""
        self.git("fetch", "-q", "origin")
        self.assertEqual(self.git("rev-parse", "refs/remotes/origin/homolog"), self.reprovada, "o caso não exercita o desvio")

    def test_endereco_trocado_e_recusado_venha_de_onde_vier(self):
        # sonda S2 da segurança (volta 2), a entrada literal:
        # promoção completa em cópia de brinquedo, leva com parecer reprovado e o endereço do remoto trocado pela config da cópia
        outro = self.tmp / "outro.git"
        self.git("clone", "-q", "--bare", str(self.remoto), str(outro), cwd=self.tmp)
        promo.remoto_sem_manutencao(outro)
        self.git("update-ref", "refs/heads/homolog", self.reprovada, cwd=outro)
        self.ssh.write_text(promo.SSH_FALSO.format(remoto=self.remoto, caso=f'case "$*" in *outro.invalid*) remoto="{outro}";; esac'),
                            encoding="utf-8")
        desvio = (f"url.{self.OUTRO}.insteadOf", promo.ORIGEM)
        incluido = self.tmp / "incluido"
        self.git("config", "--file", str(incluido), *desvio)
        antigo = self.proj / ".git" / "remotes" / "origin"
        antigo.parent.mkdir(exist_ok=True)

        def na_worktree():
            self.git("config", "extensions.worktreeConfig", "true")
            self.git("config", "--worktree", *desvio)

        def pelo_arquivo_antigo():
            self.git("config", "--remove-section", "remote.origin")
            antigo.write_text(f"URL: {self.OUTRO}\nPull: +refs/heads/*:refs/remotes/origin/*\n", encoding="utf-8")

        casos = {"config da cópia": lambda: self.git("config", *desvio),
                 "include": lambda: self.git("config", "include.path", str(incluido)),
                 "config.worktree": na_worktree,
                 "endereço do origin": lambda: self.git("remote", "set-url", "origin", self.OUTRO),
                 "arquivo antigo de remoto": pelo_arquivo_antigo,
                 "config do usuário": lambda: self.git("config", "--global", *desvio)}
        for nome, desviar in casos.items():
            with self.subTest(onde=nome):
                desviar()
                self.desviada()
                self.recusada()
            self.config.write_bytes(self.original)
            (self.proj / ".git" / "config.worktree").unlink(missing_ok=True)
            antigo.unlink(missing_ok=True)
        self.git("config", "--global", "--unset", desvio[0])
        with self.subTest(onde="ambiente"):
            self.recusada(env=no_ambiente(desvio))

    def recusada(self, **opcoes):
        antes = self.refs()
        r = self.roda(**opcoes)
        self.assertEqual((r.returncode, r.stdout), (1, ""), r.stderr)
        self.assertIn(f"o origin desta cópia não leva a {promo.REPOSITORIO}", r.stderr)
        self.assertNotIn("outro.invalid", r.stderr)  # o endereço pode trazer credencial
        self.assertEqual((self.refs(), self.gh_chamadas()), (antes, []))

    def test_mapa_de_branches_da_copia_nao_vale(self):
        # sonda S3 da segurança (volta 2), a entrada literal:
        # promoção completa em cópia de brinquedo, leva com parecer reprovado e o mapa de branches da busca trocado pela config da cópia
        develop, tags = "+refs/heads/develop:refs/remotes/origin/develop", self.git("tag", "--list")
        main = self.git("rev-parse", "refs/remotes/origin/main")
        self.git("tag", "v9", "develop", cwd=self.remoto)
        for mapa in ((develop, "+refs/heads/melhoria/x:refs/remotes/origin/homolog"), (develop, "^refs/heads/homolog"),
                     ("+refs/heads/develop:refs/remotes/origin/homolog",), ("+refs/heads/develop:refs/heads/lado",), ()):
            self.config.write_bytes(self.original)
            self.git("config", "--unset-all", "remote.origin.fetch")
            for item in mapa:
                self.git("config", "--add", "remote.origin.fetch", item)
            self.git("config", "remote.origin.tagOpt", "--tags")
            for ref in ("homolog", "main"):
                self.git("update-ref", f"refs/remotes/origin/{ref}", self.reprovada)  # o que a busca desviada deixaria
            with self.subTest(mapa=mapa):
                r = self.roda()
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn("docs/qa/d5b.md: parecer 'reprovado'", r.stderr)
                self.assertEqual(self.git("rev-parse", "refs/remotes/origin/homolog", "refs/remotes/origin/main").split(),
                                 [self.homolog, main])
                self.assertEqual(self.git("tag", "--list"), tags)
                self.assertEqual(self.git("for-each-ref", "refs/heads/lado"), "", "a busca gravou onde o mapa da cópia mandou")
                self.assertEqual(self.gh_chamadas(), [])


class FormaDoEndereco(unittest.TestCase):
    """Só a forma que o git lê como o repositório do manifesto passa; o resto para antes da busca."""

    def setUp(self):
        self.mod = carregar()
        self.servidor, _, self.caminho = promo.REPOSITORIO.removeprefix("https://").partition("/")

    def buscou(self, endereco):
        chamadas = []

        def git(*args, **_):
            chamadas.append(args)
            return subprocess.CompletedProcess(args, 0, f"{endereco}\n", "")

        with mock.patch.object(self.mod, "git", git), redirect_stderr(io.StringIO()):
            try:
                self.mod.buscar()
            except SystemExit as saida:
                self.assertEqual((saida.code, len(chamadas)), (1, 1))
                return False
        self.assertEqual([c[0] for c in chamadas], ["ls-remote", "fetch"])
        return True

    def test_https_e_ssh_do_repositorio_passam(self):
        for inicio in ("https://{}/", "https://usuario@{}/", "https://x-access-token:a%40b@{}/", "ssh://{}/", "ssh://git@{}/", "git@{}:",
                       "{}:"):
            for fim in ("", ".git", "/", ".git/"):
                endereco = inicio.format(self.servidor) + self.caminho + fim
                with self.subTest(endereco=endereco):
                    self.assertTrue(self.buscou(endereco))
                    self.assertTrue(self.buscou(endereco.lower()))

    def test_o_que_o_git_le_de_outro_jeito_para(self):
        s, c = self.servidor, self.caminho
        for endereco in (f"http://{s}/{c}", f"git://{s}/{c}", f"ext::ssh {s} {c}", f"file:///{s}/{c}", f"/{s}/{c}", f"git@{s}/{c}",
                         f"{s}/{c}", f"https://outro.invalid#@{s}/{c}", f"https://outro.invalid?@{s}/{c}",
                         f"https://outro.invalid/@{s}/{c}", f"https://outro.invalid\\@{s}/{c}", f"ssh://outro.invalid#@{s}/{c}",
                         f"ssh://outro.invalid%2F@{s}/{c}", f"ssh://outro.invalid:x@{s}/{c}", f"ssh://[outro.invalid]@{s}/{c}",
                         f"[outro.invalid]@{s}:{c}", f"outro.invalid:x@{s}:{c}", f"outro.invalid#@{s}:{c}", f"-oX@{s}:{c}",
                         f"ssh://-oX@{s}/{c}", f"https://{s}.outro.invalid/{c}", f"https://{s}/{c}2", f"https://{s}/{c}/../x",
                         f"https://{s}/{c}?x", f"https://{s}/{c}#x", f"https://{s}/{c}\n", f" https://{s}/{c}", f"https://{s}:444/{c}",
                         f"https://{s.replace('.', 'x', 1)}/{c}", f"https://{s}/{c.replace('s', chr(0x17f), 1)}", "origin", ""):
            with self.subTest(endereco=endereco):
                self.assertFalse(self.buscou(endereco))


class GitQueNaoRoda(unittest.TestCase):
    """Sem o git das outras ferramentas, a promoção para; nunca recua para outro."""

    def setUp(self):
        self.mod = carregar()

    def para(self):
        with redirect_stderr(io.StringIO()) as erro, self.assertRaises(SystemExit) as saida:
            self.mod.git("rev-parse", "HEAD")
        self.assertEqual(saida.exception.code, 1)
        return erro.getvalue()

    def test_forge_check_ausente_para(self):
        with mock.patch.object(self.mod, "FORGE_CHECK", Path(os.devnull) / "forge-check"):
            self.assertIn("git rev-parse HEAD não rodou", self.para())

    def test_leitura_local_que_falha_nao_culpa_a_rede(self):
        with mock.patch.object(self.mod.forge_check(), "git", return_value=(128, b"")):
            erro = self.para()
        self.assertIn("git rev-parse HEAD saiu com 128; rode esse comando nesta cópia", erro)
        self.assertNotIn("rede", erro)

    def test_acima_do_limite_para_com_o_limite_da_promocao(self):
        self.assertEqual(self.mod.forge_check().GIT_TIMEOUT_S, 120)
        with mock.patch.object(self.mod.forge_check(), "git", side_effect=subprocess.TimeoutExpired("git", 120)):
            self.assertIn("git rev-parse HEAD passou de 120 s", self.para())


if __name__ == "__main__":
    unittest.main()
