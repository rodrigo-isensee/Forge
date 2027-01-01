"""O `apoio_forge_check_fork` roda o script como o `python3 <script>`: mesma saída, mesmo código e mesma leitura do ambiente."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apoio_forge_check_fork as apoio  # noqa: E402

SONDA = """import os, sys, tempfile
from pathlib import Path
CASA = Path.home()
if __name__ == "__main__":
    print(sys.argv[1:], __file__ == sys.argv[0], sys.path[0] == os.path.dirname(__file__), CASA, tempfile.gettempdir(), os.getcwd())
    print("erro\\r", file=sys.stderr)
    if sys.argv[1] == "estoura":
        raise ValueError("estourou")
    sys.exit("recusado" if sys.argv[1] == "texto" else int(sys.argv[1]))
"""


class IgualAoScript(unittest.TestCase):
    def test_saida_codigo_ambiente_e_excecao_de_cada_chamada(self):
        with tempfile.TemporaryDirectory() as d:
            sonda = Path(d, "sonda")
            sonda.write_text(SONDA, encoding="utf-8")
            caminho, modulos, principal = list(sys.path), set(sys.modules), sys.modules["__main__"]
            with mock.patch.object(apoio, "FORGE_CHECK", sonda), mock.patch.object(apoio, "_CODIGO", []):
                for arg, casa in (("0", "a"), ("3", "b"), ("texto", "a"), ("estoura", "a")):  # o `HOME` muda: a carga o relê
                    with self.subTest(arg):
                        env = {"HOME": str(Path(d, casa)), "TMPDIR": d, "PATH": os.environ["PATH"]}
                        direto = subprocess.run([sys.executable, str(sonda), arg], env=env, capture_output=True, text=True, cwd=d)
                        filho = apoio.rodar_forge_check([arg], env, cwd=d)
                        self.assertEqual((filho.returncode, filho.stdout), (direto.returncode, direto.stdout), filho.stderr)
                        fim = direto.stderr.splitlines()[-1]  # o rastro da exceção muda nos quadros; a última linha não
                        self.assertEqual(filho.stderr.splitlines()[-1], fim)
            self.assertEqual((sys.path, sys.modules["__main__"], set(sys.modules) - modulos), (caminho, principal, set()))


if __name__ == "__main__":
    unittest.main()
