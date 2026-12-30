"""SEMAFORO-UNICO-PARA-QUALQUER-SUITE (E1.3011, PR-1; seção 4 de docs/kanban/desenho-semaforo-unico.md): a função única
`bin/forge_semaforo.esperar_a_vez` contra o hook real (`hooks/pesado.py --rodada`) com vários clientes ao mesmo tempo.

Cada cliente é um processo `python -I` que carrega o módulo pelo arquivo e pede a vez numa pasta de brinquedo (clone do
Forge, `.claude-plugin/plugin.json`); com "pega", grava `inicio`, dorme 1 s, grava `fim` e sai (a vez solta com a morte do
dono). C1 exclusão: nenhum par de intervalos se sobrepõe. C2 vivacidade: os 4 pegam a vez e o total fica abaixo do teto.
C3 fila cheia sabida e C4 mutante sob carga (PR-2, E1.3299): com uma dona viva na vez, o `--rodada` vencido sai
SAIDA_SEM_VEZ e o `forge-mutante` mede a máquina e recusa. Ataques do PR-2: (b) e (c) o rc 4 é "sem_vez" no único
cliente; (d) é o C4; (e) o sandbox sai SAIDA_SANDBOX, não 4; (a) fica em `test_forge_semaforo`. Ambiente montado do zero (AR-4). Não pula: com o
`/proc` de outro namespace de pid (sandbox do Bash, ADR 0009) o hook lê o dono pelo `kill -0` (`pid_vivo`) e os filhos são
colhidos ao sair, e a pasta da máquina (FORGE_MAQUINA) é uma pasta temporária do teste, que grava; o SAIDA_SANDBOX ali é
defeito e reprova com a causa.
"""
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_git_herdado  # noqa: E402
from apoio_copia_forge_check import copiar_forge_check  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
_SPEC = importlib.util.spec_from_file_location("forge_semaforo_carga", RAIZ / "bin" / "forge_semaforo.py")
semaforo = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(semaforo)

CLIENTES = 4
SEGURA_S = 1.0
PASSO_S = 0.5  # o PASSO_S do laço de hooks/pesado.py
CLIENTE = ("import importlib.util, os, sys, time\n"
           "raiz, pasta, registro, nome = sys.argv[1:5]\n"
           "spec = importlib.util.spec_from_file_location('forge_semaforo', raiz + '/bin/forge_semaforo.py')\n"
           "m = importlib.util.module_from_spec(spec)\nspec.loader.exec_module(m)\n"
           "vez = m.esperar_a_vez(raiz, pasta)\nprint(vez.estado, vez.causa, sep='|')\n"
           "def grava(marca):\n"
           "    fd = os.open(registro, os.O_WRONLY | os.O_APPEND | os.O_CREAT)\n"
           "    os.write(fd, f'{nome} {marca} {time.time()!r}\\n'.encode())\n    os.close(fd)\n"
           "if vez.estado == 'pega':\n    grava('inicio')\n    time.sleep(%r)\n    grava('fim')\n") % SEGURA_S


