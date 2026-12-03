"""O7-SEMAFORO-PESADO (E14.1425): a rodada pesada de agente e de portão (`bin/forge-testes` dirigido e `bin/forge-mutante`) pede
a vez ao semáforo do hook `pesado` antes de rodar, espera e nunca falha. Resto do envio, que já pede (`test_pre_push_semaforo`).

Cada teste roda a ferramenta de verdade num repositório descartável com um `hooks/pesado.py` de brinquedo que grava o evento
que recebeu e a hora em `semaforo.json`; o teste de brinquedo diz se o semáforo veio antes dele. Classe do defeito: a rodada
pesada sem fila, ou o semáforo que barra a rodada. Variantes: forge-testes pede, forge-mutante pede, sob o envio não pede
(o pre-push já tem a vez), semáforo que falha ou passa do teto (a rodada segue) e pasta da máquina não gravável (pula).
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
AMBIENTE = sem_manutencao({**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
                           "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                           "GIT_COMMITTER_EMAIL": "t@t"})
# o caminho montado: o mapa de testes não lê este arquivo como dono do script (o alvo é só um arquivo qualquer do plano dirigido)
ALVO = "bin/forge-" + "sugerir"
SEMAFORO = "import json, os, pathlib, sys\npathlib.Path('semaforo.json').write_text(json.dumps(dict(argv=sys.argv[1:], cwd=os.getcwd())))\n{}\n"
LIB = "def limite(x):\n    if x > 10:\n        return 2\n    return 0\n"
TESTE = ("import unittest, pathlib\nimport lib\n\n\nclass T(unittest.TestCase):\n    def test_borda(self):\n"
         "        pathlib.Path('ordem').write_text('antes' if pathlib.Path('semaforo.json').exists() else 'depois')\n"
         "        self.assertEqual(lib.limite(11), 2)\n")
SPEC = {"pedido": "v1", "executor": "unittest", "mutantes": [
    {"id": "M1", "guarda": "limite", "arquivo": "lib.py", "de": "x > 10", "para": "x >= 100", "testes": ["tests.test_lib.T.test_borda"]}]}


class SemaforoDaRodada(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        base = Path(self._tmp.name)
        self.repo = base / "repo"
        (self.repo / "bin").mkdir(parents=True)
        (self.repo / "hooks").mkdir()
        (self.repo / "tests").mkdir()
        for nome in ("forge-testes", "forge-mutante", "forge_apoio_testes.py"):
            shutil.copy(RAIZ / "bin" / nome, self.repo / "bin" / nome)
        self.env = dict(AMBIENTE, HOME=str(base / "home"), FORGE_MAQUINA=str(base / "maquina"), XDG_RUNTIME_DIR=str(base))
        self.env.pop("FORGE_ENTRADA", None)
        (self.repo / ".gitignore").write_text("semaforo.json\nordem\n__pycache__/\n")
        self.escrever("hooks/pesado.py", SEMAFORO.format("sys.exit(0)"))
        self.escrever("lib.py", LIB)
        self.escrever("tests/test_lib.py", TESTE)
        self.escrever(ALVO, "x = 1\n")
        self.escrever("spec.json", json.dumps(SPEC))
        self.git("init", "-q", "-b", "melhoria/x")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "base")
        self.git("update-ref", "refs/remotes/origin/develop", "HEAD")

    def escrever(self, nome, texto):
        (self.repo / nome).write_text(texto)

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.repo, env=AMBIENTE, capture_output=True, text=True, check=True)

    def roda(self, *args, **env):
        for nome in ("semaforo.json", "ordem"):
            (self.repo / nome).unlink(missing_ok=True)
        return subprocess.run([sys.executable, "-I", *args], cwd=self.repo, env={**self.env, **env}, capture_output=True,
                              text=True, timeout=120)

    def rodar_testes(self, **env):
        self.escrever(ALVO, "x = 2\n")
        self.escrever("tests/test_sugerir.py", TESTE)
        return self.roda("bin/forge-testes", "--afetados", "--", ALVO, **env)

    def evento(self):
        arquivo = self.repo / "semaforo.json"
        return json.loads(arquivo.read_text()) if arquivo.exists() else None

    def test_forge_testes_pede_a_vez_antes_do_teste(self):
        r = self.rodar_testes()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual((self.repo / "ordem").read_text(), "antes", "a vez vem antes da rodada pesada")
        evento = self.evento()
        self.assertEqual(evento["argv"], ["--rodada"])
        self.assertEqual(Path(evento["cwd"]).resolve(), self.repo.resolve())

    def test_forge_mutante_pede_a_vez_antes_da_rodada(self):
        r = self.roda("bin/forge-mutante", "spec.json")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIsNotNone(self.evento(), "o mutante pede a vez ao semáforo")

    def test_sob_o_envio_nao_pede_de_novo(self):
        r = self.rodar_testes(FORGE_ENTRADA="push")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIsNone(self.evento(), "o pre-push já tem a vez")

    def test_semaforo_que_falha_nao_barra_a_rodada(self):
        self.escrever("hooks/pesado.py", SEMAFORO.format("sys.exit(3)"))
        r = self.rodar_testes()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual((self.repo / "ordem").read_text(), "antes")

    def test_semaforo_que_passa_do_teto_e_encerrado_e_a_rodada_segue(self):
        self.escrever("hooks/pesado.py", SEMAFORO.format("import time; time.sleep(60)"))
        inicio = time.monotonic()
        r = self.rodar_testes(FORGE_SEMAFORO_ESPERA_S="1")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("passou do teto", r.stderr)
        self.assertLess(time.monotonic() - inicio, 30, "o semáforo é encerrado, não esperado até o fim")

    def test_hook_ausente_ou_symlink_nao_barra_a_rodada(self):
        (self.repo / "hooks" / "pesado.py").unlink()
        self.assertEqual(self.rodar_testes().returncode, 0)
        (self.repo / "hooks" / "real.py").write_text(SEMAFORO.replace("{}", "sys.exit(0)"))
        (self.repo / "hooks" / "pesado.py").symlink_to("real.py")
        r = self.rodar_testes()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIsNone(self.evento(), "o symlink não roda")

    def test_forge_mutante_com_symlink_nao_roda_o_hook(self):
        (self.repo / "hooks" / "pesado.py").unlink()
        (self.repo / "hooks" / "real.py").write_text(SEMAFORO.replace("{}", "sys.exit(0)"))
        (self.repo / "hooks" / "pesado.py").symlink_to("real.py")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "symlink")
        r = self.roda("bin/forge-mutante", "spec.json")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIsNone(self.evento(), "o symlink não roda")

    def test_pasta_da_maquina_so_leitura_nao_pede_a_vez(self):
        """Pasta que existe mas não grava (o sandbox): sem evento. Carrega o hook de verdade, com o acesso negado."""
        sys.path.insert(0, str(RAIZ / "hooks"))
        self.addCleanup(sys.path.remove, str(RAIZ / "hooks"))
        import pesado
        with mock.patch.dict(os.environ, {"FORGE_MAQUINA": self._tmp.name}, clear=False), \
                mock.patch.object(pesado.os, "access", return_value=False):
            self.assertIsNone(pesado.evento_da_rodada("/x"))
        with mock.patch.dict(os.environ, {"FORGE_MAQUINA": self._tmp.name}, clear=False):
            self.assertIn("rodada-", pesado.evento_da_rodada("/x"))

    def vez_do_hook_de_verdade(self, **env):
        """O hook real com --rodada, numa maquina nova: devolve se a vez foi gravada em pesado.json."""
        maq = Path(self._tmp.name) / "maq-real"
        (self.repo / ".claude-plugin").mkdir(exist_ok=True)  # clone do Forge de brinquedo: o estado fica nele, não no real
        (self.repo / ".claude-plugin" / "plugin.json").write_text('{"name": "forge"}')
        r = subprocess.run([sys.executable, "-s", "-E", str(RAIZ / "hooks" / "pesado.py"), "--rodada"], cwd=self.repo, capture_output=True,
                           text=True, timeout=60, stdin=subprocess.DEVNULL,
                           env={**self.env, "FORGE_MAQUINA": str(maq), "CLAUDE_PROJECT_DIR": str(self.repo), **env})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return (maq / "pesado.json").exists()

    def test_o_hook_com_rodada_pega_a_vez(self):
        self.assertTrue(self.vez_do_hook_de_verdade(), "o controle: sem isto os dois testes abaixo não provam nada")

    def test_pasta_da_maquina_nao_gravavel_pula_sem_erro(self):
        (Path(self._tmp.name) / "maq-real").write_text("arquivo, não pasta")
        self.assertFalse(self.vez_do_hook_de_verdade(), "no sandbox a pasta da máquina não grava: sem vez e sem erro")

    def test_ancestral_segue_os_pais_do_proc(self):
        """O pid da sessão (trava do PreToolUse) é ancestral do --rodada: 50 (o hook) < 40 (a ferramenta) < 30 (a sessão)."""
        sys.path.insert(0, str(RAIZ / "hooks"))
        self.addCleanup(sys.path.remove, str(RAIZ / "hooks"))
        import pesado
        pais = {50: 40, 40: 30, 30: 1}

        def ler(caminho, **_):
            pid = int(caminho.parts[2])
            return f"{pid} (python) S {pais[pid]} 0 0"
        with mock.patch.object(pesado.os, "getpid", return_value=50), mock.patch.object(pesado.Path, "read_text", ler):
            self.assertTrue(pesado.e_ancestral(30))
            self.assertTrue(pesado.e_ancestral(40))
            self.assertFalse(pesado.e_ancestral(77), "pid fora da cadeia: outra sessão")

    @unittest.skipUnless(Path("/proc/self/stat").read_text().split(" ", 1)[0] == str(os.getpid()), "/proc de outro namespace (sandbox)")
    def test_rodada_sob_a_vez_da_sessao_que_a_lancou_nao_espera(self):
        """A1/S1: o PreToolUse pega a vez com o pid de W; o --rodada, filho de W, não espera por si mesmo."""
        maq = Path(self._tmp.name) / "maq-s1"
        (self.repo / ".claude-plugin").mkdir(exist_ok=True)
        (self.repo / ".claude-plugin" / "plugin.json").write_text('{"name": "forge"}')
        env = {**self.env, "FORGE_MAQUINA": str(maq), "CLAUDE_PROJECT_DIR": str(self.repo), "FORGE_PESADO_ESPERA_S": "8"}
        hook = str(RAIZ / "hooks" / "pesado.py")
        pre = json.dumps({"tool_name": "Bash", "hook_event_name": "PreToolUse", "tool_use_id": "t1", "cwd": str(self.repo),
                          "tool_input": {"command": "bin/forge-mutante x.json"}})
        # W: o pai que roda o PreToolUse e depois o --rodada num filho; o pid da trava é o de W (o pai do hook)
        script = (f"import subprocess, sys, time\n"
                  f"subprocess.run([sys.executable, '-s', '-E', {hook!r}], input={pre!r}, text=True, cwd={str(self.repo)!r})\n"
                  f"t = time.monotonic()\n"
                  f"filho = 'import subprocess, sys; subprocess.run([sys.executable, \"-s\", \"-E\", sys.argv[1], \"--rodada\"], stdin=subprocess.DEVNULL)'\n"
                  f"subprocess.run([sys.executable, '-c', filho, {hook!r}], cwd={str(self.repo)!r})  # a ferramenta: filha de W, pai do --rodada\n"
                  f"print(time.monotonic() - t)\n")
        r = subprocess.run([sys.executable, "-I", "-c", script], env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertLess(float(r.stdout.strip().splitlines()[-1]), 5, "esperou a própria vez: " + r.stderr)


if __name__ == "__main__":
    unittest.main()
