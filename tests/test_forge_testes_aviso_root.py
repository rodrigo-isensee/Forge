"""SIMPLIFICA-CI (v052 E900.586): a rodada local do `bin/forge-testes` como root avisa que a falha de permissão não aparece
aqui (o root lê e grava apesar do modo do arquivo); o CI roda sem root. Só aviso, no stderr: o plano (stdout, que o
pre-push e o forge-mutante leem) e o código de saída são os mesmos. Os modos --texto, --versoes e --vermelho avisam igual
(v052 E900.867).

Cada teste roda a ferramenta de verdade num repositório descartável, com o uid injetado no processo dela: o resultado não
depende de quem roda a suíte. O ambiente é montado do zero, sem os sinais de CI herdados (AR-4)."""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_git_herdado  # noqa: E402
from apoio_copia_forge_check import copiar_forge_check  # noqa: E402

COBRE = ("bin/forge-testes",)

RAIZ = Path(__file__).resolve().parent.parent
AVISO = "forge-testes: aviso: rodada como root (uid 0): falha de permissão de arquivo não aparece aqui; o CI roda sem root."
# o uid trocado só no processo da ferramenta; o resto dela roda como é
COM_UID = ("import os, runpy, sys\nuid = int(sys.argv[1])\nos.geteuid = lambda: uid\nsys.argv = sys.argv[2:]\n"
           "runpy.run_path(sys.argv[0], run_name='__main__')\n")
