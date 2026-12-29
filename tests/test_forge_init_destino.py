"""O forge-init confere o destino inteiro antes de ler ou gravar (v049 E1.4060 e E1.4140)."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402

COBRE = ("bin/forge-init",)
RAIZ = Path(__file__).resolve().parent.parent


class ForgeInitDestino(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="init-destino-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.proj, self.home, self.fora, pasta_bin = (self.tmp / n for n in ("proj", "home", "fora", "bin"))
        for p in (self.proj, self.home / ".claude", self.fora, pasta_bin):
            p.mkdir(parents=True)
        (pasta_bin / "bwrap").write_text("#!/bin/sh\n")  # o forge-init só pergunta se o bwrap existe
        (pasta_bin / "bwrap").chmod(0o755)
        self.env = sem_manutencao({"PATH": f"{pasta_bin}:{os.environ['PATH']}", "HOME": str(self.home), "LANG": "C.UTF-8",
                                   "TMPDIR": str(self.tmp), "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull})
        self.git("init", "-q")

    def git(self, *args):
        return subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@x", *args], cwd=self.proj, env=self.env,
                              capture_output=True, text=True, timeout=30)

    def init(self, *args, destino=None, timeout=60, cwd=None):
        return subprocess.run(["bash", str(RAIZ / "bin/forge-init"), "--nome", "Demo", *args, str(destino or self.proj)], cwd=cwd,
                              env=self.env, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=timeout)

    def confere_instalado(self, r, pasta):
        self.assertEqual(r.returncode, 0, r.stderr)
        modelo = RAIZ / "templates/projeto"
        arquivos = [p.relative_to(modelo) for p in modelo.rglob("*") if p.is_file()]
        self.assertGreater(len(arquivos), 20)
        self.assertEqual([str(a) for a in arquivos if not (pasta / a).is_file()], [])

    def test_projeto_comum_instala_igual(self):
        self.confere_instalado(self.init(), self.proj)
        self.assertEqual(self.git("config", "--get", "core.hooksPath").stdout, ".githooks\n")
        self.assertEqual(list(self.fora.iterdir()), [])

    def test_subpasta_comum_do_repositorio_instala(self):
        (self.proj / "pacote").mkdir()
        self.confere_instalado(self.init(destino=self.proj / "pacote"), self.proj / "pacote")

    def test_atalho_fora_de_repositorio_instala(self):
        os.symlink(self.proj, self.tmp / "atalho")
        self.confere_instalado(self.init(destino=self.tmp / "atalho"), self.proj)

    def test_destino_por_link_do_repositorio_e_recusado_com_o_caminho_real(self):
        (self.fora / "pacote").mkdir()
        os.symlink("../fora", self.proj / "sub")
        for destino, real in ((self.proj / "sub", self.fora), (self.proj / "sub/pacote", self.fora / "pacote")):
            with self.subTest(destino=destino.name):
                r = self.init(destino=destino)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn(f"{self.proj / 'sub'} é um link simbólico", r.stderr)
                self.assertIn(f"rode de novo com o caminho dela: {real}. Nada foi mudado", r.stderr)
                self.assertEqual([str(p.relative_to(self.fora)) for p in self.fora.rglob("*")], ["pacote"])
        self.confere_instalado(self.init(destino=self.fora / "pacote"), self.fora / "pacote")  # a orientação da recusa funciona

    def test_link_numa_subpasta_do_repositorio_aberta_por_atalho_e_recusado(self):
        (self.proj / "area").mkdir()
        os.symlink("../../fora", self.proj / "area/sub")
        os.symlink(self.proj / "area", self.tmp / "atalho")  # pelo atalho, só o caminho real mostra o repositório em volta
        r = self.init(destino=self.tmp / "atalho/sub")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn(f"rode de novo com o caminho dela: {self.fora}. Nada foi mudado", r.stderr)
        self.assertEqual(list(self.fora.iterdir()), [])

    def test_hook_ativo_por_link_continua_ligado(self):
        (self.fora / "pre-commit").write_text("#!/bin/sh\nexit 1\n")
        (self.fora / "pre-commit").chmod(0o755)
        (self.proj / ".git/hooks").mkdir(exist_ok=True)
        os.symlink(self.fora / "pre-commit", self.proj / ".git/hooks/pre-commit")
        r = self.init()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("hooks ativos em .git/hooks (pre-commit)", r.stdout)
        self.assertEqual(self.git("config", "--get", "core.hooksPath").stdout, "")
        self.assertEqual(self.git("commit", "--allow-empty", "-qm", "a").returncode, 1)

    def test_settings_local_e_conferido_antes_de_lido(self):
        os.mkfifo(self.fora / "settings.local.json")  # se for lido antes, o prazo do teste estoura
        for rel, alvo in ((".claude/settings.local.json", self.fora / "settings.local.json"), (".claude", self.fora)):
            with self.subTest(rel=rel):
                shutil.rmtree(self.proj / ".claude", ignore_errors=True)
                (self.proj / rel).parent.mkdir(exist_ok=True)
                os.symlink(alvo, self.proj / rel)
                r = self.init(timeout=20)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("Nada foi mudado", r.stderr)

    def test_settings_da_pessoa_por_link_segue_aceito(self):
        (self.fora / "s.json").write_text('{"env": {"GH_TOKEN": "x", "GIT_CONFIG_COUNT": "1"}}')
        os.symlink(self.fora / "s.json", self.home / ".claude/settings.json")
        (self.proj / ".claude").mkdir()
        (self.proj / ".claude/settings.json").write_text("{}")
        r = self.init()
        self.confere_instalado(r, self.proj)
        self.assertNotIn("sandbox do Bash NÃO ligado", r.stdout)
        self.assertIn('"sandbox"', (self.proj / ".claude/settings.json").read_text())

    def test_pasta_pessoal_como_destino_e_recusada_por_qualquer_caminho(self):
        os.symlink("../home", self.proj / "sub")
        os.symlink(self.proj / "sub", self.tmp / "atalho")
        # "." sem PWD no ambiente: o bash só conhece a pasta real, e o link do caminho não aparece
        for destino, cwd in ((self.home, None), (self.tmp / "atalho", None), (".", self.proj / "sub")):
            with self.subTest(destino=str(destino)):
                r = self.init(destino=destino, cwd=cwd)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("é a pasta pessoal ou a raiz do sistema", r.stderr)
                self.assertEqual([str(p.relative_to(self.home)) for p in self.home.rglob("*")], [".claude"])

    def test_raiz_do_sistema_como_destino_e_recusada(self):
        r = self.init("--stack", "nao-existe", destino="/")  # stack inexistente: sem a recusa, para ali e nada é gravado em /
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("é a pasta pessoal ou a raiz do sistema", r.stderr)

    def test_projeto_dentro_da_pasta_pessoal_instala(self):
        (self.home / "projeto").mkdir()
        self.confere_instalado(self.init(destino=self.home / "projeto"), self.home / "projeto")

    def test_sem_home_no_ambiente_instala(self):
        del self.env["HOME"]
        self.confere_instalado(self.init("--sem-sandbox"), self.proj)

    def exclude_por_link(self):
        (self.fora / "ignorar").write_text("antes\n")
        exclude = self.proj / ".git/info/exclude"
        exclude.parent.mkdir(exist_ok=True)
        exclude.unlink(missing_ok=True)
        os.symlink(self.fora / "ignorar", exclude)

    def test_exclude_por_link_e_recusado_antes_de_mudar(self):
        self.exclude_por_link()
        r = self.init("--sem-versionar")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn(f"{self.proj / '.git/info/exclude'} é um link simbólico", r.stderr)
        self.assertEqual((self.fora / "ignorar").read_text(), "antes\n")
        self.assertEqual([p.name for p in self.proj.iterdir()], [".git"])

    def test_exclude_por_link_segue_aceito_quando_nada_e_gravado_nele(self):
        self.exclude_por_link()
        self.confere_instalado(self.init(), self.proj)
        self.assertEqual((self.fora / "ignorar").read_text(), "antes\n")

    def test_sem_versionar_grava_no_exclude_do_repositorio_e_da_worktree(self):
        shutil.rmtree(self.proj / ".git/info", ignore_errors=True)
        os.symlink(self.fora, self.proj / ".git/info")  # só a pasta por link segue aceita
        self.git("commit", "--allow-empty", "-qm", "a")
        self.assertEqual(self.git("worktree", "add", "-q", str(self.tmp / "wt")).returncode, 0)
        for pasta in (self.proj, self.tmp / "wt"):
            with self.subTest(pasta=pasta.name):
                (self.fora / "exclude").unlink(missing_ok=True)
                r = self.init("--sem-versionar", destino=pasta)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertIn("/CLAUDE.md", (self.fora / "exclude").read_text().splitlines())


if __name__ == "__main__":
    unittest.main()
