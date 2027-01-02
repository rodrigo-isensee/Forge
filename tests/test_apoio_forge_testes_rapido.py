"""O apoio `apoio_forge_testes_rapido` responde como o interpretador novo."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from apoio_forge_testes_rapido import FERRAMENTA, rodar  # noqa: E402


class Fork(unittest.TestCase):
    def test_mesma_saida_mesmo_codigo_sem_sobra_no_tmpdir_e_processo_do_teste_intacto(self):
        # num repositório, o script lê o git pelo `bin/forge_git.py`, que cria a pasta `git-*` e a apaga pelo `finalize`
        antes = os.getcwd(), dict(os.environ), list(sys.argv), list(sys.path)
        sem_git = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        identidade = {"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null", "GIT_AUTHOR_NAME": "t",
                      "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
        with tempfile.TemporaryDirectory() as pasta:
            for comando in (["init", "-q", "-b", "develop"], ["commit", "-q", "--allow-empty", "-m", "base"]):
                subprocess.run(["git", *comando], cwd=pasta, env={**sem_git, **identidade}, check=True)
            for args, codigo in ((["--nao-existe"], 2), (["--base", "develop", "--listar"], 0)):
                with self.subTest(args), tempfile.TemporaryDirectory() as tmp:
                    env = {**sem_git, **identidade, "TMPDIR": tmp}
                    real = subprocess.run([sys.executable, str(FERRAMENTA), *args], cwd=pasta, env=env,
                                          capture_output=True, text=True)
                    self.assertEqual(os.listdir(tmp), [])
                    fork = rodar(args, pasta, env)
                    self.assertEqual(real.returncode, codigo, real.stderr)
                    self.assertEqual((fork.returncode, fork.stdout, fork.stderr),
                                     (real.returncode, real.stdout, real.stderr))
                    self.assertEqual(os.listdir(tmp), [], "o fork deixou sobra no TMPDIR")
        self.assertEqual((os.getcwd(), dict(os.environ), list(sys.argv), list(sys.path)), antes)


if __name__ == "__main__":
    unittest.main()
