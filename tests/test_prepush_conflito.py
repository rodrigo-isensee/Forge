"""Aviso de conflito com a develop no envio (v049 E1.3066, cartão ABRIR-PR-E-ENVIO-COM-CONFLITO-SEM-CI, corte 1 "avisar").

O hook é do dono: o trecho mora em `docs/propostas/v049-prepush-conflito.patch`. Cada teste aplica o patch numa cópia
temporária do hook e roda a cópia num repositório descartável, com o ambiente limpo; o hook de hoje é o vermelho (fica
calado no conflito). Com o patch já aplicado pelo dono, o hook em vigor é o remendado e o teste confere só ele.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_git_herdado  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
HOOK = RAIZ / ".githooks" / "pre-push"
PATCH = RAIZ / "docs" / "propostas" / "v049-prepush-conflito.patch"
AVISO = "pre-push: aviso: conflito com develop; o CI não dispara"
ZERO = "0" * 40
AMBIENTE = sem_git_herdado({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LC_ALL": "C.UTF-8"},
                           GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_TERMINAL_PROMPT="0",
                           GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com",
                           GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.com")


def rodar(cmd, cwd, env=None, entrada=None):
    return subprocess.run(cmd, cwd=cwd, env=env or AMBIENTE, input=entrada, capture_output=True, text=True, timeout=120)


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory(prefix="forge-prepush-conflito-")
        raiz = Path(cls._tmp.name)
        for nome in ("orig", "novo"):
            (raiz / nome / ".githooks").mkdir(parents=True)
            shutil.copy2(HOOK, raiz / nome / ".githooks" / "pre-push")
        novo = raiz / "novo"
        rodar(["git", "init", "-q", str(novo)], raiz)
        patch = PATCH.read_text(encoding="utf-8")
        if rodar(["git", "apply", "--check", "-"], novo, entrada=patch).returncode == 0:
            r = rodar(["git", "apply", "-"], novo, entrada=patch)
            assert r.returncode == 0, r.stderr
            cls.original = raiz / "orig" / ".githooks" / "pre-push"
        else:  # o dono já aplicou: só o remendado existe
            r = rodar(["git", "apply", "-R", "--check", "-"], novo, entrada=patch)
            assert r.returncode == 0, f"o patch não aplica no hook nem já está nele: {r.stderr}"
            cls.original = None
        cls.remendado = novo / ".githooks" / "pre-push"

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def setUp(self):
        t = tempfile.TemporaryDirectory(prefix="forge-prepush-conflito-repo-")
        self.addCleanup(t.cleanup)
        self.base = Path(t.name)
        self.repo = self.base / "repo"
        self.repo.mkdir()
        self.git("init", "-q", "-b", "melhoria/x")
        self.escreve_e_commita("f.txt", "base\n")
        self.inicio = self.git("rev-parse", "HEAD")

    def git(self, *args):
        r = rodar(["git", *args], self.repo)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def escreve_e_commita(self, nome, texto):
        (self.repo / nome).write_text(texto)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", nome)
        return self.git("rev-parse", "HEAD")

    def develop_muda_f(self):
        """origin/develop anda a partir do início e muda o f.txt; a branch volta ao início."""
        self.git("switch", "-q", "-c", "dev", self.inicio)
        dev = self.escreve_e_commita("f.txt", "develop\n")
        self.git("update-ref", "refs/remotes/origin/develop", dev)
        self.git("switch", "-q", "melhoria/x")
        self.git("branch", "-q", "-D", "dev")

    def envia(self, hook, ref="refs/heads/melhoria/x"):
        sha = self.git("rev-parse", "HEAD")
        (self.base / "run").mkdir(exist_ok=True)
        env = dict(AMBIENTE, XDG_RUNTIME_DIR=str(self.base / "run"), HOME=str(self.base / "home"), TMPDIR=str(self.base))
        r = rodar([str(hook), "origin", "u"], self.repo, env, f"{ref} {sha} {ref} {ZERO}\n")
        return r.returncode, r.stderr


class AvisoDeConflito(Base):
    def test_conflito_com_a_develop_avisa_e_o_envio_segue(self):
        self.develop_muda_f()
        self.escreve_e_commita("f.txt", "branch\n")
        rc, err = self.envia(self.remendado)
        self.assertEqual(rc, 0, err)
        self.assertEqual(err.splitlines().count(AVISO), 1, err)

    def test_o_hook_de_hoje_fica_calado_no_conflito(self):
        """O vermelho na base: sem o patch, o mesmo envio não avisa."""
        if self.original is None:
            self.skipTest("o dono já aplicou o patch")
        self.develop_muda_f()
        self.escreve_e_commita("f.txt", "branch\n")
        rc, err = self.envia(self.original)
        self.assertEqual(rc, 0, err)
        self.assertNotIn(AVISO, err)

    def test_sem_conflito_nenhuma_linha_nova(self):
        self.develop_muda_f()
        self.escreve_e_commita("g.txt", "outro arquivo\n")
        rc, err = self.envia(self.remendado)
        self.assertEqual(rc, 0, err)
        self.assertNotIn("conflito", err)
        if self.original is not None:
            rc_o, err_o = self.envia(self.original)
            self.assertEqual(rc_o, 0, err_o)
            sem_numeros = [re.sub(r"\d+", "N", e).splitlines() for e in (err, err_o)]
            self.assertEqual(sem_numeros[0], sem_numeros[1], "sem conflito o remendado imprime o mesmo que o de hoje")


class Silencio(Base):
    """Fora do conflito de uma branch com a develop, o aviso não sai (ele é só ajuda)."""

    def test_tag_com_conflito_nao_avisa(self):
        self.develop_muda_f()
        self.escreve_e_commita("f.txt", "branch\n")
        rc, err = self.envia(self.remendado, ref="refs/tags/t1")
        self.assertEqual(rc, 0, err)
        self.assertNotIn(AVISO, err)

    def test_sem_origin_develop_nao_avisa(self):
        self.escreve_e_commita("f.txt", "branch\n")
        rc, err = self.envia(self.remendado)
        self.assertEqual(rc, 0, err)
        self.assertNotIn(AVISO, err)

    def test_erro_do_merge_tree_nao_avisa(self):
        """Históricos sem base comum: o merge-tree recusa (saída diferente de 1) e o hook fica calado."""
        arvore = self.git("write-tree")
        solto = self.git("commit-tree", "-m", "solto", arvore)
        self.git("update-ref", "refs/remotes/origin/develop", solto)
        r = rodar(["git", "merge-tree", "--write-tree", "--no-messages", solto, "HEAD"], self.repo)
        self.assertNotIn(r.returncode, (0, 1), "o caso precisa de um erro do merge-tree")
        rc, err = self.envia(self.remendado)
        self.assertEqual(rc, 0, err)
        self.assertNotIn(AVISO, err)


if __name__ == "__main__":
    unittest.main()
