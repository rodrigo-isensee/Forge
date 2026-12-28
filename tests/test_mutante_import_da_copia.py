"""`bin/forge-mutante` (MUTANTE-DEFEITOS-TRIADOS, v049 E1.4244): o teste rodado pelo executor importa o módulo de `bin/`
da cópia mutada. A pasta do script original não fica no `sys.path`: lida dali, a versão sem a mutação deixaria o mutante
vivo ("sobreviveu") com um teste que o mata. A ferramenta roda de um repositório de brinquedo, com o `bin/` dele."""
import importlib.machinery
import importlib.util
import os
import shutil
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

BIN = Path(__file__).resolve().parent.parent / "bin"
FERRAMENTA = ("forge-mutante", "forge_apoio_testes.py", "forge_semaforo.py")  # o script e o que ele carrega ao lado
CASO = ("import brinquedo\n\n\nclass T(unittest.TestCase):\n    def test_valor(self):\n"
        "        self.assertEqual(brinquedo.valor(), 1)\n")
# O teste que põe a `bin/` dele no fim do caminho: a do script original, se estiver lá, vence.
COM_CAMINHO = ("import sys\nimport unittest\nfrom pathlib import Path\n\n"
               "sys.path.append(str(Path(__file__).resolve().parent.parent / 'bin'))\n" + CASO)
SEM_CAMINHO = "import unittest\n\n" + CASO
AMBIENTE = sem_manutencao({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LANG": "C.UTF-8",
                           "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull,
                           "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                           "GIT_COMMITTER_EMAIL": "t@t"})


def carregar(caminho):
    carregador = importlib.machinery.SourceFileLoader("forge_mutante_import", str(caminho))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader(carregador.name, carregador))
    carregador.exec_module(modulo)
    return modulo


class ImportDaCopia(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.pasta = Path(pasta.name).resolve()

    def provar(self, teste, **ambiente):
        """A prova de um mutante de `bin/brinquedo.py`, com a ferramenta e o módulo sem a mutação na mesma `bin/`."""
        raiz, trabalho = self.pasta / "original", self.pasta / "trabalho"
        for nova in (raiz / "bin", raiz / "tests", trabalho):
            nova.mkdir(parents=True)
        for nome in FERRAMENTA:
            shutil.copy(BIN / nome, raiz / "bin" / nome)
        (raiz / "bin" / "brinquedo.py").write_text("def valor():\n    return 1\n", encoding="utf-8")
        (raiz / "tests" / "test_brinquedo.py").write_text(teste, encoding="utf-8")
        env = {**AMBIENTE, "HOME": str(self.pasta), "TMPDIR": str(self.pasta), **ambiente}
        for args in (("init", "-q"), ("add", "."), ("commit", "-qm", "brinquedo")):
            subprocess.run(["git", *args], cwd=raiz, env=env, check=True, capture_output=True, timeout=60)
        sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=raiz, env=env, text=True, timeout=60).strip()
        mutante = {"id": "M1", "guarda": "valor", "arquivo": "bin/brinquedo.py", "de": "return 1", "para": "return 2",
                   "testes": ["tests.test_brinquedo.T.test_valor"]}
        with mock.patch.dict(os.environ, env, clear=True):
            m = carregar(raiz / "bin" / "forge-mutante")
            # O aviso de teste fora do commit leria o git pelo forge-check, que o brinquedo não tem; o teste está no commit.
            with mock.patch.object(m, "teste_no_commit", return_value=True):
                linha, codigo, _ = m.provar(mutante, sha, raiz, trabalho, 60, m.Controles())
        return linha.split(" · ")[1], codigo

    def test_modulo_de_bin_vem_da_copia_mutada(self):
        self.assertEqual(self.provar(COM_CAMINHO), ("morreu", 0))

    def test_bin_original_por_link_no_pythonpath_tambem_sai(self):
        link = self.pasta / "atalho"
        link.symlink_to(self.pasta / "original" / "bin")
        self.assertEqual(self.provar(COM_CAMINHO, PYTHONPATH=str(link)), ("morreu", 0))

    def test_sem_a_bin_da_copia_no_caminho_o_import_falha_a_vista(self):
        self.assertEqual(self.provar(SEM_CAMINHO), ("controle vermelho", 2))


if __name__ == "__main__":
    unittest.main()
