"""O apoio `apoio_forge_testes_rapido` responde como o interpretador novo."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from apoio_forge_testes_rapido import FERRAMENTA, rodar  # noqa: E402

SONDA = """import os, sys
print(__name__, sys.argv[1:], os.getcwd(), os.environ.get("SONDA"), os.environ.get("HOME"))
print("aviso", file=sys.stderr)
if sys.argv[1] == "exc":
    raise ValueError("quebrou")
sys.exit({"zero": 0, "tres": 3, "texto": "recusado", "nada": None}[sys.argv[1]])
"""


class Fork(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.dir = os.path.realpath(t.name)
        self.env = {"PATH": os.defpath, "SONDA": "sim", "LANG": "C.UTF-8"}
        self.sonda = Path(self.dir) / "sonda"

    def par(self, args, ferramenta):
        real = subprocess.run([sys.executable, str(ferramenta), *args], cwd=self.dir, env=self.env, capture_output=True,
                              text=True)
        return real, rodar(args, self.dir, self.env, ferramenta)

    def test_mesma_saida_mesmo_codigo_e_processo_do_teste_intacto(self):
        self.sonda.write_text(SONDA, encoding="utf-8")
        antes = os.getcwd(), dict(os.environ), list(sys.argv), list(sys.path)
        for caso in ("zero", "tres", "texto", "nada", "exc"):
            with self.subTest(caso):
                real, fork = self.par([caso], self.sonda)
                self.assertEqual((fork.returncode, fork.stdout), (real.returncode, real.stdout))
                if caso == "exc":
                    self.assertIn("ValueError: quebrou", fork.stderr)
                else:
                    self.assertEqual(fork.stderr, real.stderr)
        self.assertEqual((os.getcwd(), dict(os.environ), list(sys.argv), list(sys.path)), antes)

    def test_ferramenta_de_verdade_e_copia_alterada(self):
        real, fork = self.par(["--nao-existe"], FERRAMENTA)
        self.assertEqual((fork.returncode, fork.stdout, fork.stderr), (real.returncode, real.stdout, real.stderr))
        for numero in (4, 5):
            self.sonda.write_text(f"raise SystemExit({numero})\n", encoding="utf-8")
            self.assertEqual(rodar([], self.dir, self.env, self.sonda).returncode, numero)


if __name__ == "__main__":
    unittest.main()
