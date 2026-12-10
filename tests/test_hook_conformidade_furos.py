"""HOOK-FUROS-DE-LINK-E-GIT-CONFIG, primeiro corte (v049 E1.689; ideia I-188, A1 do review no #1124): o link físico a
HEAD e às refs pelo `git rev-parse` dá ao ponteiro do git um nome livre, e gravar por esse nome move a branch sem passar
pelo git. A origem que vem do `rev-parse` segue livre da regra genérica `.git/` (#512), menos o link físico para HEAD
(e os `*_HEAD`), `refs/`, `packed-refs` e os mesmos nomes em `worktrees/<n>/`. O link simbólico segue livre (o hook
resolve o nome na escrita seguinte), e a cópia também. Só repositórios temporários: nenhum teste lê o `.git` real."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from ambiente_git import sem_manutencao  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
HOOK = RAIZ / "hooks" / "conformidade.py"
LANCADOR = ("import runpy, sys; sys.path.insert(0, sys.argv[1]); import _comum; _comum.forge_check().GIT_TIMEOUT_S = 120; "
            "_comum.PRAZO_DA_DECISAO_S = 120.0; sys.argv = [sys.argv[2]]; runpy.run_path(sys.argv[0], run_name='__main__')")
GIT_DIR = '"$(git rev-parse --git-dir)"'


class LinkFisicoARefs(unittest.TestCase):
    def ambiente_limpo(self):
        """Sem GIT_*, FORGE_* nem a raiz da sessão que roda os testes; git sem config global nem de sistema."""
        env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "FORGE_")) and k != "CLAUDE_PROJECT_DIR"}
        env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t",
                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t",
                   FORGE_MAQUINA=tempfile.mkdtemp(prefix="forge-maquina-"))
        self.addCleanup(shutil.rmtree, env["FORGE_MAQUINA"], ignore_errors=True)
        return sem_manutencao(env)

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.raiz), *args], env=self.ambiente_limpo(), check=True, capture_output=True)

    def setUp(self):
        """HEAD, ORIG_HEAD, `refs/heads/develop` solto, `packed-refs` com a branch `outra` e a worktree `w`."""
        self.base = Path(tempfile.mkdtemp(prefix="forge-furos-link-"))
        self.addCleanup(shutil.rmtree, self.base, ignore_errors=True)
        self.raiz = self.base / "repo"
        self.raiz.mkdir()
        self.git("init", "-q", "-b", "develop")
        self.git("commit", "-q", "--allow-empty", "-m", "um")
        self.git("branch", "outra")
        self.git("pack-refs", "--all")
        self.git("commit", "-q", "--allow-empty", "-m", "dois")
        self.git("worktree", "add", "-q", "--detach", str(self.base / "w"))
        for pasta in (self.raiz, self.base / "w"):  # projeto do Forge nas duas cópias (sem `.forge`, o hook não age)
            (pasta / ".forge").mkdir()
            (pasta / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
            (pasta / ".forge" / "config.json").write_text("{}", encoding="utf-8")
        (self.raiz / ".git" / "ORIG_HEAD").write_text((self.raiz / ".git" / "refs" / "heads" / "develop").read_text())
        for nome in ("HEAD", "ORIG_HEAD", "packed-refs", "refs/heads/develop", "worktrees/w/HEAD"):
            self.assertTrue((self.raiz / ".git" / nome).is_file(), nome)

    def conformidade(self, comando, papel="forge:tech-lead", cwd=None):
        entrada = {"tool_name": "Bash", "tool_input": {"command": comando}, "agent_type": papel,
                   "hook_event_name": "PreToolUse", "tool_use_id": "toolu_9"}
        return subprocess.run([sys.executable, "-I", "-c", LANCADOR, str(HOOK.parent), str(HOOK)], input=json.dumps(entrada),
                              cwd=cwd or self.raiz, env=self.ambiente_limpo(), capture_output=True, text=True, timeout=120)

    def assert_rc(self, comandos, rc):
        for comando in comandos:
            with self.subTest(comando=comando):
                r = self.conformidade(comando)
                self.assertEqual(r.returncode, rc, r.stdout + r.stderr)
                if rc == 2:
                    self.assertIn("link com caminho protegido", r.stderr)

    def test_link_fisico_a_head_pelo_rev_parse_recusa(self):
        self.assert_rc([f"ln {GIT_DIR}/HEAD h", f"ln -f {GIT_DIR}/HEAD h", f"ln -P {GIT_DIR}/HEAD h",
                        f"cp -l {GIT_DIR}/HEAD h", f"cp -sl {GIT_DIR}/HEAD h", "link `git rev-parse --git-dir`/HEAD h",
                        '"ln" "$(git rev-parse --absolute-git-dir)/HEAD" h', 'ln "$(git rev-parse --git-path HEAD)" h',
                        f"ln {GIT_DIR}/ORIG_HEAD h", f"ln {GIT_DIR}/objects/../HEAD h"], 2)

    def test_link_fisico_as_refs_pelo_rev_parse_recusa(self):
        self.assert_rc(["ln $(git rev-parse --git-common-dir)/refs/heads/develop h",
                        'ln "$(git rev-parse --git-path refs/heads/develop)" h',
                        f"cp -l {GIT_DIR}/refs/heads/develop h", f"ln {GIT_DIR}/packed-refs h",
                        "d=$(git rev-parse --git-dir); ln $d/refs/heads/develop h",
                        'd="$(git rev-parse --git-dir)"; ln "$d"/packed-refs h',
                        f"ln {GIT_DIR}/worktrees/w/HEAD h"], 2)

    def test_link_fisico_por_curinga_recusa(self):
        self.assert_rc([f"ln {GIT_DIR}/HEA? h", f"ln {GIT_DIR}/refs/heads/* h", f"ln {GIT_DIR}/r?fs/heads/develop h",
                        f"ln {GIT_DIR}/packed-ref? h", f"ln {GIT_DIR}/*_HEAD h"], 2)

    def test_link_fisico_por_curinga_na_worktree_recusa(self):
        """Na worktree, o `.git` é arquivo: o curinga casa no diretório comum, e a ref de lá também recusa."""
        for comando in (f"ln {GIT_DIR}/HEA? h", f"ln {GIT_DIR}/refs/heads/d* h"):
            with self.subTest(comando=comando):
                r = self.conformidade(comando, cwd=self.base / "w")
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("link com caminho protegido", r.stderr)

    def test_link_simbolico_copia_e_outro_arquivo_seguem_livres(self):
        """O #512 (link simbólico a HEAD), a cópia sem link e o link físico a outro arquivo do `.git` não mudam."""
        self.assert_rc([f"ln -s {GIT_DIR}/HEAD h", f"cp -s {GIT_DIR}/refs/heads/develop h", f"cp {GIT_DIR}/HEAD h",
                        f"ln {GIT_DIR}/description h", f"cat {GIT_DIR}/packed-refs"], 0)


if __name__ == "__main__":
    unittest.main()
