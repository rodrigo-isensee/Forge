"""E1.801 (v049, cartão GIT-LIDO-HERDA-CONFIG-DO-USUARIO, parte que falta depois do PR 1283): as leituras do git em
bin/forge-check (`git`, com `git_sem_filtros`) e em bin/forge_pareceres.py (`git_lido`) não rodam o `diff.<x>.textconv` nem
o `filter.<x>.clean` da config da cópia, com o atributo no `.gitattributes` da árvore ou no `info/attributes`.

Sonda: repositório descartável no TMPDIR; o programa do atacante só cria um arquivo-marca e repassa a entrada (finge
sucesso); a marca não pode surgir, e a leitura segue certa (o conteúdo cru) ou falha fechada (código diferente de 0)."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_git_herdado  # noqa: E402
from test_forge import carregar_forge_check  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
QUEM = ("-c", "user.name=t", "-c", "user.email=t@t")
ATRIBUTOS = (".gitattributes", ".git/info/attributes")


def env_limpo():
    return sem_git_herdado({k: v for k, v in os.environ.items() if not k.startswith(("FORGE_", "CLAUDE_"))},
                           GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)


def sh_git(*args, cwd):
    """Git da montagem: neutro ele mesmo, para a armadilha só valer no código testado."""
    return subprocess.run(["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", *args], cwd=cwd, check=True,
                          capture_output=True, text=True, env=env_limpo())


class Armadilha(unittest.TestCase):
    """Cópia com `f` commitado como `x`, mudado para `y` na árvore, e o textconv e o clean do atacante na config local."""

    @classmethod
    def setUpClass(cls):
        cls.fc = carregar_forge_check()
        cls.fp = SourceFileLoader("forge_pareceres_sem_filtros", str(RAIZ / "bin" / "forge_pareceres.py")).load_module()

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="git-sem-filtros-")).resolve()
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


class GitDoForgeCheck(Armadilha):
    def test_textconv_e_clean_nao_rodam_e_a_leitura_segue_certa(self):
        """Na base, o `diff`, o `show` e o `log -p` rodam o textconv (o `show` e o `log` nem leem a config)."""
        for onde in ATRIBUTOS:
            for args, esperado in ((("diff",), "+y"), (("show", "HEAD"), "+x"), (("log", "-p", "-1"), "+x"),
                                   (("status", "--porcelain"), "M f")):
                with self.subTest(atributos=onde, args=args):
                    atributos = self.com_atributos(onde)
                    cod, saida = self.fc.git(self.rep, *args)
                    atributos.unlink()
                    self.assertEqual((cod, self.marcas()), (0, []))
                    self.assertIn(esperado, saida.splitlines())

    def test_textconv_com_opcao_antes_do_subcomando_falha_fechado(self):
        """Opção global antes do subcomando: sem o `--no-textconv`, o textconv zerado pela leitura da config faz o git falhar."""
        self.com_atributos(".gitattributes")
        cod, _ = self.fc.git(self.rep, "--literal-pathspecs", "diff")
        self.assertNotEqual(cod, 0)
        self.assertEqual(self.marcas(), [])


class GitLido(Armadilha):
    def test_clean_nao_roda_e_a_leitura_segue_certa(self):
        for onde in ATRIBUTOS:
            with self.subTest(atributos=onde):
                atributos = self.com_atributos(onde)
                lido = self.fp.git_lido(str(self.rep), "status", "--porcelain")
                atributos.unlink()
                self.assertEqual((lido[0], " M f" in lido[1].splitlines(), self.marcas()), (0, True, []))

    def test_textconv_nao_roda_e_falha_fechado(self):
        for onde in ATRIBUTOS:
            for args in (("diff",), ("show", "HEAD")):
                with self.subTest(atributos=onde, args=args):
                    atributos = self.com_atributos(onde)
                    cod = self.fp.git_lido(str(self.rep), *args)[0]
                    atributos.unlink()
                    self.assertEqual((cod != 0, self.marcas()), (True, []))

    def test_leitura_dos_filtros_falha_e_o_comando_nao_roda(self):
        """Ramo de falha: o `config` sai 2 (fora de "nenhuma chave"); o comando não roda e o `git_lido` dá (128, "")."""
        falso = self.tmp / "bin"
        falso.mkdir()
        (falso / "git").write_text(f'#!/bin/sh\nfor a; do [ "$a" = --get-regexp ] && exit 2; done\ntouch "{self.tmp}/marca-git"\n',
                                   encoding="utf-8")
        (falso / "git").chmod(0o755)
        with mock.patch.dict(os.environ, {"PATH": f"{falso}{os.pathsep}{os.environ.get('PATH', '')}"}):
            self.assertEqual(self.fp.git_lido(str(self.rep), "status", "--porcelain"), (128, ""))
        self.assertEqual(self.marcas(), [])


if __name__ == "__main__":
    unittest.main()
