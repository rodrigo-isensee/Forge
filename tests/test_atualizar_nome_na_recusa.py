"""O `forge atualizar` mostra escapado o caractere de controle dos nomes que lista (ATUALIZAR-NOME-COM-CONTROLE): as mudanças
não salvas, o repositório que fica dentro do projeto e os arquivos trazidos da develop. Acento sai como é."""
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

# (nome no disco, em bytes; como tem de sair na tela): ESC, quebra de linha, marca de direção, separador de linha, acento, byte inválido
NOMES = ((b"cor\x1b[31m.txt", "cor\\u001b[31m.txt"),
         (b"duas\nlinhas.txt", "duas\\u000alinhas.txt"),
         ("dir\u202eitxt.txt".encode(), "dir\\u202eitxt.txt"),
         ("sep\u2028ara.txt".encode(), "sep\\u2028ara.txt"),
         ("relatório ç.txt".encode(), "relatório ç.txt"),
         (b"ruim\xff.txt", "ruim\\xff.txt"))


class Nomes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.atualizar = carregar("forge-atualizar")

    def setUp(self):
        tmp = Path(tempfile.mkdtemp(prefix="nome-na-recusa-")).resolve()
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        self.proj = tmp / "proj"
        self.proj.mkdir()
        self.env = sem_manutencao(sem_git_herdado(HOME=str(tmp), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=str(tmp / "gitconfig"),
                                             GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@exemplo.test",
                                             GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@exemplo.test"))
        ambiente = mock.patch.dict(os.environ, self.env, clear=True)  # o código testado roda o git com este ambiente
        ambiente.start()
        self.addCleanup(ambiente.stop)
        self.git("init", "-q", "-b", "trabalho")
        self.git("commit", "-q", "--allow-empty", "-m", "inicio")

    def git(self, *args, em=None):
        r = subprocess.run(["git", "-C", os.fsdecode(em or self.proj), *args], env=self.env, capture_output=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.decode().strip()

    def criar(self, nome, pasta=b""):
        caminho = os.path.join(os.fsencode(self.proj), pasta, nome)
        os.makedirs(os.path.dirname(caminho), exist_ok=True)
        with open(caminho, "wb") as arq:
            arq.write(b"x\n")

    def trazer(self, nomes, pasta=b""):
        antes = self.git("rev-parse", "HEAD")
        for nome in nomes:
            self.criar(nome, pasta)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "da develop")
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            self.atualizar.trazidos(self.proj, antes)
        return saida.getvalue()

    def assertSoEscapado(self, texto, esperados):
        linhas = texto.split("\n")  # só pela quebra real: splitlines() também quebraria no separador Unicode cru
        for esperado in esperados:
            self.assertIn(f"  - {esperado}", linhas, repr(texto))
        for cru in ("\x1b", "\u202e", "\u2028"):
            self.assertNotIn(cru, texto)

    def test_nao_salvas_saem_escapadas(self):
        for nome, _ in NOMES:
            self.criar(nome)
        nomes = self.atualizar.mudancas_nao_salvas(self.proj)
        for so_data in (False, True):
            with self.subTest(so_data=so_data):
                self.assertSoEscapado(self.atualizar.explicar_nao_salvas(nomes, so_data), [e for _, e in NOMES])

    def test_repositorio_interno_sai_escapado(self):
        for nome, esperado in NOMES:
            with self.subTest(esperado):
                sub = os.path.join(os.fsencode(self.proj), nome)
                os.mkdir(sub)
                self.git("init", "-q", "-b", "trabalho", em=sub)
                self.criar(b"app.txt", nome)
                self.git("add", "app.txt", em=sub)
                self.git("commit", "-q", "-m", "inicio", em=sub)
                self.git("add", os.fsdecode(nome))
                self.git("commit", "-q", "-m", "com repositório dentro")
                with open(os.path.join(sub, b"app.txt"), "wb") as arq:
                    arq.write(b"mudou\n")
                with self.assertRaises(SystemExit) as parada:
                    self.atualizar.mudancas_nao_salvas(self.proj)
                self.assertSoEscapado(str(parada.exception), [esperado])
                with open(os.path.join(sub, b"app.txt"), "wb") as arq:
                    arq.write(b"x\n")

    def test_trazidos_saem_escapados_e_inteiros(self):
        texto = self.trazer([n for n, _ in NOMES])
        self.assertIn(f"Arquivos trazidos da develop ({len(NOMES)}):", texto)
        self.assertSoEscapado(texto, [e for _, e in NOMES])

    def test_aviso_dos_trazidos_sensiveis_sai_escapado(self):
        texto = self.trazer([n for n, _ in NOMES], b".claude")
        aviso = texto[texto.index("Atenção"):]
        for _, esperado in NOMES:
            self.assertIn(f".claude/{esperado}", aviso)
        self.assertEqual(aviso.count("\n"), 1, repr(aviso))  # o aviso é uma linha só
        for cru in ("\x1b", "\u202e", "\u2028"):
            self.assertNotIn(cru, aviso)


if __name__ == "__main__":
    unittest.main()