class PastaDeBrinquedo(unittest.TestCase):
    """A pasta (clone de brinquedo), o ambiente do zero e os clientes; sem testes próprios."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        self.pasta, self.registro = base / "pasta", base / "registro"
        (self.pasta / ".claude-plugin").mkdir(parents=True)
        (self.pasta / ".claude-plugin" / "plugin.json").write_text('{"name": "forge"}')
        self.env = sem_git_herdado({k: os.environ[k] for k in ("PATH", "LANG", "LC_ALL", "TMPDIR") if k in os.environ},
                                   GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null", HOME=str(base / "home"),
                                   FORGE_MAQUINA=str(base / "maquina"), XDG_RUNTIME_DIR=str(base),
                                   CLAUDE_PROJECT_DIR=str(self.pasta), FORGE_PESADO_INTERVALO_S="0",
                                   FORGE_PESADO_ESPERA_S="20")
        subprocess.run(["git", "init", "-q", "-b", "melhoria/x"], cwd=self.pasta, env=self.env, check=True,
                       capture_output=True)

    def rodar(self, clientes=CLIENTES, **env):
        """Os clientes ao mesmo tempo: [(rc, estado, causa)] e o tempo total de relógio."""
        inicio = time.monotonic()
        filhos = [subprocess.Popen([sys.executable, "-I", "-c", CLIENTE, str(RAIZ), str(self.pasta), str(self.registro),
                                    f"c{i}"], cwd=self.pasta, env={**self.env, **env}, stdin=subprocess.DEVNULL,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for i in range(clientes)]
        saidas = [None] * clientes

        def colher(i):  # cada filho colhido ao sair: o zumbi não colhido segue "vivo" para o hook e seguraria a vez
            out, err = filhos[i].communicate(timeout=120)
            estado, _, causa = out.strip().partition("|")
            saidas[i] = (filhos[i].returncode, estado, causa, err)
        colhedores = [threading.Thread(target=colher, args=(i,)) for i in range(clientes)]
        for colhedor in colhedores:
            colhedor.start()
        for colhedor in colhedores:
            colhedor.join()
        total = time.monotonic() - inicio
        self.assertNotIn(f"saiu {semaforo.SAIDA_SANDBOX}", [causa for _, _, causa, _ in saidas],
                         f"o hook saiu SAIDA_SANDBOX com FORGE_MAQUINA numa pasta temporária do teste: {saidas}")
        return saidas, total

    def intervalos(self):
        marcas = {}
        for linha in self.registro.read_text().splitlines() if self.registro.exists() else []:
            nome, marca, hora = linha.split()
            marcas.setdefault(nome, {})[marca] = float(hora)
        return sorted((m["inicio"], m["fim"]) for m in marcas.values())

class SemaforoSobCarga(PastaDeBrinquedo):
    def test_exclusao_nenhuma_rodada_fora_da_vez(self):
        saidas, _ = self.rodar()
        self.assertTrue(all(rc == 0 for rc, *_ in saidas), saidas)
        intervalos = self.intervalos()
        self.assertGreaterEqual(len(intervalos), 2, f"controle: sem duas rodadas não há o que sobrepor ({saidas})")
        for (_, fim), (inicio, _) in zip(intervalos, intervalos[1:]):
            self.assertLessEqual(fim, inicio, f"duas rodadas com a vez ao mesmo tempo: {intervalos}")

    def test_vivacidade_todos_pegam_a_vez_dentro_do_teto(self):
        saidas, total = self.rodar()
        self.assertEqual([estado for _, estado, _, _ in saidas], ["pega"] * CLIENTES, saidas)
        self.assertEqual(len(self.intervalos()), CLIENTES)
        teto = CLIENTES * (SEGURA_S + PASSO_S) + 5
        self.assertLess(total, teto, f"cliente parado na fila com a vez livre: {total:.1f} s, teto {teto} s")


DONA = ("import importlib.util, sys, time\n"
        "spec = importlib.util.spec_from_file_location('forge_semaforo', sys.argv[1] + '/bin/forge_semaforo.py')\n"
        "m = importlib.util.module_from_spec(spec)\nspec.loader.exec_module(m)\n"
        "print(m.esperar_a_vez(sys.argv[1], sys.argv[2]).estado, flush=True)\ntime.sleep(120)\n")
LIB = "def limite(x):\n    if x > 10:\n        return 2\n    return 0\n"
TESTE = ("import unittest, pathlib\nimport lib\n\n\nclass T(unittest.TestCase):\n    def test_borda(self):\n"
         "        pathlib.Path('ordem').write_text('rodou')\n        self.assertEqual(lib.limite(11), 2)\n")
SPEC = {"pedido": "v1", "executor": "unittest", "mutantes": [
    {"id": "M1", "guarda": "limite", "arquivo": "lib.py", "de": "x > 10", "para": "x >= 100", "testes": ["tests.test_lib.T.test_borda"]}]}


class FilaCheiaSabida(PastaDeBrinquedo):
    """PR-2 (E1.3299): uma dona viva segura a vez na pasta; quem pede pelo `--rodada` com o prazo curto sabe que ficou sem
    ela (SAIDA_SEM_VEZ). Classe do defeito: o hook vencido sai 0, o mesmo código de "vez pega", e a rodada corre sem a vez."""

    def setUp(self):
        super().setUp()
        self.dona = subprocess.Popen([sys.executable, "-I", "-c", DONA, str(RAIZ), str(self.pasta)], cwd=self.pasta,
                                     env=self.env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL, text=True)
        self.addCleanup(self.dona.wait)
        self.addCleanup(self.dona.kill)
        self.assertEqual(self.dona.stdout.readline().strip(), "pega", "controle: sem a dona na vez não há fila cheia")

    def test_fila_cheia_rodada_vencida_sai_sem_vez(self):
        """C3 e ataques (b) e (c): o rc 4 chega ao cliente como "sem_vez", com a causa; nenhum começa a rodada."""
        saidas, _ = self.rodar(clientes=3, FORGE_PESADO_ESPERA_S="1")
        self.assertEqual([(estado, causa) for _, estado, causa, _ in saidas],
                         [("sem_vez", f"saiu {semaforo.SAIDA_SEM_VEZ}")] * 3, saidas)
        self.assertEqual(self.intervalos(), [], "rodada começada sem a vez")
        self.assertTrue(all("sem a vez" in err for *_, err in saidas), f"o aviso R-TETO no stderr: {saidas}")

    def test_fila_cheia_mutante_acima_do_teto_recusa(self):
        """C4 e ataque (d): o `forge-mutante` de verdade, sem a vez e com a carga acima do teto, recusa e não começa."""
        for nome in ("forge-mutante", "forge_apoio_testes.py", "forge_semaforo.py"):
            (self.pasta / "bin").mkdir(exist_ok=True)
            shutil.copy(RAIZ / "bin" / nome, self.pasta / "bin" / nome)
        copiar_forge_check(self.pasta / "bin")
        (self.pasta / "hooks").symlink_to(RAIZ / "hooks", target_is_directory=True)
        (self.pasta / "tests").mkdir()
        (self.pasta / ".gitignore").write_text("__pycache__/\nordem\n.forge/\nhooks\n")
        (self.pasta / "lib.py").write_text(LIB)
        (self.pasta / "tests" / "test_lib.py").write_text(TESTE)
        (self.pasta / "spec.json").write_text(json.dumps(SPEC))
        autor = dict(GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
        for args in (["add", "-A"], ["commit", "-q", "-m", "base"]):
            subprocess.run(["git", *args], cwd=self.pasta, env={**self.env, **autor}, check=True, capture_output=True)
        proc = self.pasta.parent / "proc"
        proc.mkdir()
        (proc / "loadavg").write_text("40.0 40.0 40.0 1/100 1\n")
        (proc / "meminfo").write_text(f"MemTotal: {64 * 1024 * 1024} kB\nMemAvailable: {32 * 1024 * 1024} kB\n")
        r = subprocess.run([sys.executable, "-I", "bin/forge-mutante", "spec.json"], cwd=self.pasta, timeout=120,
                           env={**self.env, "FORGE_PESADO_ESPERA_S": "1", "FORGE_PROC": str(proc), "FORGE_NPROC": "4"},
                           stdin=subprocess.DEVNULL, capture_output=True, text=True)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("Nada foi executado", r.stderr)
        self.assertIn(f"saiu {semaforo.SAIDA_SEM_VEZ}", r.stderr)
        self.assertNotIn("M1", r.stdout, "a rodada não começa")
        self.assertFalse((self.pasta / "ordem").exists(), "o teste da spec rodou")


class ContratoDaRodada(unittest.TestCase):
    def test_sandbox_sai_saida_sandbox_e_nao_sem_vez(self):
        """Ataque (e): a pasta da máquina que não grava (o sandbox) sai SAIDA_SANDBOX, nunca SAIDA_SEM_VEZ."""
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "arquivo").write_text("")
            env = {k: v for k, v in os.environ.items() if k in ("PATH", "LANG", "LC_ALL", "TMPDIR")}
            env.update(HOME=str(Path(tmp) / "home"), XDG_RUNTIME_DIR=tmp, FORGE_MAQUINA=str(Path(tmp) / "arquivo" / "maq"))
            r = subprocess.run([sys.executable, "-s", "-E", str(RAIZ / "hooks" / "pesado.py"), "--rodada"], cwd=tmp,
                               env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, semaforo.SAIDA_SANDBOX, r.stderr)
        self.assertIn("semáforo indisponível no sandbox", r.stderr)

    def test_so_o_modulo_chama_o_rodada(self):
        """Ataque (c): nenhum cliente lê o rc do `--rodada` por conta própria (e trataria 4 como 0); todos passam pelo
        módulo, que só dá "pega" com SAIDA_VEZ."""
        chamada = re.compile(r'"--rodada"\]|pesado\.py.*--rodada|--rodada.*pesado')  # o argv da chamada ao hook
        chamam = {str(f.relative_to(RAIZ)) for pasta in ("bin", ".githooks", "scripts") for f in (RAIZ / pasta).rglob("*")
                  if f.is_file() and "__pycache__" not in f.parts and chamada.search(f.read_text(errors="ignore"))}
        self.assertEqual(chamam, {"bin/forge_semaforo.py"})
        clientes = [n for n in ("forge-mutante", "forge-testes") if "forge_semaforo.py" in (RAIZ / "bin" / n).read_text()]
        self.assertEqual(len(clientes), 2, "os dois clientes da rodada carregam o módulo")


if __name__ == "__main__":
    unittest.main()
