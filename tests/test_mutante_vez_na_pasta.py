"""E1.1295 (PR-2 do desenho do semáforo): o `bin/forge-mutante` de um plugin que mora numa pasta, rodado num projeto que mora
em outra, pede a vez ao semáforo com o cwd no repositório da rodada (o do projeto), não no do plugin; o hook e o
`teto_sem_vez` continuam lidos da raiz do plugin. Obrigações: a vez aparece no registro do projeto e não no do plugin (pasta
do evento), o hook do projeto nunca roda (A1), a rodada de uma subpasta manda o toplevel (A2) e o teto sem a vez vem do plugin.

Layout da fixture: `base/plugin/{bin,hooks}` e `base/projeto/` (git, lib, tests, spec); a ferramenta roda por
`python -I base/plugin/bin/forge-mutante` com cwd no projeto. Repositório git temporário, pasta pessoal temporária, sem rede,
sem FORGE_ENTRADA (não herda o ambiente do CI). Os testes de pasta falham na develop e8136320 porque a ferramenta pede a vez
com `cwd=raiz` (a pasta do plugin); o PR-2 (`cwd=pasta`) os põe verdes: o `expectedFailure` sai com o código.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
AMBIENTE = sem_manutencao({**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
                           "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                           "GIT_COMMITTER_EMAIL": "t@t"})
# hook de brinquedo: grava o evento e o cwd; só no `__main__`, porque o `teto_sem_vez` o importa como módulo
HOOK = ("import json, os, pathlib, sys\nCARGA_MAXIMA = 1.0\nFOLGA_GB = 1.0\n\n"
        "if __name__ == '__main__':\n"
        "    pathlib.Path('semaforo.json').write_text(json.dumps(dict(argv=sys.argv[1:], cwd=os.getcwd())))\n    sys.exit(RC)\n")
INTRUSO = "import pathlib\npathlib.Path('intruso').write_text('o hook do projeto rodou')\n"
# medida da máquina de brinquedo: carga e memória que passam do teto (o `teto_sem_vez` recusa)
AGENTES = "PISO_GB_PADRAO = 1.0\n\n\ndef medir():\n    return 100.0, 0.1, None\n\n\ndef nucleos():\n    return 1\n"
LIB = "def limite(x):\n    if x > 10:\n        return 2\n    return 0\n"
TESTE = ("import unittest\nimport lib\n\n\nclass T(unittest.TestCase):\n    def test_borda(self):\n"
         "        self.assertEqual(lib.limite(11), 2)\n")
SPEC = {"pedido": "v1", "executor": "unittest", "mutantes": [
    {"id": "M1", "guarda": "limite", "arquivo": "lib.py", "de": "x > 10", "para": "x >= 100", "testes": ["tests.test_lib.T.test_borda"]}]}
MOTIVO = ("E1.1295: o PR-2 ainda não está no código; a ferramenta pede a vez com cwd=raiz do plugin (bin/forge-mutante, "
          "esperar_a_vez), não no repositório da rodada")


class VezNaPastaDoProjeto(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        base = Path(self._tmp.name).resolve()
        self.plugin, self.projeto = base / "plugin", base / "projeto"
        (self.plugin / "bin").mkdir(parents=True)
        (self.plugin / "hooks").mkdir()
        (self.projeto / "tests").mkdir(parents=True)
        (self.projeto / "sub").mkdir()
        for nome in ("forge-mutante", "forge_apoio_testes.py"):
            shutil.copy(RAIZ / "bin" / nome, self.plugin / "bin" / nome)
        self.env = dict(AMBIENTE, FORGE_MAQUINA=str(base / "maquina"), XDG_RUNTIME_DIR=str(base))
        self.env["HO" + "ME"] = str(base / "casa")
        self.env.pop("FORGE_ENTRADA", None)
        self.hook(0)
        (self.projeto / ".gitignore").write_text("semaforo.json\nintruso\n__pycache__/\n")
        (self.projeto / "lib.py").write_text(LIB)
        (self.projeto / "tests" / "test_lib.py").write_text(TESTE)
        (self.projeto / "sub" / "x.txt").write_text("x\n")
        spec = self.projeto / "spec.json"
        spec.write_text(json.dumps(SPEC))
        self.spec = str(spec)
        for args in (("init", "-q", "-b", "melhoria/x"), ("add", "-A"), ("commit", "-q", "-m", "base")):
            subprocess.run(["git", *args], cwd=self.projeto, env=AMBIENTE, capture_output=True, text=True, check=True)

    def hook(self, rc):
        (self.plugin / "hooks" / "pesado.py").write_text(HOOK.replace("RC", str(rc)))

    def roda(self, cwd=None, **env):
        return subprocess.run([sys.executable, "-I", str(self.plugin / "bin" / "forge-mutante"), self.spec],
                              cwd=cwd or self.projeto, env={**self.env, **env}, capture_output=True, text=True, timeout=120)

    def evento(self, pasta):
        arquivo = pasta / "semaforo.json"
        return json.loads(arquivo.read_text()) if arquivo.exists() else None

    @unittest.expectedFailure  # E1.1295: vermelho até o PR-2 (cwd=pasta); ver MOTIVO
    def test_forge_mutante_de_fora_pede_a_vez_na_pasta_do_projeto(self):
        """Quebra se a vez for pedida com o cwd no plugin: o evento nasce em `plugin/`, não em `projeto/`."""
        r = self.roda()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        evento = self.evento(self.projeto)
        self.assertIsNotNone(evento, "a vez do projeto nasce na pasta do projeto: " + MOTIVO)
        self.assertEqual(Path(evento["cwd"]).resolve(), self.projeto)
        self.assertEqual(evento["argv"], ["--rodada"])
        self.assertIsNone(self.evento(self.plugin), "a vez não nasce na pasta do plugin")

    @unittest.expectedFailure  # E1.1295: vermelho até o PR-2 (cwd=pasta); ver MOTIVO
    def test_forge_mutante_de_subpasta_manda_o_toplevel(self):
        """A2: com o cwd em `projeto/sub`, o evento leva o toplevel do repositório (o chdir da ferramenta vem antes)."""
        r = self.roda(cwd=self.projeto / "sub")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        evento = self.evento(self.projeto)
        self.assertIsNotNone(evento, "o toplevel do projeto é a pasta do evento: " + MOTIVO)
        self.assertEqual(Path(evento["cwd"]).resolve(), self.projeto)
        self.assertIsNone(self.evento(self.projeto / "sub"))

    def test_forge_mutante_nao_roda_o_hook_do_projeto(self):
        """A1 (controle, verde hoje): o `hooks/pesado.py` do projeto nunca roda; o hook é sempre o do plugin."""
        (self.projeto / "hooks").mkdir()
        (self.projeto / "hooks" / "pesado.py").write_text(INTRUSO)
        r = self.roda()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse((self.projeto / "intruso").exists(), "o hook do projeto rodou")
        self.assertFalse((self.plugin / "intruso").exists())

    def test_teto_sem_vez_vem_do_plugin_e_nao_do_projeto(self):
        """Controle (verde hoje): sem a vez (rc 3), a medida e o teto vêm dos módulos do plugin; o projeto, sem `hooks/`,
        não os tem. Quebra se `teto_sem_vez` ler a pasta da rodada: a medida some e a rodada segue em vez de recusar."""
        self.hook(3)
        (self.plugin / "hooks" / "agentes.py").write_text(AGENTES)
        self.assertFalse((self.projeto / "hooks").exists())
        r = self.roda()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("acima do teto", r.stderr)
        self.assertIn("Nada foi executado", r.stderr)

    @unittest.expectedFailure  # E1.1295: depende do PR-2 (cwd=pasta) e do PR-1 (o --rodada num projeto pede a vez)
    def test_a_vez_real_aparece_no_registro_do_projeto_e_nao_no_do_plugin(self):
        """Ponta a ponta com o hook real: plugin com `hooks/` e `plugin.json`, projeto com `.forge/versao`. A vez fica em
        `projeto/.forge/run/pesado.json`; o `plugin/.forge/run` fica sem ela. Vermelho hoje: a vez cai no plugin (PR-2) e o
        `--rodada` num projeto sai sem pedir (PR-1)."""
        shutil.rmtree(self.plugin / "hooks")
        shutil.copytree(RAIZ / "hooks", self.plugin / "hooks", ignore=shutil.ignore_patterns("__pycache__"))
        (self.plugin / ".claude-plugin").mkdir()
        (self.plugin / ".claude-plugin" / "plugin.json").write_text('{"name": "forge"}')
        (self.projeto / ".forge").mkdir()
        (self.projeto / ".forge" / "versao").write_text("0.49.5\n")
        (self.projeto / ".forge" / "config.json").write_text(json.dumps({"pesados": ["npm test"]}))
        r = self.roda(CLAUDE_PROJECT_DIR=str(self.projeto))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue((self.projeto / ".forge" / "run" / "pesado.json").exists(), "a vez no registro do projeto: " + MOTIVO)
        self.assertFalse((self.plugin / ".forge" / "run" / "pesado.json").exists(), "a vez no registro do plugin")


if __name__ == "__main__":
    unittest.main()
