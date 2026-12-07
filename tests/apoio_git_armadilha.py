"""Apoio da sonda de E1.801 (v049, cartão GIT-LIDO-HERDA-CONFIG-DO-USUARIO): a cópia com o `diff.<x>.textconv` e o
`filter.<x>.clean` do atacante na config local, que `tests/test_git_neutro.py` (o `git()` do forge-check) e
`tests/test_forge_pareceres.py` (o `git_lido`) compartilham. Não é módulo de teste.

O programa do atacante só cria um arquivo-marca e repassa o conteúdo (finge sucesso); a marca não pode surgir, e a leitura
segue certa (o conteúdo cru) ou falha fechada (código diferente de 0)."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_git_herdado  # noqa: E402

ATRIBUTOS = (".gitattributes", ".git/info/attributes")  # o atributo na árvore e no `info/attributes`
QUEM = ("-c", "user.name=t", "-c", "user.email=t@t")


def env_limpo():
    """Sem as GIT_* herdadas e sem a config global e a de sistema de quem roda a suíte."""
    return sem_git_herdado(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)


def sh_git(*args, cwd):
    """Git da montagem: neutro ele mesmo, para a armadilha só valer no código testado."""
    return subprocess.run(["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", *args], cwd=cwd, check=True,
                          capture_output=True, text=True, env=env_limpo(), stdin=subprocess.DEVNULL)


class Armadilha(unittest.TestCase):
    """Cópia com `f` commitado como `x`, mudado para `y` na árvore, e o textconv e o clean do atacante na config local."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="git-armadilha-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.rep = self.tmp / "r"
        sh_git("init", "-q", str(self.rep), cwd=self.tmp)
        (self.rep / "f").write_text("x\n", encoding="utf-8")
        sh_git("add", "f", cwd=self.rep)
        sh_git(*QUEM, "commit", "-q", "-m", "c", cwd=self.rep)
        programa = self.tmp / "programa"
        # o textconv recebe o arquivo no argumento; o clean, o conteúdo na entrada
        programa.write_text(f'#!/bin/sh\ntouch "{self.tmp}/marca-$1"\nshift\nexec cat "$@"\n', encoding="utf-8")
        programa.chmod(0o755)
        sh_git("config", "diff.x.textconv", f"{programa} textconv", cwd=self.rep)
        sh_git("config", "filter.y.clean", f"{programa} clean", cwd=self.rep)
        (self.rep / "f").write_text("y\n", encoding="utf-8")
        ambiente = mock.patch.dict(os.environ, env_limpo(), clear=True)
        ambiente.start()
        self.addCleanup(ambiente.stop)

    def marcas(self):
        """As marcas criadas desde a última leitura (apagadas ao ler: cada subteste vê só as suas)."""
        achadas = sorted(self.tmp.glob("marca-*"))
        for marca in achadas:
            marca.unlink()
        return [m.name for m in achadas]

    def com_atributos(self, onde):
        arquivo = self.rep / onde
        arquivo.parent.mkdir(exist_ok=True)
        arquivo.write_text("f diff=x filter=y\n", encoding="utf-8")
        return arquivo
