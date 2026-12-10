"""bin/forge-copia (COPIA-GC-AUTO): o clone nasce com gc.auto 0 e maintenance.auto false no config local dele, e o
commit do agente nele não dispara a limpeza do git (nem `gc --auto` nem `maintenance run --auto`); a saída do commit
fica abaixo de 4 KB. A worktree não grava nada: o config dela é o do repositório principal, que fica intocado.

Uma chamada só fica fora do ponto único `sem_manutencao` (o commit da prova, por `GIT_DO_AGENTE`): com as chaves de
ambiente dele a manutenção já estaria desligada e a prova seria vazia. Esse commit roda com a manutenção em primeiro
plano (`autoDetach` false no config global da prova), então nada fica escrevendo no tearDown (o motivo do ponto único)."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402

BIN = Path(__file__).resolve().parent.parent / "bin" / "forge-copia"
LIMITE_DA_SAIDA = 4096
GIT_DO_AGENTE = "git"  # o commit como o agente o roda, sem as chaves do ponto único (ver o docstring)


class GcAuto(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        raiz = Path(t.name).resolve()
        self.home = raiz / "home"
        self.pasta = self.home / ".forge-contrib"
        self.pasta.mkdir(parents=True)
        # Config global que liga a limpeza (o ambiente de um agente pode ter isso): o config local do clone tem de vencer.
        self.global_ = raiz / "gitconfig"
        self.global_.write_text("[gc]\n\tauto = 1\n\tautoPackLimit = 1\n\tautoDetach = false\n"
                                "[maintenance]\n\tauto = true\n\tautoDetach = false\n", encoding="utf-8")
        limpo = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env = sem_manutencao({**limpo, "HOME": str(self.home), "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"})
        self.origem = self.pasta / "origem"
        self.git(self.pasta, "init", "-q", "-b", "develop", str(self.origem))
        self.git(self.origem, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "i")
        self.git(self.origem, "remote", "add", "origin", str(self.origem))
        self.git(self.origem, "update-ref", "refs/remotes/origin/develop", "HEAD")
        self.trace = raiz / "trace.txt"
        self.env_do_agente = {**limpo, "HOME": str(self.home), "GIT_CONFIG_GLOBAL": str(self.global_),
                              "GIT_CONFIG_NOSYSTEM": "1", "GIT_TRACE": str(self.trace)}

    def git(self, cwd, *a):
        return subprocess.run(["git", *a], cwd=cwd, env=self.env, capture_output=True, text=True, check=True)

    def copia(self, *a):
        return subprocess.run([sys.executable, "-I", str(BIN), *a], cwd=self.origem, env=self.env, capture_output=True, text=True)

    def local(self, repo, chave):
        r = subprocess.run(["git", "config", "--local", "--get", chave], cwd=repo, env=self.env, capture_output=True, text=True)
        return r.stdout.strip() if r.returncode == 0 else None

    def clone(self, nome="c1"):
        d = self.pasta / nome
        r = self.copia("clone", str(d), "--branch", "melhoria/x", "--origem", str(self.origem))
        self.assertEqual(r.returncode, 0, r.stderr)
        return d

    def test_clone_nasce_com_gc_auto_0_e_sem_manutencao_automatica(self):
        d = self.clone()
        self.assertEqual(self.local(d, "gc.auto"), "0")
        self.assertEqual(self.local(d, "maintenance.auto"), "false")

    def test_commit_no_clone_nao_roda_a_limpeza_e_a_saida_fica_abaixo_de_4_kb(self):
        d = self.clone()
        for i in range(3):  # objetos soltos e o pack do clone: com o config global acima, o git limparia
            (d / f"a{i}.txt").write_text(f"{i}\n", encoding="utf-8")
            subprocess.run(["git", "add", f"a{i}.txt"], cwd=d, env=self.env, check=True, capture_output=True)
        r = subprocess.run([GIT_DO_AGENTE, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-m", "c"],
                           cwd=d, env=self.env_do_agente, capture_output=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertLess(len(r.stdout) + len(r.stderr), LIMITE_DA_SAIDA)
        trace = self.trace.read_text(encoding="utf-8")
        self.assertNotIn("maintenance", trace)
        self.assertNotIn("'gc'", trace)

    def test_worktree_nao_grava_gc_no_config_do_repositorio_principal(self):
        r = self.copia("worktree", str(self.pasta / "wt" / "w1"), "--branch", "melhoria/w", "--base", "origin/develop")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIsNone(self.local(self.origem, "gc.auto"))
        self.assertIsNone(self.local(self.origem, "maintenance.auto"))


if __name__ == "__main__":
    unittest.main()
