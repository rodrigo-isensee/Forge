"""HOOKSPATH-SO-LEITURA (v048 E14.1282, R-VERIFY): o hook `conformidade` deixa ler `core.hooksPath` (`git config --get`,
`--list`) e segue recusando toda escrita dele (`--global`, `--file`, `-c`, `--unset`), também misturada a uma leitura.
Casos de abuso: uma forma de escrita por teste; controle: as leituras passam. Pastas temporárias só deste teste."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

RAIZ = Path(__file__).resolve().parent.parent


class HooksPath(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(self.enterContext(tempfile.TemporaryDirectory(prefix="forge-hookspath-")))
        self.proj = self.tmp / "proj"
        (self.proj / ".forge").mkdir(parents=True)
        (self.proj / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
        subprocess.run(["git", "init", "-q", str(self.proj)], check=True, env=sem_manutencao(self.env()))

    def env(self):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "FORGE_")) and k != "CLAUDE_PROJECT_DIR"}
        return {**env, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}

    def rodar(self, comando):
        dados = {"tool_name": "Bash", "tool_input": {"command": comando}, "hook_event_name": "PreToolUse",
                 "agent_type": "forge:node-backend"}
        return subprocess.run([sys.executable, str(RAIZ / "hooks" / "conformidade.py")], input=json.dumps(dados),
                              cwd=self.proj, env=self.env(), capture_output=True, text=True, timeout=120)

    def recusa(self, *comandos):
        for c in comandos:
            r = self.rodar(c)
            self.assertEqual(r.returncode, 2, f"{c}: {r.stderr}")
            self.assertIn("R-VERIFY: core.hooksPath", r.stderr, c)

    def test_escrita_global_recusa(self):
        self.recusa("git config --global core.hooksPath /tmp/h", "git config --global core.hooksPath .githooks")

    def test_escrita_por_arquivo_recusa(self):
        self.recusa("git config --file .git/config core.hooksPath /tmp/h", "git config -f x core.hooksPath .githooks",
                    "git config --file=.git/config core.hooksPath /tmp/h")

    def test_escrita_por_c_recusa_tambem_antes_de_uma_leitura(self):
        self.recusa("git -c core.hooksPath=/tmp/h commit -m x", "git -c core.hooksPath=/tmp/h config --get core.hooksPath")

    def test_unset_recusa_tambem_junto_de_uma_leitura(self):
        self.recusa("git config --unset core.hooksPath", "git config --global --unset-all core.hooksPath",
                    "git config unset core.hooksPath", "git config --get core.hooksPath --unset",
                    "git config --get core.hooksPath --unset-a", "git config -le core.hooksPath",
                    "git config --get core.hooksPath --list", "git config --get core.hooksPath --add /tmp/h")

    def test_edicao_curta_recusa_junto_de_uma_leitura(self):
        self.recusa("git config --get core.hooksPath -e", "git config -e --get-all core.hooksPath")

    def test_valor_de_f_e_file_nao_conta_como_leitura(self):
        """A1 (review e revisao-seguranca 619b561): o nome do arquivo depois de `-f`/`--file` não é a ação de leitura; sem
        ação, o git grava a chave nesse arquivo. Sonda S1 do review: hook da branch, `git config -f --get core.hooksPath /tmp/v048-hookspath-h`
        Sonda S1 da segurança: hook no head a915648e, papel node-backend: `git -C .git config -f -l core.hooksPath /tmp/v048-hookspath-h` (idem `git config --file --get core.hooksPath /tmp/v048-hookspath-h`, `git config -f --list core.hooksPath /tmp/v048-hookspath-h`)
        Sonda S2 da segurança: mesmo comando no hook da base 89858b87 (lá já recusava; este teste guarda que segue assim)."""
        self.recusa("git config -f --get core.hooksPath /tmp/v048-hookspath-h",
                    "git -C .git config -f -l core.hooksPath /tmp/v048-hookspath-h",
                    "git config --file --get core.hooksPath /tmp/v048-hookspath-h",
                    "git config -f --list core.hooksPath /tmp/v048-hookspath-h",
                    "git config -f --get-regexp core.hooksPath /tmp/v048-hookspath-h")

    def test_link_com_o_nome_da_acao_nao_troca_a_chave_do_repositorio(self):
        """Sonda S2 do review: `git config -f --get core.hooksPath /tmp/v048-hookspath-h` num repositório com o link `--get` para `.git/config`
        O comando só roda se o hook o deixa passar; a chave do repositório fica intacta."""
        (self.proj / "--get").symlink_to(".git/config")
        comando = "git config -f --get core.hooksPath /tmp/v048-hookspath-h"
        r = self.rodar(comando)
        if r.returncode == 0:
            subprocess.run(comando.split(), cwd=self.proj, env=sem_manutencao(self.env()), capture_output=True)
        lida = subprocess.run(["git", "config", "--get", "core.hooksPath"], cwd=self.proj, env=sem_manutencao(self.env()),
                              capture_output=True, text=True)
        self.assertEqual(lida.stdout, "", "a chave do repositório mudou")
        self.assertEqual(r.returncode, 2, r.stderr)

    def test_git_grava_no_arquivo_com_o_nome_da_acao_e_o_inclui(self):
        """Sonda S3 da segurança (o porquê do A1, no git real): git real em repositório descartável, chave neutra: `git -C .git config -f -l sonda.chave v`; `git config --worktree include.path ./-l`; `git config --get sonda.chave`"""
        def git(*args, cwd=self.proj):
            return subprocess.run(["git", *args], cwd=cwd, env=sem_manutencao(self.env()), capture_output=True, text=True)
        git("-C", ".git", "config", "-f", "-l", "sonda.chave", "v")
        self.assertTrue((self.proj / ".git" / "-l").is_file(), "o git não gravou o arquivo -l")
        git("config", "--worktree", "include.path", "./-l")
        self.assertEqual(git("config", "--get", "sonda.chave").stdout.strip(), "v")
        self.recusa("git -C .git config -f -l core.hooksPath /tmp/v048-hookspath-h")

    def test_acao_depois_de_posicional_nao_conta_como_leitura(self):
        """A2 (revisao-seguranca b4ebaa6): o git para de ler opções na 1.ª não opção; a ação depois dela é posicional e o
        git grava a chave. Sonda S4 da segurança: hook no head d40d89d2, papel de agente de stack: `git config core.hooksPath /tmp/v048-hookspath-h --get` (idem com `-l` e `--list`)"""
        self.recusa("git config core.hooksPath /tmp/v048-hookspath-h --get",
                    "git config core.hooksPath /tmp/v048-hookspath-h -l",
                    "git config core.hooksPath /tmp/v048-hookspath-h --list",
                    "git config core.hooksPath /tmp/v048-hookspath-h --get-all",
                    "git config --global core.hooksPath /tmp/v048-hookspath-h --get",
                    "git config -- core.hooksPath /tmp/v048-hookspath-h --get")

    def test_git_grava_com_a_acao_depois_de_posicional(self):
        """Sonda S5 da segurança (o porquê do A2, no git real): git real em repositório descartável, chave neutra: `git config sonda.chave v --get` (idem `-l`, `--list`, `--get-all`)"""
        for acao in ("--get", "-l", "--list", "--get-all"):
            env = sem_manutencao(self.env())
            subprocess.run(["git", "config", "--unset-all", "sonda.chave"], cwd=self.proj, env=env, capture_output=True)
            subprocess.run(["git", "config", "sonda.chave", "v", acao], cwd=self.proj, env=env, capture_output=True)
            lida = subprocess.run(["git", "config", "--get", "sonda.chave"], cwd=self.proj, env=env, capture_output=True,
                                  text=True)
            self.assertEqual(lida.stdout.strip(), "v", acao)

    def test_leitura_passa(self):
        for c in ("git config --get core.hooksPath", "git config --get-all core.hooksPath",
                  "git config --global --get core.hooksPath", "git config --show-origin --get core.hooksPath",
                  "git config --file .git/config --get core.hooksPath",
                  "git config --file=.git/config --get core.hooksPath", "git config --list",
                  "git config -l --show-scope", "git config core.hooksPath .githooks",
                  "git config -f --show-origin --get core.hooksPath", "git config -f .git/config -l",
                  "git config --get -- core.hooksPath"):
            r = self.rodar(c)
            self.assertEqual(r.returncode, 0, f"{c}: {r.stderr}")


if __name__ == "__main__":
    unittest.main()
