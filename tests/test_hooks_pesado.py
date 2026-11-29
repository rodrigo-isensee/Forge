"""GIT-FORA-DO-PONTO-UNICO (v048 E14.427): `pesado.branch_de` lê a branch pelo ponto único do git (`_comum.git`).

Fora dele, um GIT_DIR herdado fazia o hook ler a branch de outro repositório (a prioridade na fila e o "Aguardando o
dono" saíam da branch errada); falha do git devolve vazio, não o que ele escreveu.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "tests"))
sys.path.insert(0, str(RAIZ / "hooks"))
import pesado  # noqa: E402
from ambiente_git import sem_manutencao  # noqa: E402


def repositorio(branch):
    """Repositório novo com um commit na `branch`."""
    pasta = Path(tempfile.mkdtemp())
    env = sem_manutencao({k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
                         | {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                            "GIT_COMMITTER_EMAIL": "t@t"})
    for args in (["init", "-q", "-b", branch], ["commit", "-q", "--allow-empty", "-m", "x"]):
        subprocess.run(["git", "-C", str(pasta), *args], check=True, capture_output=True, env=env)
    return pasta


class BranchDe(unittest.TestCase):
    def setUp(self):
        self.pasta = repositorio("melhoria/v0481-daqui")
        self.outra = repositorio("melhoria/v0470-de-outro")
        for p in (self.pasta, self.outra):
            self.addCleanup(shutil.rmtree, p, True)

    def test_le_a_branch_da_pasta(self):
        self.assertEqual(pesado.branch_de(self.pasta), "melhoria/v0481-daqui")

    def test_git_dir_herdado_nao_troca_o_repositorio(self):
        with mock.patch.dict(os.environ, {"GIT_DIR": str(self.outra / ".git")}):
            self.assertEqual(pesado.branch_de(self.pasta), "melhoria/v0481-daqui")

    def test_falha_do_git_devolve_vazio(self):
        with mock.patch.object(pesado, "git", return_value=(128, "HEAD")):
            self.assertEqual(pesado.branch_de(self.pasta), "")

    def test_pasta_fora_de_repositorio_devolve_vazio(self):
        fora = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, fora, True)
        self.assertEqual(pesado.branch_de(fora), "")


if __name__ == "__main__":
    unittest.main()
