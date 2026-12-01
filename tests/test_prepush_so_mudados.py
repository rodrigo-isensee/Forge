"""E14.1071 (PREPUSH-LOCAL-SO-O-QUE-MUDOU): o pronto rápido do pre-push.local confere só os arquivos mudados em relação ao
merge-base com a origin/develop, não o repositório inteiro; sem merge-base, confere tudo (nunca menos). O forge-init grava o
comando de stacks/<stack>/pronto.md, e o teste roda o pre-push.local gerado com ferramentas falsas que registram os argumentos."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def git(*args, cwd):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True,
                          env={**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}).stdout


class ProntoRapidoSoMudados(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-mudados-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.repo, self.fk = self.tmp / "repo", self.tmp / "fk"
        self.repo.mkdir()
        self.fk.mkdir()
        git("init", "-q", "-b", "develop", ".", cwd=self.repo)
        for k, v in (("user.email", "t@t"), ("user.name", "t"), ("commit.gpgsign", "false")):
            git("config", k, v, cwd=self.repo)
        r = subprocess.run([str(RAIZ / "bin/forge-init"), "--nome", "P", "--stack", "python", "--sem-sandbox", str(self.repo)],
                           cwd=self.repo, capture_output=True, text=True, env={**os.environ, "HOME": str(self.tmp)})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for ferramenta in ("ruff", "mypy"):
            f = self.fk / ferramenta
            f.write_text(f'#!/bin/sh\necho {ferramenta} "$@" >> "{self.tmp}/chamadas"\n', encoding="utf-8")
            f.chmod(0o755)
        self.escreve("pyproject.toml", "")
        self.escreve("src/velho.py", "a = 1\n")
        self.escreve("src/apagado.py", "b = 1\n")
        git("add", "-A", cwd=self.repo)
        git("commit", "-q", "-m", "base", cwd=self.repo)

    def escreve(self, rel, texto):
        (self.repo / rel).parent.mkdir(parents=True, exist_ok=True)
        (self.repo / rel).write_text(texto, encoding="utf-8")

    def base_na_origin(self):
        git("update-ref", "refs/remotes/origin/develop", "HEAD", cwd=self.repo)

    def roda(self):
        (self.tmp / "chamadas").unlink(missing_ok=True)
        r = subprocess.run([str(self.repo / ".githooks/pre-push.local")], cwd=self.repo, capture_output=True, text=True,
                           env={**os.environ, "PATH": f"{self.fk}:{os.environ['PATH']}"})
        chamadas = self.tmp / "chamadas"
        return r, chamadas.read_text(encoding="utf-8").splitlines() if chamadas.exists() else []

    def test_confere_so_os_arquivos_mudados_desde_o_merge_base(self):
        self.base_na_origin()
        self.escreve("src/novo.py", "c = 1\n")
        self.escreve("docs/nota.md", "x\n")
        (self.repo / "src/apagado.py").unlink()
        git("add", "-A", cwd=self.repo)
        git("commit", "-q", "-m", "muda", cwd=self.repo)
        r, chamadas = self.roda()
        self.assertEqual(r.returncode, 0, r.stderr)
        argumentos = [c.split(" ", 1)[1] for c in chamadas]
        for c in chamadas:
            self.assertIn("src/novo.py", c)
            self.assertNotIn("velho.py", c, "arquivo que não mudou não se confere")
            self.assertNotIn("apagado.py", c, "arquivo apagado não se confere")
            self.assertNotIn("nota.md", c)
        self.assertEqual(len(argumentos), 3, chamadas)

    def test_sem_arquivo_mudado_nenhuma_ferramenta_roda(self):
        self.base_na_origin()
        self.escreve("docs/nota.md", "x\n")
        git("add", "-A", cwd=self.repo)
        git("commit", "-q", "-m", "so texto", cwd=self.repo)
        r, chamadas = self.roda()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(chamadas, [])

    def test_sem_merge_base_confere_o_repositorio_inteiro(self):
        r, chamadas = self.roda()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(sorted(chamadas), ["mypy src/apagado.py src/velho.py", "ruff check src/apagado.py src/velho.py",
                                            "ruff format --check src/apagado.py src/velho.py"])

    def test_ferramenta_que_reprova_barra(self):
        self.base_na_origin()
        self.escreve("src/novo.py", "c = 1\n")
        git("add", "-A", cwd=self.repo)
        git("commit", "-q", "-m", "muda", cwd=self.repo)
        (self.fk / "ruff").write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        r, _ = self.roda()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("pronto rápido reprovou", r.stderr)


if __name__ == "__main__":
    unittest.main()
