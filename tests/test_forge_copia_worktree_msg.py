"""bin/forge-copia worktree (FORGE-COPIA-BRANCH-JA-EXISTE-APAGA-COPIA, I-247): o update-ref que falha sem a branch existir
(o .git só leitura do sandbox) não culpa a branch; manda usar o clone. A branch que existe de fato segue com a mensagem de hoje."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402

BIN = Path(__file__).resolve().parent.parent / "bin" / "forge-copia"


class RecusaDoGit(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        home = Path(t.name).resolve() / "home"
        self.pasta = home / ".forge-contrib"
        self.pasta.mkdir(parents=True)
        self.env = sem_manutencao({**os.environ, "HOME": str(home), "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"})
        self.origem = self.pasta / "origem"
        self.git(self.pasta, "init", "-q", "-b", "develop", str(self.origem))
        self.git(self.origem, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "i")
        self.git(self.origem, "remote", "add", "origin", str(self.origem))
        self.git(self.origem, "update-ref", "refs/remotes/origin/develop", "HEAD")

    def git(self, cwd, *a):
        return subprocess.run(["git", *a], cwd=cwd, env=self.env, capture_output=True, text=True, check=True)

    def copia(self, *a):
        return subprocess.run(["python3", "-I", str(BIN), *a], cwd=self.origem, env=self.env, capture_output=True, text=True)

    def recusar_update_ref(self):
        """Shim de git no PATH que sai 1 só no update-ref de criação (chmod não serve: o teste roda como root)."""
        real = shutil.which("git", path=self.env["PATH"])
        shim = self.pasta / "shim"
        shim.mkdir()
        (shim / "git").write_text(f'#!/bin/sh\ncase " $* " in *" update-ref -m "*) exit 1 ;; esac\nexec "{real}" "$@"\n')
        (shim / "git").chmod(0o755)
        self.env["PATH"] = f"{shim}:{self.env['PATH']}"

    def retrato(self):
        return (self.git(self.origem, "for-each-ref").stdout, self.git(self.origem, "status", "--porcelain").stdout,
                self.git(self.origem, "worktree", "list", "--porcelain").stdout)

    def test_update_ref_recusado_sem_a_branch_manda_usar_o_clone(self):
        self.recusar_update_ref()
        antes = self.retrato()
        d = self.pasta / "wt" / "m1"
        r = self.copia("worktree", str(d), "--branch", "melhoria/m")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertNotIn("já existe", r.stderr)
        self.assertIn("o git recusou criar a branch melhoria/m", r.stderr)
        self.assertIn("forge-copia clone", r.stderr)
        self.assertEqual(self.retrato(), antes, "nada criado nem apagado")
        self.assertFalse(d.exists())

    def test_branch_que_existe_de_fato_segue_com_a_mensagem_de_hoje(self):
        self.git(self.origem, "branch", "melhoria/m", "develop")
        antes = self.retrato()
        r = self.copia("worktree", str(self.pasta / "wt" / "m2"), "--branch", "melhoria/m")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("não criei a worktree de melhoria/m: a branch já existe", r.stderr)
        self.assertNotIn("forge-copia clone", r.stderr)
        self.assertEqual(self.retrato(), antes, "a branch que já existia fica intacta")


if __name__ == "__main__":
    unittest.main()
