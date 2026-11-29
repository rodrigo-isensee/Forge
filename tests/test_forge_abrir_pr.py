"""bin/forge-abrir-pr (O2-ABRIR-PR-UNICO, PR1): confere mutantes e catraca e só então cria o PR, sempre em rascunho."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_manutencao  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401  (guarda do .git/config comum)

RAIZ = Path(__file__).resolve().parent.parent
FERRAMENTA = RAIZ / "bin" / "forge-abrir-pr"
CORPO = ("## Projeto de origem\nForge: melhoria da própria fábrica, sem projeto de fora.\n\n"
         "## Como medir\nRodar o teste do comando e ver o código de saída 0 e o rascunho criado.\n")
GH_FALSO = "#!/bin/sh\nprintf '%s\\n' \"$*\" >> \"$GH_LOG\"\nexit \"${GH_RC:-0}\"\n"


class AbrirPr(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.dir = Path(t.name) / "repo"
        falsos = Path(t.name) / "falsos"
        falsos.mkdir()
        (falsos / "gh").write_text(GH_FALSO, encoding="utf-8")
        (falsos / "gh").chmod(0o755)
        self.log = Path(t.name) / "gh.log"
        self.env = sem_manutencao({"PATH": f"{falsos}:{os.environ.get('PATH', '/usr/bin:/bin')}", "HOME": t.name,
                                   "LANG": "C.UTF-8", "GH_LOG": str(self.log), "GIT_CONFIG_GLOBAL": "/dev/null",
                                   "GIT_CONFIG_SYSTEM": "/dev/null", "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                                   "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"})
        self.dir.mkdir()
        self.git("init", "-q", "-b", "develop")
        self.git("commit", "-q", "--allow-empty", "-m", "base")
        self.git("switch", "-q", "-c", "melhoria/x")
        (self.dir / "corpo.md").write_text(CORPO, encoding="utf-8")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.dir, env=self.env, capture_output=True, check=True)

    def salvar(self, de):
        (self.dir / "tests" / "mutantes").mkdir(parents=True, exist_ok=True)
        (self.dir / "lib.py").write_text("x = 1\nif x > 9:\n    x = 2\n", encoding="utf-8")
        spec = {"pedido": "x", "mutantes": [{"id": "M1", "guarda": "o limite de x", "arquivo": "lib.py", "de": de,
                                             "para": "if x > 1:", "testes": ["tests.test_x.T.test_a"]}]}
        (self.dir / "tests" / "mutantes" / "x.json").write_text(json.dumps(spec), encoding="utf-8")
        self.git("add", "lib.py", "tests")
        self.git("commit", "-qm", "c")

    def abrir(self, *extra, rc_gh="0"):
        return subprocess.run([sys.executable, "-I", str(FERRAMENTA), "x", "--corpo", "corpo.md", "--titulo", "feat: x",
                               *extra], cwd=self.dir, env={**self.env, "GH_RC": rc_gh}, capture_output=True, text=True,
                              timeout=300)

    def chamadas_do_gh(self):
        return self.log.read_text(encoding="utf-8").splitlines() if self.log.exists() else []

    def test_tudo_verde_cria_o_pr_sempre_em_rascunho(self):
        self.salvar("if x > 9:")
        r = self.abrir()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.chamadas_do_gh(), ["pr create --draft --base develop --head melhoria/x --title feat: x "
                                                 "--body-file corpo.md"])
        self.assertIn("PR em rascunho aberto para melhoria/x", r.stdout)

    def test_spec_de_mutante_desatualizada_sai_1_com_a_linha_mutante_e_sem_gh(self):
        self.salvar("if x > 8:")
        r = self.abrir()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("mutante: tests/mutantes/x.json: M1 · o trecho aparece 0 vezes em lib.py", r.stdout)
        self.assertIn("nada foi criado", r.stdout)
        self.assertEqual(self.chamadas_do_gh(), [])

    def test_corpo_sem_como_medir_sai_1_com_r_contrib_e_sem_gh(self):
        self.salvar("if x > 9:")
        (self.dir / "corpo.md").write_text(CORPO.split("## Como medir")[0], encoding="utf-8")
        r = self.abrir()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("catraca pr-texto: R-CONTRIB: PR sem a seção 'Como medir' preenchida", r.stdout)
        self.assertNotIn("catraca regras:", r.stdout)
        self.assertEqual(self.chamadas_do_gh(), [])

    def test_catraca_regras_vermelha_sai_1_sem_gh(self):
        self.salvar("if x > 9:")
        (self.dir / "bin").mkdir()
        chave = "ANTHROPIC_" + "API_KEY"  # custo em bin/: a catraca reprova sem liberação
        (self.dir / "bin" / "x").write_text(f"#!/bin/sh\necho ${chave}\n", encoding="utf-8")
        self.git("add", "bin")
        self.git("commit", "-qm", "custo")
        r = self.abrir()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("catraca regras: R-CUSTO", r.stdout)
        self.assertEqual(self.chamadas_do_gh(), [])

    def test_gh_que_falha_sai_1(self):
        self.salvar("if x > 9:")
        r = self.abrir(rc_gh="1")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("o gh pr create saiu com 1", r.stderr)

    def test_entrada_invalida_sai_2_sem_gh(self):
        self.salvar("if x > 9:")
        casos = {"base que não existe": ("--base", "nao-existe"), "corpo ausente": ("--corpo", "nada.md")}
        for nome, extra in casos.items():
            with self.subTest(nome):
                r = self.abrir(*extra)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        r = subprocess.run([sys.executable, "-I", str(FERRAMENTA), "X Y", "--corpo", "corpo.md", "--titulo", "t"],
                           cwd=self.dir, env=self.env, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("pedido inválido", r.stderr)
        self.git("switch", "-q", "--detach")
        r = self.abrir()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("ou a branch atual", r.stderr)
        self.assertEqual(self.chamadas_do_gh(), [])


if __name__ == "__main__":
    unittest.main()
