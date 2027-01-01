"""`bin/forge-mutante` (MUTANTE-ESCAPE-SEM-REGISTRO, v052 E900.1505): a rodada com FORGE_PROC, FORGE_CGROUP ou FORGE_NPROC no
ambiente, que trocam a medida de memória ou de carga, diz o nome da variável na saída e no log de prova; sem elas, nada
muda, e nenhuma passa a ser recusada.

A ferramenta roda de verdade num repositório descartável. A medida é sempre simulada em pastas temporárias, e o registro da
máquina (FORGE_MAQUINA) é privado: nada daqui passa por cima da fila de carga real. O ambiente vem de lista positiva."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_git_herdado  # noqa: E402

COBRE = ("bin/forge-mutante", "bin/forge_apoio_testes.py", "bin/forge_semaforo.py", "hooks/pesado.py", "hooks/agentes.py",
         "tests/ambiente_git.py")

FERRAMENTA = Path(__file__).resolve().parent.parent / "bin" / "forge-mutante"
AVISO = "forge-mutante: medida trocada por variável de escape: "
LIB = "def limite(x):\n    if x > 10:\n        return 2\n    return 0\n"
TESTE = ("import unittest\nimport lib\n\n\nclass T(unittest.TestCase):\n    def test_borda(self):\n"
         "        self.assertEqual(lib.limite(11), 2)\n")
SPEC = {"pedido": "x", "executor": "unittest", "mutantes": [
    {"id": "M1", "guarda": "limite", "arquivo": "lib.py", "de": "x > 10", "para": "x >= 100",
     "testes": ["tests.test_lib.T.test_borda"]}]}
GB_KB = 1024 * 1024


class EscapeRegistrado(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.base = Path(pasta.name).resolve()
        self.repo, self.tmp, self.proc, self.cgroup = (self.base / n for n in ("repo", "tmp", "proc", "cgroup"))
        for criada in (self.repo / "tests", self.tmp, self.proc, self.cgroup, self.base / "casa"):
            criada.mkdir(parents=True)
        self.maquina(load1=0.0)
        (self.cgroup / "memory.max").write_text(f"{32 * 1024 ** 3}\n", encoding="utf-8")
        (self.cgroup / "memory.stat").write_text(f"anon {1024 ** 3}\nkernel 0\n", encoding="utf-8")
        self.valores = {"FORGE_PROC": str(self.proc), "FORGE_CGROUP": str(self.cgroup), "FORGE_NPROC": "4"}
        herdado = {k: os.environ[k] for k in ("PATH", "LANG", "LC_ALL") if k in os.environ}
        self.env = sem_git_herdado(herdado, GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null", GIT_AUTHOR_NAME="t",
                                   GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t",
                                   HOME=str(self.base / "casa"), TMPDIR=str(self.tmp), XDG_RUNTIME_DIR=str(self.base),
                                   FORGE_MAQUINA=str(self.base / "maquina"))
        (self.repo / ".gitignore").write_text("__pycache__/\n.forge/\n", encoding="utf-8")
        (self.repo / "lib.py").write_text(LIB, encoding="utf-8")
        (self.repo / "tests" / "test_lib.py").write_text(TESTE, encoding="utf-8")
        (self.repo / "spec.json").write_text(json.dumps(SPEC), encoding="utf-8")
        for args in (("init", "-q", "-b", "melhoria/x"), ("add", "-A"), ("commit", "-q", "-m", "base")):
            subprocess.run(["git", *args], cwd=self.repo, env=self.env, capture_output=True, text=True, check=True)

    def maquina(self, load1):
        (self.proc / "loadavg").write_text(f"{load1} {load1} {load1} 1/100 1\n", encoding="utf-8")
        (self.proc / "meminfo").write_text(f"MemTotal: {64 * GB_KB} kB\nMemAvailable: {32 * GB_KB} kB\n", encoding="utf-8")

    def rodar(self, *args, **env):
        return subprocess.run([sys.executable, "-I", str(FERRAMENTA), "spec.json", *args], cwd=self.repo,
                              env={**self.env, **env}, capture_output=True, text=True, timeout=120)

    def avisos(self, texto):
        return [linha for linha in texto.splitlines() if "escape" in linha]

    def test_cada_variavel_sai_pelo_nome_na_saida_e_no_log_e_a_rodada_segue(self):
        for nome, valor in self.valores.items():
            with self.subTest(nome):
                r = self.rodar("--log", **{nome: valor})
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertIn("M1 · morreu · lib.py:2", r.stdout)
                self.assertEqual(self.avisos(r.stdout), [AVISO + nome])
                log = (self.tmp / "forge-mutantes-melhoria-x.log").read_text(encoding="utf-8")
                self.assertEqual(self.avisos(log), [AVISO + nome])
                self.assertTrue(log.startswith("head=") and log.endswith("\nrc=0\n"), log)

    def test_as_tres_juntas_saem_numa_linha_so_sem_os_valores(self):
        r = self.rodar(**self.valores)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.avisos(r.stdout), [AVISO + "FORGE_PROC, FORGE_CGROUP, FORGE_NPROC"])
        self.assertNotIn(str(self.base), r.stdout)

    def test_sem_variavel_ou_com_ela_vazia_nada_muda(self):
        for env in ({}, dict.fromkeys(self.valores, "")):
            with self.subTest(env=env):
                r = self.rodar("--log", **env)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertTrue(r.stdout.startswith("forge-mutante: pedido=x "), r.stdout)
                log = (self.tmp / "forge-mutantes-melhoria-x.log").read_text(encoding="utf-8")
                self.assertEqual(self.avisos(r.stdout + log), [])

    def test_a_rodada_recusada_pelo_teto_tambem_diz(self):
        self.maquina(load1=40.0)
        (self.base / "arquivo").write_text("", encoding="utf-8")  # a pasta da máquina não grava: sem a vez, mede
        r = self.rodar(FORGE_PROC=str(self.proc), FORGE_NPROC="4", FORGE_MAQUINA=str(self.base / "arquivo" / "maquina"))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("acima do teto", r.stderr)
        self.assertEqual(r.stdout, AVISO + "FORGE_PROC, FORGE_NPROC\n")


if __name__ == "__main__":
    unittest.main()
