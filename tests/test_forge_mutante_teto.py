"""E1.358 (v049, PR 1 do desenho do semáforo, opção C): sem a vez do semáforo (`hooks/pesado.py --rodada` com rc 3 no
sandbox, prazo vencido ou erro), o `bin/forge-mutante` mede a máquina e recusa começar acima do teto do hook `pesado`
(load1/nproc >= CARGA_MAXIMA ou memória disponível abaixo de max(PISO_GB_PADRAO, FOLGA_GB)); com folga, segue com aviso.

Cada teste roda a ferramenta de verdade num repositório descartável com os hooks reais (pasta ligada à do Forge) e o
`--rodada` de verdade, que sai 3 porque a pasta da máquina não grava (FORGE_MAQUINA sob um arquivo, o sandbox). A carga
vem de um /proc simulado (FORGE_PROC, FORGE_NPROC): nada de carga real. A rodada que começa mostra o mutante M1 na saída:
a recusa é rc 2 sem ele. Classe do defeito: o rc 3 ignorado e a rodada que começa sem a vez e sem medir.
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
LIB = "def limite(x):\n    if x > 10:\n        return 2\n    return 0\n"
TESTE = ("import unittest\nimport lib\n\n\nclass T(unittest.TestCase):\n    def test_borda(self):\n"
         "        self.assertEqual(lib.limite(11), 2)\n")
SPEC = {"pedido": "v1", "executor": "unittest", "mutantes": [
    {"id": "M1", "guarda": "limite", "arquivo": "lib.py", "de": "x > 10", "para": "x >= 100", "testes": ["tests.test_lib.T.test_borda"]}]}
GB_KB = 1024 * 1024


class TetoSemAVez(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        base = Path(self._tmp.name)
        self.repo = base / "repo"
        (self.repo / "bin").mkdir(parents=True)
        (self.repo / "tests").mkdir()
        for nome in ("forge-mutante", "forge_apoio_testes.py"):
            shutil.copy(RAIZ / "bin" / nome, self.repo / "bin" / nome)
        (self.repo / "hooks").symlink_to(RAIZ / "hooks", target_is_directory=True)
        (base / "arquivo").write_text("")
        self.proc = base / "proc"
        self.proc.mkdir()
        self.env = {k: v for k, v in AMBIENTE.items() if k not in ("FORGE_ENTRADA", "FORGE_CGROUP", "FORGE_SEMAFORO_ESPERA_S")}
        self.env.update(HOME=str(base / "home"), XDG_RUNTIME_DIR=str(base), FORGE_MAQUINA=str(base / "arquivo" / "maquina"),
                        FORGE_PROC=str(self.proc), FORGE_NPROC="4")
        (self.repo / ".gitignore").write_text("__pycache__/\n")
        (self.repo / "lib.py").write_text(LIB)
        (self.repo / "tests" / "test_lib.py").write_text(TESTE)
        (self.repo / "spec.json").write_text(json.dumps(SPEC))
        self.git("init", "-q", "-b", "melhoria/x")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "base")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.repo, env=AMBIENTE, capture_output=True, text=True, check=True)

    def maquina(self, load1, gb_livres):
        (self.proc / "loadavg").write_text(f"{load1} {load1} {load1} 1/100 1\n")
        (self.proc / "meminfo").write_text(f"MemTotal: {64 * GB_KB} kB\nMemAvailable: {int(gb_livres * GB_KB)} kB\n")

    def roda(self, **env):
        return subprocess.run([sys.executable, "-I", "bin/forge-mutante", "spec.json"], cwd=self.repo,
                              env={**self.env, **env}, capture_output=True, text=True, timeout=120)

    def recusou(self, r):
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("acima do teto", r.stderr)
        self.assertIn("tente de novo", r.stderr)
        self.assertNotIn("M1", r.stdout, "a rodada não começa")

    def test_rc3_e_carga_alta_recusa(self):
        self.maquina(load1=40.0, gb_livres=32)
        r = self.roda()
        self.recusou(r)
        self.assertIn("saiu 3", r.stderr)

    def test_rc3_e_pouca_memoria_recusa(self):
        self.maquina(load1=0.0, gb_livres=1)
        self.recusou(self.roda())

    def test_semaforo_com_erro_mede_e_recusa(self):
        self.maquina(load1=40.0, gb_livres=32)
        r = self.roda(FORGE_SEMAFORO_ESPERA_S="nao-e-numero")
        self.recusou(r)
        self.assertIn("passou do prazo ou falhou", r.stderr)

    def test_rc3_com_folga_segue_com_aviso(self):
        self.maquina(load1=1.0, gb_livres=32)
        r = self.roda()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("tem folga", r.stderr)
        self.assertIn("M1", r.stdout, "com folga, a rodada segue")

    def test_sem_medida_segue_com_aviso(self):
        """Sem load ou sem memória no /proc simulado: a medida falta e a rodada segue com o aviso, sem quebrar."""
        self.maquina(load1=40.0, gb_livres=1)
        for falta in ("loadavg", "meminfo"):
            with self.subTest(falta=falta):
                guardado = (self.proc / falta).read_text()
                (self.proc / falta).unlink()
                r = self.roda()
                (self.proc / falta).write_text(guardado)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertIn("sem medida da máquina", r.stderr)
                self.assertIn("M1", r.stdout)

if __name__ == "__main__":
    unittest.main()
