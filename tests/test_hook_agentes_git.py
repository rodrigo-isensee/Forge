"""GIT-FORA-DO-PONTO-UNICO (v048 E14.446; A6 do #996): o `cat-file --batch-check` do `GitEmLote` (hooks/agentes.py) roda com a
receita do ponto único do git do forge-check (`GIT_NEUTRO` e `GIT_SEM_TRANSPORTE`), não só sem as GIT_* herdadas.

O hook roda fora do sandbox na pasta do agente. Num clone parcial, o `cat-file` de um objeto ausente faria a busca preguiçosa
no promisor, e ela roda o `remote.<n>.uploadpack` da config da pasta: comando da pasta executado pelo hook. Com o transporte
fechado (`GIT_ALLOW_PROTOCOL=none`, e `GIT_NO_LAZY_FETCH=1` no git 2.44+), o objeto ausente só sai ausente."""
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "tests"))
sys.path.insert(0, str(RAIZ / "hooks"))
import agentes  # noqa: E402
from ambiente_git import sem_manutencao  # noqa: E402

AUTOR = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}


class LoteSemTransporte(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.env = sem_manutencao({k: v for k, v in os.environ.items() if not k.startswith("GIT_")} | AUTOR
                                  | {"HOME": str(self.tmp)})
        self.origem, self.parcial = self.tmp / "origem", self.tmp / "parcial"
        self.git(self.tmp, "init", "-q", "-b", "develop", str(self.origem))
        self.git(self.origem, "commit", "-q", "--allow-empty", "-m", "x")
        self.ausente = self.git(self.origem, "rev-parse", "HEAD")
        self.git(self.tmp, "init", "-q", "-b", "develop", str(self.parcial))
        self.git(self.parcial, "commit", "-q", "--allow-empty", "-m", "y")
        self.presente = self.git(self.parcial, "rev-parse", "HEAD")
        self.marca = self.tmp / "rodou"
        programa = self.tmp / "upload-pack"
        programa.write_text(f"#!/bin/sh\ntouch '{self.marca}'\nexit 1\n")
        programa.chmod(programa.stat().st_mode | stat.S_IXUSR)
        for chave, valor in (("core.repositoryformatversion", "1"), ("extensions.partialClone", "origin"),
                             ("remote.origin.url", str(self.origem)), ("remote.origin.promisor", "true"),
                             ("remote.origin.uploadpack", str(programa))):
            self.git(self.parcial, "config", chave, valor)
        ambiente = mock.patch.dict(os.environ, {"HOME": str(self.tmp)})
        ambiente.start()
        self.addCleanup(ambiente.stop)

    def git(self, pasta, *args):
        return subprocess.run(["git", "-C", str(pasta), *args], check=True, capture_output=True, text=True,
                              env=self.env).stdout.strip()

    def test_objeto_ausente_no_clone_parcial_nao_roda_o_uploadpack_da_pasta(self):
        with agentes.GitEmLote(agentes.forge_check()) as lote:
            self.assertIsNone(lote.sha_do_commit(self.parcial, self.ausente))
        self.assertFalse(self.marca.exists(), "a busca preguiçosa rodou o remote.origin.uploadpack da pasta")

    def test_objeto_presente_segue_respondido(self):
        with agentes.GitEmLote(agentes.forge_check()) as lote:
            self.assertEqual(lote.sha_do_commit(self.parcial, self.presente), self.presente)
        self.assertFalse(self.marca.exists())


if __name__ == "__main__":
    unittest.main()
