"""E900.1086 (RQ2 da M10.2, E9 da ADR 0019): a `lista_fechada` com o `origin` que não responde recusa e diz o que fazer; sem `origin`
configurado, vale o ref local; com resposta, a develop remota."""
import functools
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "tests"))
from ambiente_git import remoto_sem_manutencao, sem_manutencao  # noqa: E402
from apoio_carregar import carregar  # noqa: E402

COBRE = ("bin/forge_pareceres.py",)
REF = "refs/remotes/origin/develop"


@functools.lru_cache(maxsize=None)
def fp():
    return carregar("forge_pareceres_sem_rede", RAIZ / "bin" / "forge_pareceres.py")


class ListaFechadaSemRede(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="lista-sem-rede-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        base = {"PATH": "/usr/bin:/bin", "HOME": str(self.tmp)}
        self.env = sem_manutencao(base | {"GIT_CONFIG_NOSYSTEM": "1"})
        ambiente = mock.patch.dict(os.environ, base, clear=True)
        ambiente.start()
        self.addCleanup(ambiente.stop)
        self.remoto, self.repo = self.tmp / "remoto.git", self.tmp / "repo"
        self.git("init", "-q", "--bare", "-b", "develop", str(self.remoto), cwd=self.tmp)
        remoto_sem_manutencao(self.remoto)
        self.git("init", "-q", "-b", "develop", str(self.repo), cwd=self.tmp)
        self.git("remote", "add", "origin", str(self.remoto))
        arquivo = self.repo / fp().LISTA_FECHADA
        arquivo.parent.mkdir()
        arquivo.write_text("[7]\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "x")
        self.git("push", "-q", "origin", "develop")
        self.git("fetch", "-q", "origin")

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd or self.repo, env=self.env, check=True, capture_output=True, text=True).stdout

    def lida(self):
        """O que a `lista_fechada` devolve ou, na Recusa, o texto dela."""
        try:
            return fp().lista_fechada(str(self.repo))
        except fp().Recusa as e:
            return f"Recusa: {e}"

    def sem_origin(self):
        """A cópia que nunca teve o `origin`, com o ref local que ela tiver."""
        commit = self.git("rev-parse", "HEAD").strip()
        self.git("remote", "remove", "origin")
        self.git("update-ref", REF, commit)

    def test_origin_que_nao_responde_recusa_e_diz_o_que_fazer(self):
        for endereco in (str(self.tmp / "nao-existe.git"), "ssh://git@127.0.0.1:1/grupo/projeto.git"):
            with self.subTest(endereco=endereco):
                self.git("remote", "set-url", "origin", endereco)
                self.assertRegex(str(self.lida()), "^Recusa: o origin não respondeu.*Rode git ls-remote origin refs/heads/develop")

    def test_config_que_nao_se_le_recusa(self):
        """Não ler a config não prova que falta o `origin`."""
        with open(self.repo / ".git" / "config", "a", encoding="utf-8") as f:
            f.write("[quebrada\n")
        self.assertRegex(str(self.lida()), "^Recusa: o origin não respondeu")

    def test_origin_sem_endereco_recusa(self):
        """O `origin` que só tem outras chaves está configurado."""
        self.git("config", "--unset", "remote.origin.url")
        self.assertRegex(str(self.lida()), "^Recusa: o origin não respondeu")

    def test_sem_origin_vale_o_ref_local(self):
        self.sem_origin()
        self.assertEqual(self.lida(), frozenset({7}))

    def test_sem_origin_e_sem_ref_local_dormente(self):
        self.sem_origin()
        self.git("update-ref", "-d", REF)
        self.assertIsNone(self.lida())

    def test_outro_remoto_nao_e_o_origin(self):
        self.sem_origin()
        self.git("remote", "add", "origin2", str(self.tmp / "nao-existe.git"))
        self.assertEqual(self.lida(), frozenset({7}))

    def test_com_resposta_nada_muda(self):
        self.assertEqual(self.lida(), frozenset({7}))
        self.git("push", "-q", "origin", "develop:outra")
        self.git("symbolic-ref", "HEAD", "refs/heads/outra", cwd=self.remoto)
        self.git("update-ref", "-d", "refs/heads/develop", cwd=self.remoto)
        self.assertEqual(self.lida(), frozenset({7}))  # respondeu sem a develop: segue o ref local


if __name__ == "__main__":
    unittest.main()
