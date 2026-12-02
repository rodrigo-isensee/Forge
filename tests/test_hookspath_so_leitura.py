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

    def test_leitura_passa(self):
        for c in ("git config --get core.hooksPath", "git config --get-all core.hooksPath",
                  "git config --global --get core.hooksPath", "git config --show-origin --get core.hooksPath",
                  "git config --file .git/config --get core.hooksPath",
                  "git config --file=.git/config --get core.hooksPath", "git config --list",
                  "git config -l --show-scope", "git config core.hooksPath .githooks"):
            r = self.rodar(c)
            self.assertEqual(r.returncode, 0, f"{c}: {r.stderr}")


if __name__ == "__main__":
    unittest.main()
