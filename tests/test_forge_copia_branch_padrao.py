"""bin/forge-copia, FORGE-COPIA-BRANCH-PADRAO (I-276): `clone --branch` igual à branch padrão do clone segue a branch que já existe."""
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_forge_copia import Base  # noqa: E402

# Falso do git: repassa tudo ao git real, salvo o comando marcado em FALSO_GIT (o nome exato do subcomando, como o forge-copia o chama).
FALSO = """#!/bin/sh
case "$FALSO_GIT:$1" in
  diverge:clone)
    "$GIT_REAL" "$@" || exit $?
    eval destino=\\${$#}
    exec "$GIT_REAL" -C "$destino" -c user.name=t -c user.email=t@t commit -q --allow-empty -m "a origem andou" ;;
  switch:switch|upstream:branch) exit 1 ;;
esac
exec "$GIT_REAL" "$@"
"""


class BranchPadrao(Base):
    def setUp(self):
        super().setUp()
        self.dev = self.git(self.origem, "rev-parse", "develop").stdout.strip()
        self.d = self.pasta / "c-dev"

    def com_falso(self, modo):
        pasta = self.fora / "falso"
        pasta.mkdir(exist_ok=True)
        (pasta / "git").write_text(FALSO)
        (pasta / "git").chmod(0o755)
        self.env = {**self.env, "PATH": f"{pasta}:{self.env['PATH']}", "GIT_REAL": shutil.which("git", path=self.env["PATH"]),
                    "FALSO_GIT": modo}

    def upstream(self, branch):
        return subprocess.run(["git", "config", "--get", f"branch.{branch}.remote"], cwd=self.d, env=self.env, capture_output=True)

    def test_branch_padrao_do_clone_segue_nela_no_head_remoto(self):
        """Ataque 1: a origem na develop e `--branch develop`: antes, rc 1 e a cópia apagada; agora a cópia fica na develop."""
        r = self.copia("clone", str(self.d), "--branch", "develop", "--origem", str(self.origem))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.branch_de(self.d), "develop")
        self.assertEqual(self.git(self.d, "rev-parse", "HEAD").stdout.strip(), self.dev)
        self.assertIn(f"criei develop em {self.dev} (de origin/develop)", r.stderr)
        self.assertNotIn("apaguei a cópia", r.stderr)

    def test_branch_padrao_fica_sem_upstream(self):
        """Ataque 2: o clone deixa a develop com upstream; o forge-copia o tira, como o --no-track."""
        antes = (self.origem / ".git" / "config").read_bytes()
        r = self.copia("clone", str(self.d), "--branch", "develop", "--origem", str(self.origem))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotEqual(self.upstream("develop").returncode, 0)
        self.assertEqual((self.origem / ".git" / "config").read_bytes(), antes, "o .git/config da origem não muda")

    def test_branch_que_diverge_do_head_remoto_falha_sem_culpar_o_ponto(self):
        """Ataque 3: a branch local anda entre o clone e o switch: rc 1, diz que ela diverge e não culpa o ponto de partida."""
        self.com_falso("diverge")
        r = self.copia("clone", str(self.d), "--branch", "develop", "--origem", str(self.origem))
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("não criei develop: a branch develop já existe no clone e diverge de origin/develop; apaguei a cópia", r.stderr)
        self.assertNotIn("o git switch falhou", r.stderr)
        self.assertFalse(self.d.exists(), "as outras falhas não mudam: a cópia sem a branch de trabalho não fica (COPIA-BASE)")

    def test_switch_para_a_branch_que_ja_existe_falha_com_1(self):
        self.com_falso("switch")
        r = self.copia("clone", str(self.d), "--branch", "develop", "--origem", str(self.origem))
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("não criei develop: o git switch para develop, que já existe no clone, falhou; apaguei a cópia", r.stderr)
        self.assertFalse(self.d.exists())

    def test_upstream_que_nao_sai_falha_com_1(self):
        self.com_falso("upstream")
        r = self.copia("clone", str(self.d), "--branch", "develop", "--origem", str(self.origem))
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("não criei develop: não consegui tirar o upstream de develop; apaguei a cópia", r.stderr)
        self.assertNotIn("forge-copia: criei", r.stderr)

    def test_branch_nova_segue_o_caminho_de_sempre(self):
        """Ataque 4: `--branch melhoria/x`, que o clone não tem: o switch -c de sempre, com a mesma linha."""
        d = self.pasta / "c-x"
        r = self.copia("clone", str(d), "--branch", "melhoria/x", "--origem", str(self.origem))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.branch_de(d), "melhoria/x")
        self.assertIn(f"forge-copia: criei melhoria/x em {self.dev} (de origin/develop) em {d}", r.stderr)


if __name__ == "__main__":
    unittest.main()
