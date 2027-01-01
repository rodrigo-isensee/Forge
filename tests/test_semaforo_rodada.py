"""O7-SEMAFORO-PESADO (E14.1425): a rodada pesada de agente e de portão (`bin/forge-testes` dirigido e `bin/forge-mutante`) pede
a vez ao semáforo do hook `pesado` antes de rodar, espera e nunca falha. Resto do envio, que já pede (`test_pre_push_semaforo`).

Cada teste roda a ferramenta de verdade, de `plugin/`, num repositório descartável à parte, `projeto/`, com um `hooks/pesado.py`
de brinquedo no plugin que grava o evento que recebeu e o cwd em `semaforo.json`; o teste de brinquedo diz se o semáforo do
forge-testes veio antes dele. As duas pastas não se confundem: a vez nasce na certa e só nela. Classe do defeito: a rodada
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
from ambiente_git import sem_git_herdado  # noqa: E402
from apoio_copia_forge_check import copiar_forge_check  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
AMBIENTE = sem_git_herdado({k: os.environ[k] for k in ("PATH", "LANG", "LC_ALL", "TMPDIR") if k in os.environ},
                           GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null", GIT_AUTHOR_NAME="t",
                           GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
# o caminho montado: o mapa de testes não lê este arquivo como dono do script (o alvo é só um arquivo qualquer do plano dirigido)
ALVO = "bin/forge-" + "sugerir"
SEMAFORO = "import json, os, pathlib, sys\npathlib.Path('semaforo.json').write_text(json.dumps(dict(argv=sys.argv[1:], cwd=os.getcwd())))\n{}\n"
LIB = "def limite(x):\n    if x > 10:\n        return 2\n    return 0\n"
TESTE = ("import unittest, pathlib\nimport lib\n\n\nclass T(unittest.TestCase):\n    def test_borda(self):\n"
         "        pathlib.Path('ordem').write_text('antes' if pathlib.Path('../plugin/semaforo.json').exists() else 'depois')\n"
         "        self.assertEqual(lib.limite(11), 2)\n")
SPEC = {"pedido": "v1", "executor": "unittest", "mutantes": [
    {"id": "M1", "guarda": "limite", "arquivo": "lib.py", "de": "x > 10", "para": "x >= 100", "testes": ["tests.test_lib.T.test_borda"]}]}


class SemaforoDaRodada(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        base = Path(self._tmp.name)
        self.plugin, self.repo = base / "plugin", base / "projeto"
        for pasta in (self.plugin / "bin", self.plugin / "hooks", self.repo / "bin", self.repo / "tests"):
            pasta.mkdir(parents=True)
        for nome in ("forge-testes", "forge-mutante", "forge_apoio_testes.py", "forge_semaforo.py"):
            shutil.copy(RAIZ / "bin" / nome, self.plugin / "bin" / nome)
        copiar_forge_check(self.plugin / "bin")
        self.env = dict(AMBIENTE, HOME=str(base / "home"), FORGE_MAQUINA=str(base / "maquina"), XDG_RUNTIME_DIR=str(base))
        self.env.pop("FORGE_ENTRADA", None)
        (self.repo / ".gitignore").write_text("semaforo.json\nordem\n__pycache__/\n")
        self.hook("sys.exit(0)")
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

    def hook(self, fim):
        (self.plugin / "hooks" / "pesado.py").write_text(SEMAFORO.format(fim))

    def hook_por_symlink(self):
        (self.plugin / "hooks" / "pesado.py").unlink(missing_ok=True)
        (self.plugin / "hooks" / "real.py").write_text(SEMAFORO.replace("{}", "sys.exit(0)"))
        (self.plugin / "hooks" / "pesado.py").symlink_to("real.py")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.repo, env=AMBIENTE, capture_output=True, text=True, check=True)

    def roda(self, ferramenta, *args, **env):
        for arquivo in (self.plugin / "semaforo.json", self.repo / "semaforo.json", self.repo / "ordem"):
            arquivo.unlink(missing_ok=True)
        return subprocess.run([sys.executable, "-I", str(self.plugin / "bin" / ferramenta), *args], cwd=self.repo,
                              env={**self.env, **env}, capture_output=True, text=True, timeout=120)

    def rodar_testes(self, **env):
        self.escrever(ALVO, "x = 2\n")
        self.escrever("tests/test_sugerir.py", TESTE)
        return self.roda("forge-testes", "--afetados", "--", ALVO, **env)

    def eventos(self):
        """O evento gravado em cada pasta, pelo cwd do hook: {"plugin": ..., "projeto": ...}, só as que têm."""
        return {pasta.name: ler_ou_nada(pasta / "semaforo.json") for pasta in (self.plugin, self.repo)
                if (pasta / "semaforo.json").exists()}

    def confere_vez_em(self, pasta):
        eventos = self.eventos()
        self.assertEqual(list(eventos), [pasta.name], "a vez nasce só na pasta certa")
        self.assertEqual(eventos[pasta.name]["argv"], ["--rodada"])
        self.assertEqual(Path(eventos[pasta.name]["cwd"]).resolve(), pasta.resolve())

    def test_forge_testes_pede_a_vez_antes_do_teste(self):
        r = self.rodar_testes()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual((self.repo / "ordem").read_text(), "antes", "a vez vem antes da rodada pesada")
        self.confere_vez_em(self.plugin)  # contrato de hoje do `pedir_a_vez` do forge-testes: o cwd no clone da ferramenta

    def test_forge_mutante_pede_a_vez_antes_da_rodada(self):
        r = self.roda("forge-mutante", "spec.json")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.confere_vez_em(self.repo)  # E1.1490: o cwd no repositório da rodada, não no do plugin

    def test_sob_o_envio_nao_pede_de_novo(self):
        r = self.rodar_testes(FORGE_ENTRADA="push")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.eventos(), {}, "o pre-push já tem a vez")

    def test_semaforo_que_falha_nao_barra_a_rodada(self):
        self.hook("sys.exit(3)")
        r = self.rodar_testes()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual((self.repo / "ordem").read_text(), "antes")

    def test_semaforo_que_passa_do_teto_e_encerrado_e_a_rodada_segue(self):
        self.hook("import time; time.sleep(60)")
        inicio = time.monotonic()
        r = self.rodar_testes(FORGE_SEMAFORO_ESPERA_S="1")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("passou do teto", r.stderr)
        self.assertLess(time.monotonic() - inicio, 30, "o semáforo é encerrado, não esperado até o fim")

    def test_hook_ausente_ou_symlink_nao_barra_a_rodada(self):
        (self.plugin / "hooks" / "pesado.py").unlink()
        self.assertEqual(self.rodar_testes().returncode, 0)
        self.hook_por_symlink()
        r = self.rodar_testes()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.eventos(), {}, "o symlink não roda")

    def test_forge_mutante_com_symlink_nao_roda_o_hook(self):
        self.hook_por_symlink()
        r = self.roda("forge-mutante", "spec.json")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.eventos(), {}, "o symlink não roda")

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

    def vez_do_hook_de_verdade(self, rc=0, **env):
        """O hook real com --rodada, numa maquina nova: devolve se a vez foi gravada em pesado.json."""
        maq = Path(self._tmp.name) / "maq-real"
        (self.repo / ".claude-plugin").mkdir(exist_ok=True)  # clone do Forge de brinquedo: o estado fica nele, não no real
        (self.repo / ".claude-plugin" / "plugin.json").write_text('{"name": "forge"}')
        r = subprocess.run([sys.executable, "-s", "-E", str(RAIZ / "hooks" / "pesado.py"), "--rodada"], cwd=self.repo, capture_output=True,
                           text=True, timeout=60, stdin=subprocess.DEVNULL,
                           env={**self.env, "FORGE_MAQUINA": str(maq), "CLAUDE_PROJECT_DIR": str(self.repo), **env})
        self.assertEqual(r.returncode, rc, r.stdout + r.stderr)
        self.stderr = r.stderr
        return (maq / "pesado.json").exists()

    def test_o_hook_com_rodada_pega_a_vez(self):
        self.assertTrue(self.vez_do_hook_de_verdade(), "o controle: sem isto os dois testes abaixo não provam nada")

    def test_pasta_da_maquina_nao_gravavel_pula_sem_erro(self):
        (Path(self._tmp.name) / "maq-real").write_text("arquivo, não pasta")
        self.assertFalse(self.vez_do_hook_de_verdade(rc=3), "no sandbox a pasta da máquina não grava: sem vez")
        self.assertIn("semáforo indisponível no sandbox", self.stderr)  # E14.1511 C3: rc 3 e a causa, não 0 mudo

    def test_ancestral_segue_os_pais_do_proc(self):
        """O pid da sessão (trava do PreToolUse) é ancestral do --rodada: 50 (o hook) < 40 (a ferramenta) < 30 (a sessão)."""
        sys.path.insert(0, str(RAIZ / "hooks"))
        self.addCleanup(sys.path.remove, str(RAIZ / "hooks"))
        import pesado
        pais = {50: 40, 40: 30, 30: 1, 1: 0}

        def ler(caminho, **_):
            pid = int(caminho.parts[2])
            return f"{pid} (python) S {pais[pid]} 0 0"
        with mock.patch.object(pesado.os, "getpid", return_value=50), mock.patch.object(pesado.Path, "read_text", ler):
            self.assertTrue(pesado.e_ancestral(30))
            self.assertTrue(pesado.e_ancestral(40))
            self.assertFalse(pesado.e_ancestral(77), "pid fora da cadeia: outra sessão")
            self.assertFalse(pesado.e_ancestral(0), "a cadeia acaba no init (pid 1), sem seguir além")

    def test_rodada_sob_a_vez_da_sessao_que_a_lancou_nao_espera(self):
        """A1/S1: o PreToolUse pega a vez com o pid de W; o --rodada, filho de W, não espera por si mesmo. A cadeia de pais e a
        vida do pid vêm injetadas (o /proc do sandbox é de outro namespace); sem o pai na cadeia, o --rodada espera a vez.
        E1.3495: o uso vai em cada evento, não por troca de texto no JSON: a troca de `t1` mudava também o `cwd` quando o nome
        sorteado da pasta temporária o continha, e o --rodada saía na hora, sem projeto. A pasta `t1` fixa essa condição."""
        repo = Path(self._tmp.name) / "t1" / "repo"
        repo.parent.mkdir()
        self.repo.rename(repo)
        maq = Path(self._tmp.name) / "maq-s1"
        (repo / ".claude-plugin").mkdir(exist_ok=True)
        (repo / ".claude-plugin" / "plugin.json").write_text('{"name": "forge"}')
        env = {**self.env, "FORGE_MAQUINA": str(maq), "CLAUDE_PROJECT_DIR": str(repo), "FORGE_PESADO_ESPERA_S": "4"}
        script = ("import io, sys, time\nsys.path.insert(0, %r)\nimport pesado\n"
                  "pesado.pid_da_sessao = lambda: 4242 if sys.argv[1] == 'pre' else 5151\npesado.pid_vivo = lambda *a: True\n"
                  "pesado.RODADA = sys.argv[1] == 'rodada'\npesado.e_ancestral = lambda pid: pid == 4242 and sys.argv[2] == 'filho'\n"
                  "sys.stdin = io.StringIO(sys.argv[3])\nt = time.monotonic()\n"
                  "try:\n    pesado.executar('pesado', pesado.principal, clone_do_forge=True)\nexcept SystemExit:\n    pass\n"
                  "print(time.monotonic() - t)\n") % str(RAIZ / "hooks")

        def passo(modo, quem):
            evento = json.dumps({"tool_name": "Bash", "hook_event_name": "PreToolUse", "cwd": str(repo),
                                 "tool_use_id": "t1" if modo == "pre" else "rodada-1",
                                 "tool_input": {"command": "bin/forge-mutante x.json"}})
            r = subprocess.run([sys.executable, "-I", "-c", script, modo, quem, evento], env=env, cwd=repo, capture_output=True,
                               text=True, timeout=60)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            return float(r.stdout.strip().splitlines()[-1])

        def dono_da_vez():
            vez = ler_ou_nada(repo / ".forge" / "run" / "pesado.json") or {}
            return vez.get("pid"), vez.get("tool_use_id")
        passo("pre", "filho")  # W pega a vez com o pid 4242
        self.assertEqual(dono_da_vez(), (4242, "t1"), "o `pre` não pegou a vez: sem ela, os tempos abaixo não medem nada")
        self.assertLess(passo("rodada", "filho"), 3, "esperou a própria vez")
        self.assertEqual(dono_da_vez(), (4242, "t1"), "a vez segue de W")
        self.assertGreaterEqual(passo("rodada", "outro"), 3, "o controle: de outra sessão, a vez se espera")


class SemaforoNoProjeto(unittest.TestCase):
    """E1.1286 (SEMAFORO-FORA-DO-CLONE-DO-FORGE, PR-1): o hook real com cwd num projeto do Forge (`.forge/versao`, sem
    `plugin.json`), cujos `pesados` não listam o comando sintético da rodada. Classe do defeito: o filtro por `pesados`
    descarta a rodada declarada e ela sai 0 sem pegar a vez. Variantes: com `--rodada` pega; o PreToolUse comum não."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        base = Path(self._tmp.name)
        self.projeto, self.maq = base / "projeto", base / "maq"
        (self.projeto / ".forge").mkdir(parents=True)
        (self.projeto / ".forge" / "versao").write_text("0.0.0\n")
        (self.projeto / ".forge" / "config.json").write_text(json.dumps({"pesados": ["npm test"]}))
        subprocess.run(["git", "init", "-q", "-b", "main"], cwd=self.projeto, env=AMBIENTE, capture_output=True, check=True)
        self.env = dict(AMBIENTE, HOME=str(base / "home"), FORGE_MAQUINA=str(self.maq), XDG_RUNTIME_DIR=str(base),
                        CLAUDE_PROJECT_DIR=str(self.projeto))
        self.env.pop("FORGE_ENTRADA", None)

    def hook(self, *args, entrada=""):
        r = subprocess.run([sys.executable, "-s", "-E", str(RAIZ / "hooks" / "pesado.py"), *args], cwd=self.projeto, input=entrada,
                           capture_output=True, text=True, timeout=60, env=self.env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def vez_no_projeto(self):
        return ler_ou_nada(self.projeto / ".forge" / "run" / "pesado.json")

    def test_rodada_num_projeto_pega_a_vez(self):
        self.hook("--rodada")
        self.assertIsInstance(self.vez_no_projeto(), dict, "a rodada declarada pega a vez no projeto")
        vezes = ler_ou_nada(self.maq / "pesado.json") or {}
        chave = str((self.projeto / ".forge" / "run").resolve())
        self.assertIn(chave, {str(Path(c).resolve()) for c in vezes}, "a vez do projeto aparece na máquina")

    def test_pretooluse_comum_no_projeto_nao_pega_a_vez(self):
        """A5: sem `--rodada`, o PreToolUse segue filtrado pelos `pesados` do projeto; `ls` não pega a vez."""
        evento = json.dumps({"tool_name": "Bash", "hook_event_name": "PreToolUse", "tool_use_id": "t1", "cwd": str(self.projeto),
                             "tool_input": {"command": "ls"}})
        self.hook(entrada=evento)
        self.assertIsNone(self.vez_no_projeto(), "comando leve no projeto não pega a vez")
        self.assertFalse((self.maq / "pesado.json").exists(), "nem marca a máquina")


def ler_ou_nada(arquivo):
    return json.loads(arquivo.read_text()) if arquivo.exists() else None


if __name__ == "__main__":
    unittest.main()
