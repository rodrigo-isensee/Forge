"""O `apoio_forge_check_fork` roda o script como o `python3 <script>`: mesma saída, mesmo código e mesma leitura do ambiente."""
import atexit
import os
import subprocess
import sys
import tempfile
import unittest
import weakref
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


# A carga muda o `sys.path` e importa um módulo do repositório; a execução mostra o que um processo novo veria.
SONDA_DO_PROCESSO = """import atexit, os, sys, tempfile, weakref
from pathlib import Path
sys.path.insert(0, os.environ["REPOSITORIO"])
import do_repositorio
if __name__ == "__main__":
    print(sys.path)
    print(do_repositorio.CASA, "SO_NO_PAI" in os.environ, sys.modules["__main__"].__dict__ is globals())
    for nome, modulo in list(sys.modules.items()):
        if str(getattr(modulo, "__file__", None)).startswith(os.environ["REPOSITORIO"]):
            print("do repositório:", nome)
    sys.stdout.write("a\\r\\nb\\rc\\n")
    sys.stderr.write("d\\r\\ne\\rf\\n")
    pasta = tempfile.mkdtemp(dir=os.environ["SOBRAS"])
    weakref.finalize(do_repositorio, os.rmdir, pasta)
    atexit.register(print, "atexit do script")
"""


class IgualAoProcessoNovo(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.d = Path(pasta.name).resolve()
        self.repositorio, self.sobras = self.d / "repositorio", self.d / "sobras"
        self.repositorio.mkdir()
        self.sobras.mkdir()
        (self.repositorio / "do_repositorio.py").write_text("from pathlib import Path\nCASA = Path.home()\n", encoding="utf-8")
        (self.repositorio / "do_teste.py").write_text("", encoding="utf-8")
        self.sonda = self.d / "sonda"
        self.sonda.write_text(SONDA_DO_PROCESSO, encoding="utf-8")
        for remendo in (mock.patch.object(apoio, "FORGE_CHECK", self.sonda), mock.patch.object(apoio, "_CODIGO", []),
                        mock.patch.object(apoio, "_PROPRIAS", (str(self.repositorio) + os.sep,)),
                        mock.patch.object(sys, "path", [*sys.path, str(self.repositorio), str(self.d / "posto-pelo-pai")]),
                        mock.patch.dict(sys.modules), mock.patch.dict(os.environ, SO_NO_PAI="1", REPOSITORIO=str(self.repositorio))):
            remendo.start()
            self.addCleanup(remendo.stop)

    def env(self, casa, **mais):
        return {"HOME": str(self.d / casa), "TMPDIR": str(self.d), "PATH": os.environ["PATH"],
                "REPOSITORIO": str(self.repositorio), "SOBRAS": str(self.sobras), **mais}

    def test_o_filho_nao_herda_modulo_caminho_nem_variavel_do_pai(self):
        import do_teste  # noqa: F401,PLC0415  o pai já carregou os dois, com outro HOME
        import do_repositorio  # noqa: PLC0415
        self.assertNotEqual(do_repositorio.CASA, self.d / "a")
        caminho = list(sys.path)
        for mais in ({}, {"PYTHONPATH": os.pathsep.join([str(self.d / "do-env"), "relativo"])}):
            with self.subTest(mais):
                env = self.env("a", **mais)
                direto = subprocess.run([sys.executable, str(self.sonda)], env=env, capture_output=True, text=True, cwd=self.d)
                filho = apoio.rodar_forge_check([], env, cwd=self.d)
                self.assertEqual((filho.returncode, filho.stdout, filho.stderr), (0, direto.stdout, direto.stderr))
                self.assertIn("atexit do script", filho.stdout)
        self.assertEqual(sys.path, caminho)

    def test_a_carga_nao_deixa_modulo_nem_caminho_no_pai(self):
        caminho, modulos = list(sys.path), set(sys.modules)
        apoio._codigo()
        self.assertEqual((sys.path, set(sys.modules) - modulos), (caminho, set()))

    def test_a_saida_roda_a_limpeza_do_script_e_nunca_a_do_pai(self):
        do_pai = tempfile.mkdtemp(dir=self.d)
        limpeza = weakref.finalize(self, os.rmdir, do_pai)
        self.addCleanup(limpeza)
        marca = self.d / "atexit-do-pai"
        atexit.register(marca.touch)
        self.addCleanup(atexit.unregister, marca.touch)
        filho = apoio.rodar_forge_check([], self.env("a"), cwd=self.d)
        self.assertEqual(filho.returncode, 0, filho.stderr)
        self.assertEqual(list(self.sobras.iterdir()), [], "o finalize do script roda, como no processo novo")
        self.assertTrue(Path(do_pai).is_dir() and not marca.exists(), "o que o pai registrou não roda no filho")

    def test_o_pacote_sem_init_do_repositorio_tambem_sai(self):
        (self.repositorio / "pacote").mkdir()
        with mock.patch.object(sys, "path", [str(self.repositorio), *sys.path]):
            import pacote  # noqa: F401,PLC0415
        apoio._esquecer_modulos(["pacote"])
        self.assertNotIn("pacote", sys.modules)


if __name__ == "__main__":
    unittest.main()
