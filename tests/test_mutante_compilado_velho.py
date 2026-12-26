"""`bin/forge-mutante` (MUTANTE-DEFEITOS-TRIADOS, E900.448): o filho `python3 -I` ignora o `PYTHONPYCACHEPREFIX` da
rodada e relê o `__pycache__` da cópia, que só compara o tamanho e o segundo do fonte. Mutante vivo quer dizer teste
fraco, nunca compilado velho."""
import contextlib
import importlib.machinery
import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_manutencao  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401  (guarda do .git/config comum)

COBRE = ("bin/forge-mutante",)

FERRAMENTA = Path(__file__).resolve().parent.parent / "bin" / "forge-mutante"
ORIGINAL, MUTADA = "def valor():\n    return 1\n", "def valor():\n    return 2\n"  # o mesmo tamanho, de propósito
FILHO = "import sys; sys.path.insert(0, '.'); import brinquedo; print(brinquedo.valor())"
TESTE = ("import subprocess\nimport sys\nimport unittest\n\n\nclass T(unittest.TestCase):\n"
         "    def test_valor(self):\n"
         f"        saida = subprocess.check_output([sys.executable, '-I', '-c', {FILHO!r}])\n"
         "        self.assertEqual(saida.strip(), b'1')\n")
MUTANTE = {"id": "M1", "guarda": "valor", "arquivo": "brinquedo.py", "de": "return 1", "para": "return 2",
           "testes": ["tests.test_brinquedo.T.test_valor"]}
AMBIENTE = sem_manutencao({**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")},
                           "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull,
                           "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                           "GIT_COMMITTER_EMAIL": "t@t"})


def carregar():
    carregador = importlib.machinery.SourceFileLoader("forge_mutante_compilado", str(FERRAMENTA))
    spec = importlib.util.spec_from_loader(carregador.name, carregador)
    modulo = importlib.util.module_from_spec(spec)
    carregador.exec_module(modulo)
    return modulo


def filho_isolado(pasta):
    """O que um filho `-I` enxerga da ferramenta de brinquedo, com o compilado que ele mesmo grava."""
    return subprocess.check_output([sys.executable, "-I", "-c", FILHO], cwd=pasta, timeout=60).decode().strip()


@contextlib.contextmanager
def mesmo_segundo():
    """Força o caso do defeito sem depender do relógio: a escrita sobre um arquivo que existe conserva a data dele."""
    real = Path.write_bytes

    def gravar(caminho, dados):
        antes = caminho.stat() if caminho.exists() else None
        escritos = real(caminho, dados)
        if antes:
            os.utime(caminho, ns=(antes.st_atime_ns, antes.st_mtime_ns))
        return escritos

    with mock.patch.object(Path, "write_bytes", gravar):
        yield


class CompiladoVelho(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.pasta = Path(pasta.name)
        ambiente = mock.patch.dict(os.environ, AMBIENTE, clear=True)
        ambiente.start()
        self.addCleanup(ambiente.stop)
        self.m = carregar()

    def brinquedo(self):
        raiz = self.pasta / "raiz"
        (raiz / "tests").mkdir(parents=True)
        (raiz / "brinquedo.py").write_text(ORIGINAL, encoding="utf-8")
        (raiz / "tests" / "test_brinquedo.py").write_text(TESTE, encoding="utf-8")
        return raiz

    def test_mutante_do_mesmo_tamanho_e_segundo_do_controle_morre(self):
        raiz = self.brinquedo()
        for args in (("init", "-q"), ("add", "."), ("commit", "-qm", "brinquedo")):
            subprocess.run(["git", *args], cwd=raiz, env=AMBIENTE, check=True, capture_output=True, timeout=60)
        sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=raiz, env=AMBIENTE, text=True, timeout=60).strip()
        trabalho = self.pasta / "trabalho"
        trabalho.mkdir()
        with mesmo_segundo():
            linha, codigo, rodou = self.m.provar(MUTANTE, sha, raiz, trabalho, 60, self.m.Controles())
        compilados = list((trabalho / "M1" / "__pycache__").glob("brinquedo.*.pyc"))
        self.assertTrue(compilados, "o filho -I não gravou compilado na cópia: o caso não foi forçado")
        self.assertEqual((linha.split(" · ")[:2], codigo, rodou), (["M1", "morreu"], 0, True), linha)

    def test_original_restaurado_nao_usa_o_compilado_do_mutante(self):
        copia = self.brinquedo()
        vistos, real = [], self.m.mutar

        def olhar_antes_de_mutar(onde, mutante):
            vistos.append(filho_isolado(onde))  # o que está na cópia logo depois da restauração
            return real(onde, mutante)

        with mesmo_segundo():
            self.assertIsNone(real(copia, MUTANTE)[1])
            self.assertEqual(filho_isolado(copia), "2")  # o compilado do mutante fica na cópia
            with mock.patch.object(self.m, "mutar", olhar_antes_de_mutar), \
                    mock.patch.object(self.m, "ler_no_commit", return_value=ORIGINAL.encode()), \
                    mock.patch.object(self.m, "rodar", return_value=None):
                self.m.par_que_nao_sobrevive(MUTANTE, "sha", copia, self.pasta, 60)
        self.assertEqual(vistos, ["1"])

    def test_trecho_grava_pelo_mesmo_ponto(self):
        patch = self.pasta / "trecho.patch"
        patch.write_text("--- a/brinquedo.py\n+++ b/brinquedo.py\n@@ -1,2 +1,2 @@\n def valor():\n"
                         "-    return 1\n+    return 2\n", encoding="utf-8")
        with mock.patch.object(self.m, "ler", return_value=ORIGINAL.encode()), \
                mock.patch.object(self.m, "gravar", create=True,
                                  side_effect=lambda alvo, dados: alvo.write_bytes(dados)) as gravar:
            self.m.aplicar_trecho(patch, "sha")
        self.assertEqual([c.args[0].name for c in gravar.call_args_list], ["brinquedo.py"])
        self.assertEqual(self.m.TRECHO["brinquedo.py"], MUTADA.encode())


if __name__ == "__main__":
    unittest.main()
