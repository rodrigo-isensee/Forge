"""E1.1295 (PR-2 do desenho do semáforo): o `bin/forge-mutante` de um plugin que mora numa pasta, rodado num projeto que mora
em outra, pede a vez ao semáforo com o cwd no repositório da rodada (o do projeto), não no do plugin; o hook e o
`teto_sem_vez` continuam lidos da raiz do plugin. Obrigações: a vez aparece no registro do projeto e não no do plugin (pasta
do evento), o hook do projeto nunca roda (A1), a rodada de uma subpasta manda o toplevel (A2) e o teto sem a vez vem do plugin.

Aqui ficam só as guardas do PR-2a, verdes na develop: `test_forge_mutante_nao_roda_o_hook_do_projeto`,
`test_teto_sem_vez_vem_do_plugin_e_nao_do_projeto` e `test_teto_do_prazo_ou_falha_vem_do_plugin_e_nao_do_projeto`; guardam que
o hook e a medida sem a vez vêm sempre da raiz do plugin. Os 3 testes da vez na pasta do projeto (de fora, de subpasta e o
ponta a ponta no registro) entram no PR-2b, com o código (`cwd=pasta` em `esperar_a_vez`), sem `expectedFailure` (E1.1463: a
catraca não deixa subir a contagem de testes pulados ou com falha esperada).

Layout da fixture: `base/plugin/{bin,hooks}` e `base/projeto/` (git, lib, tests, spec); a ferramenta roda por
`python -I base/plugin/bin/forge-mutante` com cwd no projeto. Repositório git temporário, pasta pessoal temporária, sem rede.
O ambiente vem de lista positiva (PATH, LANG, LC_ALL, TMPDIR) sobre `sem_git_herdado`: nenhum GIT_*, FORGE_* nem
CLAUDE_PROJECT_DIR do chamador entra (AR-3, AR-4).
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
from ambiente_git import sem_git_herdado  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
AMBIENTE = sem_git_herdado({k: os.environ[k] for k in ("PATH", "LANG", "LC_ALL", "TMPDIR") if k in os.environ},
                           GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null", GIT_AUTHOR_NAME="t",
                           GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
# hook de brinquedo: grava o evento e o cwd; só no `__main__`, porque o `teto_sem_vez` o importa como módulo
HOOK = ("import json, os, pathlib, sys\nCARGA_MAXIMA = 1.0\nFOLGA_GB = 1.0\n\n"
        "if __name__ == '__main__':\n"
        "    pathlib.Path('semaforo.json').write_text(json.dumps(dict(argv=sys.argv[1:], cwd=os.getcwd())))\n    sys.exit(RC)\n")
INTRUSO = "import pathlib\npathlib.Path('intruso').write_text('o hook do projeto rodou')\n"
# medida da máquina de brinquedo: carga e memória que passam do teto (o `teto_sem_vez` recusa)
AGENTES = "PISO_GB_PADRAO = 1.0\n\n\ndef medir():\n    return 100.0, 0.1, None\n\n\ndef nucleos():\n    return 1\n"
# A4: o projeto tenta dar folga à medida sem a vez; cada módulo grava uma marca (no cwd, o projeto) se for importado
AGENTES_PROJETO = ("import pathlib\npathlib.Path('marca-agentes').write_text('x')\nPISO_GB_PADRAO = 0.0\n\n\n"
                   "def medir():\n    return 0.0, 999.0, None\n\n\ndef nucleos():\n    return 1\n")
PESADO_PROJETO = "import pathlib\npathlib.Path('marca-pesado').write_text('x')\nCARGA_MAXIMA = 99\nFOLGA_GB = 0.0\n"
LIB = "def limite(x):\n    if x > 10:\n        return 2\n    return 0\n"
TESTE = ("import unittest\nimport lib\n\n\nclass T(unittest.TestCase):\n    def test_borda(self):\n"
         "        self.assertEqual(lib.limite(11), 2)\n")
SPEC = {"pedido": "v1", "executor": "unittest", "mutantes": [
    {"id": "M1", "guarda": "limite", "arquivo": "lib.py", "de": "x > 10", "para": "x >= 100", "testes": ["tests.test_lib.T.test_borda"]}]}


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
        self.hook(0)
        (self.projeto / ".gitignore").write_text("semaforo.json\nintruso\nmarca-*\n__pycache__/\n")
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

    def test_forge_mutante_nao_roda_o_hook_do_projeto(self):
        """Guarda do PR-2a. A1 (controle, verde hoje): o `hooks/pesado.py` do projeto nunca roda; o hook é sempre o do plugin."""
        (self.projeto / "hooks").mkdir()
        (self.projeto / "hooks" / "pesado.py").write_text(INTRUSO)
        r = self.roda()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse((self.projeto / "intruso").exists(), "o hook do projeto rodou")
        self.assertFalse((self.plugin / "intruso").exists())

    def test_teto_sem_vez_vem_do_plugin_e_nao_do_projeto(self):
        """Guarda do PR-2a (verde hoje). Sem a vez (rc 3), a medida e o teto vêm dos módulos do plugin, nunca do projeto, que
        traz `hooks/agentes.py` e `hooks/pesado.py` próprios dando folga (A4). Quebra se `teto_sem_vez` ler a pasta da
        rodada: a medida do projeto dá folga e a rodada segue em vez de recusar."""
        self.hook(3)
        (self.plugin / "hooks" / "agentes.py").write_text(AGENTES)
        (self.projeto / "hooks").mkdir()
        (self.projeto / "hooks" / "agentes.py").write_text(AGENTES_PROJETO)
        (self.projeto / "hooks" / "pesado.py").write_text(PESADO_PROJETO)
        r = self.roda()
        self.assertFalse((self.projeto / "marca-agentes").exists() or (self.projeto / "marca-pesado").exists(),
                         "um módulo do projeto foi importado")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("acima do teto", r.stderr)
        self.assertIn("Nada foi executado", r.stderr)

    def test_teto_do_prazo_ou_falha_vem_do_plugin_e_nao_do_projeto(self):
        """Guarda do PR-2a (A3, verde hoje). O ramo do prazo ou da falha (FORGE_SEMAFORO_ESPERA_S ilegível vira ValueError)
        também mede com os módulos do plugin: quebra se esse `teto_sem_vez` ler a pasta da rodada."""
        (self.plugin / "hooks" / "agentes.py").write_text(AGENTES)
        (self.projeto / "hooks").mkdir()
        (self.projeto / "hooks" / "agentes.py").write_text(AGENTES_PROJETO)
        (self.projeto / "hooks" / "pesado.py").write_text(PESADO_PROJETO)
        r = self.roda(FORGE_SEMAFORO_ESPERA_S="x")
        self.assertFalse((self.projeto / "marca-agentes").exists() or (self.projeto / "marca-pesado").exists(),
                         "um módulo do projeto foi importado")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("passou do prazo ou falhou", r.stderr)
        self.assertIn("acima do teto", r.stderr)



if __name__ == "__main__":
    unittest.main()
