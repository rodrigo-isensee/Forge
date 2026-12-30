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

    def ssh_falso(self, pasta, condicao="true"):
        """Um `ssh` que registra a chamada e, se a `condicao` do shell vale, roda aqui o comando pedido ao servidor."""
        programa = self.tmp / pasta / "ssh"
        programa.parent.mkdir()
        programa.write_text(f'#!/bin/sh\necho x >> "{programa}.rodou"\n{condicao} || exit 255\nfor c; do :; done\neval "$c"\n',
                            encoding="utf-8")
        programa.chmod(0o755)
        return programa, Path(f"{programa}.rodou")

    def recusa_o_que_o_terminal_le(self, ambiente=None):
        """O git com a config do usuário e o `ambiente` lê a develop; a `lista_fechada`, no mesmo ambiente, recusa e diz a causa."""
        lido = subprocess.run(["git", "ls-remote", "origin", "refs/heads/develop"], cwd=self.repo, capture_output=True, text=True,
                              env=sem_manutencao(self.env | (ambiente or {})))
        self.assertEqual((lido.returncode, lido.stdout.split("\t")[1:]), (0, ["refs/heads/develop\n"]))
        with mock.patch.dict(os.environ, ambiente or {}):
            texto = str(self.lida())
        self.assertRegex(texto, "^Recusa: .*Se ele responder, a causa é .*variáveis GIT_.*insteadOf da config global.*core.sshCommand")
        self.assertRegex(texto, "git remote set-url origin <endereço>.*chave ou o host no ~/.ssh/config")
        return texto

    def test_atalho_da_config_global_recusa_e_o_endereco_completo_resolve(self):
        self.git("config", "--global", f"url.{self.tmp}/.insteadOf", "atalho:")
        self.git("remote", "set-url", "origin", "atalho:remoto.git")
        self.recusa_o_que_o_terminal_le()
        self.git("remote", "set-url", "origin", str(self.remoto))
        self.assertEqual(self.lida(), frozenset({7}))

    def test_ssh_do_usuario_nao_roda_e_o_ssh_config_resolve(self):
        """O programa do `core.sshCommand` global e o do `GIT_SSH_COMMAND` não rodam; com o host no `~/.ssh/config`, o ssh padrão lê."""
        config = self.tmp / ".ssh" / "config"
        padrao, _ = self.ssh_falso("padrao", f'test -f "{config}"')
        do_usuario, rodou = self.ssh_falso("do-usuario")
        self.git("remote", "set-url", "origin", f"ssh://git@servidor.exemplo{self.remoto}")
        with mock.patch.dict(os.environ, {"PATH": f"{padrao.parent}:/usr/bin:/bin"}):
            for nome, ambiente in (("GIT_SSH_COMMAND", {"GIT_SSH_COMMAND": str(do_usuario)}), ("core.sshCommand", {})):
                if not ambiente:
                    self.git("config", "--global", "core.sshCommand", str(do_usuario))
                with self.subTest(nome=nome):
                    rodou.unlink(missing_ok=True)
                    texto = self.recusa_o_que_o_terminal_le(ambiente)
                    self.assertEqual(rodou.read_text(encoding="utf-8"), "x\n")  # só a leitura do terminal o rodou
                    self.assertNotIn("servidor.exemplo", texto)
            config.parent.mkdir()
            config.touch()
            self.assertEqual(self.lida(), frozenset({7}))

    def test_chave_que_a_sessao_nao_ve_recusa_e_diz_a_saida(self):
        padrao, rodou = self.ssh_falso("sem-chave", "false")
        self.git("remote", "set-url", "origin", f"ssh://git@servidor.exemplo{self.remoto}")
        with mock.patch.dict(os.environ, {"PATH": f"{padrao.parent}:/usr/bin:/bin"}):
            texto = str(self.lida())
        self.assertTrue(rodou.exists())
        self.assertRegex(texto, "^Recusa: .*chave ssh na sessão do agente, o sandbox pode escondê-la: repita no seu terminal ou ponha o "
                                "origin em https")
        self.assertNotIn("servidor.exemplo", texto)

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
