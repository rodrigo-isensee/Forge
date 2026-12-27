"""O conflito do `forge atualizar` com nome fora do comum (ATUALIZAR-CONFLITO-NOME-CRU): a mesclagem é desfeita ou resolvida,
acento sai como é, marca de direção e byte inválido saem escapados, e conflito só no `.forge/versao` segue perguntando."""
import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_git_herdado, sem_manutencao  # noqa: E402
from test_atualizar_git_neutro import carregar  # noqa: E402

COBRE = ("bin/forge-atualizar",)

NOVA = "9.9.0"
RAMO = f"forge/upgrade-{NOVA}"


class Conflito(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.atualizar = carregar("forge-atualizar")

    def setUp(self):
        tmp = Path(tempfile.mkdtemp(prefix="conflito-nome-")).resolve()
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        self.proj = tmp / "proj"
        self.proj.mkdir()
        self.env = sem_manutencao(sem_git_herdado(HOME=str(tmp), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=str(tmp / "gitconfig"),
                                                  GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@exemplo.test",
                                                  GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@exemplo.test"))
        ambiente = mock.patch.dict(os.environ, self.env, clear=True)  # o código testado roda o git com este ambiente
        ambiente.start()
        self.addCleanup(ambiente.stop)
        self.git("init", "-q", "-b", "develop")
        self.git("remote", "add", "origin", str(self.proj))  # a develop "do remoto" é a do próprio repositório

    def git(self, *args, ok=True):
        r = subprocess.run(["git", "-C", str(self.proj), *args], env=self.env, capture_output=True)
        if ok:
            self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.decode("utf-8", "backslashreplace").strip()

    def gravar(self, nomes, texto):
        for nome in nomes:
            caminho = os.path.join(os.fsencode(self.proj), nome)
            os.makedirs(os.path.dirname(caminho), exist_ok=True)
            with open(caminho, "wb") as arq:
                arq.write(texto.encode() + b"\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", texto)

    def integrar(self, *nomes, confirma=False):
        """Muda `nomes` na develop e na branch do upgrade e traz a develop. Devolve (resultado, saída)."""
        self.gravar(nomes, "base")
        self.git("switch", "-q", "-c", RAMO)
        self.gravar(nomes, "do-upgrade")
        self.antes = self.git("rev-parse", "HEAD")
        self.git("switch", "-q", "develop")
        self.gravar(nomes, "da-develop")
        self.git("switch", "-q", RAMO)
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida), mock.patch.object(self.atualizar, "confirmar", return_value=confirma) as self.pergunta:
            deu = self.atualizar.integrar_develop(self.proj, NOVA)
        return deu, saida.getvalue()

    def assertDesfeita(self):
        self.assertFalse((self.proj / ".git" / "MERGE_HEAD").exists(), "sobrou mesclagem pela metade")
        self.assertEqual(self.git("rev-parse", "HEAD"), self.antes)
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_byte_invalido_sem_quote_path_nao_estoura(self):
        self.git("config", "core.quotePath", "false")
        deu, saida = self.integrar(b"ruim\xff.txt")
        self.assertFalse(deu)
        self.assertIn("deu conflito em: ruim\\xff.txt.", saida)
        self.assertDesfeita()

    def test_acento_sai_como_e(self):
        deu, saida = self.integrar("relatório ç.txt".encode(), b"outro.txt")
        self.assertFalse(deu)
        self.assertIn("deu conflito em: outro.txt, relatório ç.txt.", saida)
        self.assertDesfeita()

    def test_marca_de_direcao_sai_escapada(self):
        deu, saida = self.integrar("dir\u202eitxt.txt".encode())
        self.assertFalse(deu)
        self.assertIn("deu conflito em: dir\\u202eitxt.txt.", saida)
        self.assertNotIn("\u202e", saida)
        self.assertDesfeita()

    def test_so_o_arquivo_de_versao_segue_perguntando(self):
        deu, saida = self.integrar(b".forge/versao", confirma=True)
        self.assertTrue(deu, saida)
        self.pergunta.assert_called_once()
        self.assertEqual(self.git("show", "HEAD:.forge/versao"), "do-upgrade")

    def test_falha_na_leitura_da_lista_desfaz_a_mesclagem(self):
        real = subprocess.run

        def rodar(comando, *args, **kwargs):
            if "--diff-filter=U" in comando:
                comando = [*comando, "--opcao-que-nao-existe"]  # o git de verdade recusa a leitura
            return real(comando, *args, **kwargs)

        with mock.patch.object(subprocess, "run", rodar):
            deu, saida = self.integrar(b".forge/versao", confirma=True)
        self.assertFalse(deu)
        self.pergunta.assert_not_called()
        self.assertNotIn("deu conflito em", saida)
        self.assertIn("Desfiz a mesclagem", saida)
        self.assertDesfeita()


if __name__ == "__main__":
    unittest.main()
