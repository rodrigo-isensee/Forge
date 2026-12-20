"""SEMAFORO-UNICO-PARA-QUALQUER-SUITE (E1.3011, PR-1; seção 4 de docs/kanban/desenho-semaforo-unico.md): a função única
`bin/forge_semaforo.esperar_a_vez` contra o hook real (`hooks/pesado.py --rodada`) com vários clientes ao mesmo tempo.

Cada cliente é um processo `python -I` que carrega o módulo pelo arquivo e pede a vez numa pasta de brinquedo (clone do
Forge, `.claude-plugin/plugin.json`); com "pega", grava `inicio`, dorme 1 s, grava `fim` e sai (a vez solta com a morte do
dono). C1 exclusão: nenhum par de intervalos se sobrepõe. C2 vivacidade: os 4 pegam a vez e o total fica abaixo do teto.
C3 e C4 (fila cheia sabida e mutante sob carga) entram com o PR-2. Ambiente montado do zero (AR-4). Pula com o motivo
quando o `/proc` é de outro namespace de pid (sandbox do Bash, ADR 0009) ou quando o hook sai SAIDA_SANDBOX.
"""
import importlib.util
import os
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_git_herdado  # noqa: E402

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


def proc_do_mesmo_namespace():
    try:
        return int(Path("/proc/self/stat").read_text(encoding="utf-8").split(" ", 1)[0]) == os.getpid()
    except (OSError, ValueError):
        return False


class SemaforoSobCarga(unittest.TestCase):
    def setUp(self):
        if not proc_do_mesmo_namespace():
            self.skipTest("o /proc é de outro namespace de pid (sandbox do Bash, ADR 0009): o dono da vez não se lê")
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

    def rodar(self):
        """Os clientes ao mesmo tempo: [(rc, estado, causa)] e o tempo total de relógio."""
        inicio = time.monotonic()
        filhos = [subprocess.Popen([sys.executable, "-I", "-c", CLIENTE, str(RAIZ), str(self.pasta), str(self.registro),
                                    f"c{i}"], cwd=self.pasta, env=self.env, stdin=subprocess.DEVNULL,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for i in range(CLIENTES)]
        saidas = [None] * CLIENTES

        def colher(i):  # cada filho colhido ao sair: o zumbi não colhido segue "vivo" para o hook e seguraria a vez
            out, err = filhos[i].communicate(timeout=120)
            estado, _, causa = out.strip().partition("|")
            saidas[i] = (filhos[i].returncode, estado, causa, err)
        colhedores = [threading.Thread(target=colher, args=(i,)) for i in range(CLIENTES)]
        for colhedor in colhedores:
            colhedor.start()
        for colhedor in colhedores:
            colhedor.join()
        total = time.monotonic() - inicio
        if any(causa == f"saiu {semaforo.SAIDA_SANDBOX}" for _, _, causa, _ in saidas):
            self.skipTest("o hook saiu SAIDA_SANDBOX: a pasta da máquina não grava (sandbox do Bash, ADR 0009)")
        return saidas, total

    def intervalos(self):
        marcas = {}
        for linha in self.registro.read_text().splitlines() if self.registro.exists() else []:
            nome, marca, hora = linha.split()
            marcas.setdefault(nome, {})[marca] = float(hora)
        return sorted((m["inicio"], m["fim"]) for m in marcas.values())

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


if __name__ == "__main__":
    unittest.main()