AMBIENTE = sem_git_herdado({k: os.environ[k] for k in ("PATH", "LANG", "LC_ALL", "TMPDIR") if k in os.environ},
                           GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null")
TESTE = "import unittest\n\n\nclass T(unittest.TestCase):\n    def test_a(self):\n        self.assertTrue({})\n"


class Molde(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        self.repo = base / "repo"
        for pasta in ("bin", "hooks", "tests"):
            (self.repo / pasta).mkdir(parents=True)
        for nome in ("forge-testes", "forge_apoio_testes.py", "forge_semaforo.py"):
            shutil.copy(RAIZ / "bin" / nome, self.repo / "bin" / nome)
        copiar_forge_check(self.repo / "bin")
        (self.repo / "hooks" / "pesado.py").write_text("")  # o semáforo dá a vez na hora
        self.env = dict(AMBIENTE, HOME=str(base / "home"), FORGE_MAQUINA=str(base / "maquina"), XDG_RUNTIME_DIR=str(base))
        subprocess.run(["git", "init", "-q", "-b", "melhoria/x"], cwd=self.repo, env=AMBIENTE, check=True)
        self.escrever_teste("True")

    def escrever_teste(self, valor):
        (self.repo / "tests" / "test_a.py").write_text(TESTE.format(valor))

    def rodar(self, uid, *opcoes, caminhos=("tests/test_a.py",), **env):
        return subprocess.run([sys.executable, "-I", "-c", COM_UID, str(uid), "bin/forge-testes", *opcoes, *caminhos],
                              cwd=self.repo, env={**self.env, **env}, capture_output=True, text=True, timeout=120)


class AvisoDeRoot(Molde):
    def test_root_na_rodada_local_avisa_uma_vez_e_so_no_stderr(self):
        r = self.rodar(0)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(r.stderr.splitlines().count(AVISO), 1, r.stderr)
        self.assertNotIn("root", r.stdout)

    def test_outro_uid_nao_avisa(self):
        r = self.rodar(1000)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("root", r.stdout + r.stderr)

    def test_no_ci_nao_avisa(self):
        for sinal in ("CI", "GITHUB_ACTIONS"):
            with self.subTest(sinal=sinal):
                r = self.rodar(0, **{sinal: "true"})
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertNotIn("root", r.stdout + r.stderr)

    def test_listar_nao_roda_teste_e_nao_avisa(self):
        r = self.rodar(0, "--listar")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("root", r.stdout + r.stderr)

    def test_a_completa_avisa_antes_de_passar_ao_pre_push(self):
        pre_push = self.repo / ".githooks" / "pre-push"
        pre_push.parent.mkdir()
        pre_push.write_text("#!/bin/sh\necho \"pre-push $1\"\nexit 7\n")
        pre_push.chmod(0o755)
        r = self.rodar(0, "--completa", caminhos=())
        self.assertEqual(r.returncode, 7, r.stdout + r.stderr)
        self.assertIn("pre-push --suite", r.stdout)
        self.assertEqual(r.stderr.splitlines().count(AVISO), 1, r.stderr)

    def test_o_plano_e_o_codigo_de_saida_sao_os_mesmos(self):
        for valor, codigo in (("True", 0), ("False", 1)):
            with self.subTest(teste=valor):
                self.escrever_teste(valor)
                root, comum = self.rodar(0), self.rodar(1000)
                self.assertEqual((root.returncode, comum.returncode), (codigo, codigo), root.stdout + root.stderr)
                self.assertRegex(root.stdout, re.escape("forge-testes: dirigido (test_a"))
                self.assertEqual(root.stdout, comum.stdout)


class AvisoNosOutrosModos(Molde):
    """v052 E900.867: `--texto`, `--versoes` e `--vermelho` também executam testes e avisam uma vez, só no stderr."""
    VERSAO = "%d.%d" % sys.version_info[:2]

    def setUp(self):
        super().setUp()
        testes = self.repo / "tests"
        for nome, classe in (("test_testes_tocados", "T"), ("test_forge", "Orcamento"), ("test_jarvis_nucleo", "T"),
                             ("test_metricas_texto", "T"), ("test_orcamento_instrucao", "T")):  # o `--texto`
            (testes / f"{nome}.py").write_text(TESTE.format("True").replace("class T(", f"class {classe}("))
        workflow = self.repo / ".github" / "workflows" / "ci.yml"  # o `--versoes` roda na versão desta suíte
        workflow.parent.mkdir(parents=True)
        workflow.write_text(f'          python-version: "{self.VERSAO}"\n')
        python = self.repo.parent / "path" / f"python{self.VERSAO}"
        python.parent.mkdir()
        python.write_text(f'#!/bin/sh\nexec "{sys.executable}" "$@"\n')
        python.chmod(0o755)
        self.env["PATH"] = f"{python.parent}{os.pathsep}{self.env['PATH']}"
        (self.repo / ".gitignore").write_text(".forge/\n__pycache__/\n")
        (self.repo / "lib.py").write_text("V = 1\n")
        self.commitar()
        (self.repo / "lib.py").write_text("V = 2\n")
        self.escrever_teste("__import__('lib').V == 2")
        self.commitar()

    def commitar(self):
        for comando in (["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "x"]):
            subprocess.run(["git", *comando], cwd=self.repo, env=AMBIENTE, check=True)

    def test_cada_modo_avisa_uma_vez_e_so_no_stderr(self):
        for opcoes, resumo in ((("--texto",), "forge-testes: texto rc=0"),
                               (("--versoes", "--base", "HEAD~1"), f"forge-testes: python{self.VERSAO} rc=0"),
                               (("--vermelho", "HEAD~1", "--modulos", "test_a"), "contagem: prova (asserção)=1")):
            with self.subTest(opcoes=opcoes):
                root, comum = (self.rodar(uid, *opcoes, caminhos=()) for uid in (0, 1000))
                self.assertEqual((root.returncode, comum.returncode), (0, 0), root.stdout + root.stderr)
                self.assertIn(resumo, root.stdout)
                self.assertEqual(root.stderr.splitlines().count(AVISO), 1, root.stderr)
                self.assertNotIn("root", root.stdout + comum.stdout + comum.stderr)
                self.assertEqual(self.sem_tempo(root.stdout), self.sem_tempo(comum.stdout))

    @staticmethod
    def sem_tempo(saida):
        return re.sub(r"em \d+ s", "em N s", saida)

    def test_sem_teste_a_rodar_nao_avisa(self):
        (self.repo / "nota.txt").write_text("x\n")
        self.commitar()
        r = self.rodar(0, "--versoes", "--base", "HEAD~1", caminhos=())
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("nada a rodar", (self.repo / ".forge" / "run" / f"afetados-{self.VERSAO}.log").read_text())
        self.assertNotIn("root", r.stdout + r.stderr)

    def test_vermelho_recusado_antes_de_rodar_nao_avisa(self):
        (self.repo / "lib.py").write_text("V = 3\n")
        r = self.rodar(0, "--vermelho", "HEAD~1", caminhos=())
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("árvore com mudança não commitada", r.stderr)
        self.assertNotIn("root", r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
