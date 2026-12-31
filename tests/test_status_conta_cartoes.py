"""STATUS-CONTA-CARTOES (v052 E900.1163, ordem do dono de 30/12): o `forge-check status` mostra o N do `forge-contador --quadro`, os
cartões entregues, e não o de PRs; sem quadro, a linha segue a de antes. Quadro de mentira, gh falso, repositório sem origin."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_git_herdado, sem_manutencao  # noqa: E402
from gh_falso import pasta_com_gh  # noqa: E402

BIN = Path(__file__).resolve().parent.parent / "bin"
COBRE = ("bin/forge_estado.py", "bin/forge-contador")
QUADRO = ("# Quadro\n\n## Pronto\n| ID | Cartão | Na coluna desde |\n|---|---|---|\n| A | a | 2026-12-30T10:00:00-03:00 |\n"
          "| B | b | 2026-12-30T11:00:00-03:00 |\n| C | c | 2026-12-29T10:00:00-03:00 |\n")
PREFIXO = "status: contador da versão: "


class StatusContaCartoes(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.dir = Path(t.name).resolve()
        self.raiz, self.guarda = self.dir / "repo", self.dir / ".forge-contrib"
        (self.guarda / "docs" / "pedidos").mkdir(parents=True)
        self.env = sem_manutencao(sem_git_herdado({
            "PATH": f"{pasta_com_gh()}{os.pathsep}/usr/bin:/bin", "HOME": str(self.dir), "LANG": "C.UTF-8",
            "XDG_CACHE_HOME": str(self.dir)}) | {"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
            "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t",
            "GIT_AUTHOR_DATE": "2026-12-30T09:00:00-03:00", "GIT_COMMITTER_DATE": "2026-12-30T09:00:00-03:00"})
        for pasta, nome, texto in ((".claude-plugin", "plugin.json", json.dumps({"version": "0.1.1"})), ("changelog.d", "a.md", "a")):
            (self.raiz / pasta).mkdir(parents=True)
            (self.raiz / pasta / nome).write_text(texto, encoding="utf-8")
        for args in (("init", "-q", "-b", "develop"), ("add", "."), ("commit", "-q", "-m", "c")):  # 1 fragmento: 1 PR
            subprocess.run(["git", *args], cwd=self.raiz, env=self.env, check=True, capture_output=True)

    def rodar(self, programa, *args):
        r = subprocess.run([sys.executable, "-I", str(BIN / programa), "--raiz", str(self.raiz), *args], cwd=self.dir, env=self.env,
                           capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.splitlines()

    def linha(self):
        linhas = [x for x in self.rodar("forge-check", "status", "--raiz-pedidos", str(self.guarda)) if x.startswith(PREFIXO)]
        self.assertEqual(len(linhas), 1)
        return linhas[0].removeprefix(PREFIXO)

    def test_com_quadro_o_numero_e_o_do_contador_que_conta_cartoes(self):  # antes: 1 de 20, o PR
        quadro = self.guarda / "KANBAN.md"
        quadro.write_text(QUADRO, encoding="utf-8")
        self.assertEqual(self.linha(), "0.1.2: 2 de 20 (develop local, sem origin)")
        self.assertEqual(self.linha(), self.rodar("forge-contador", "--quadro", str(quadro))[0])

    def test_sem_quadro_a_linha_e_a_de_antes(self):
        self.assertEqual(self.linha(), "0.1.2: 1 de 20 (develop local, sem origin)")
        self.assertEqual(self.linha(), self.rodar("forge-contador")[0])


if __name__ == "__main__":
    unittest.main()
