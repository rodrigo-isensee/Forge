"""FORGE-TESTES-VERMELHO-POR-CLASSE, fatia `M.Classe.teste` (v049 E1.923): `forge-testes --vermelho --modulos
test_x.Classe.test_um` roda só esse teste nas duas cópias e dá o veredito dele. O módulo inteiro e `M.Classe` seguem
cobertos pela classe `Vermelho` de tests/test_testes_tocados.py (molde, PR 1061)."""
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_manutencao  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401  (guarda do .git/config comum)

RAIZ = Path(__file__).resolve().parent.parent
FERRAMENTA = RAIZ / "bin" / "forge-testes"
# sem o `GIT_*` herdado (um hook exporta `GIT_DIR`) e sem config global: o repositório de brinquedo é só dele
AMBIENTE = sem_manutencao({**{k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k != "GH_TOKEN"},
                           "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
                           "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                           "GIT_COMMITTER_EMAIL": "t@t"})

LIB_ERRADA = "def dobro(x):\n    return x\n"
LIB_CERTA = "def dobro(x):\n    return x * 2\n"
TESTE = ("import unittest\nimport lib\n\n\nclass T(unittest.TestCase):\n"
         "    def test_um(self):\n        self.assertEqual(lib.dobro(0), 0)\n\n"
         "    def test_dois(self):\n        self.assertEqual(lib.dobro({n}), {d})\n\n\n"
         "class U(unittest.TestCase):\n    def test_u(self):\n        self.assertTrue(True)\n")


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, env=AMBIENTE, capture_output=True, text=True, check=True).stdout


class VermelhoPorTeste(unittest.TestCase):
    """Base: `lib.dobro` errado e `T.test_dois` com o caso que passa; o diff corrige `lib` e muda `T.test_dois` para o
    caso que prova. `T.test_um` passa nas duas cópias; `U.test_u` é de outra classe e não pode rodar."""

    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.dir, self.tmp = Path(t.name) / "repo", Path(t.name) / "tmp"
        self.dir.mkdir()
        self.tmp.mkdir()
        git(self.dir, "init", "-q", "-b", "develop")
        self.gravar("lib.py", LIB_ERRADA)
        self.gravar("tests/test_lib.py", TESTE.format(n=0, d=0))
        self.gravar(".gitignore", ".forge\n")
        self.salvar("base")
        git(self.dir, "switch", "-q", "-c", "melhoria/x")
        self.gravar("lib.py", LIB_CERTA)
        self.gravar("tests/test_lib.py", TESTE.format(n=2, d=4))
        self.salvar("corrige")

    def gravar(self, nome, texto):
        alvo = self.dir / nome
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(texto, encoding="utf-8")

    def salvar(self, mensagem):
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-qm", mensagem)

    def rodar(self, modulos):
        return subprocess.run([sys.executable, "-I", str(FERRAMENTA), "--vermelho", "HEAD~1", "--modulos", modulos],
                              cwd=self.dir, env={**AMBIENTE, "TMPDIR": str(self.tmp)}, capture_output=True, text=True)

    def vereditos(self, r):
        return [l for l in r.stdout.splitlines() if " · H=" in l]

    def test_teste_pedido_roda_so_ele_e_da_o_veredito_dele(self):  # ataques 1 e 6
        inicio = time.monotonic()
        r = self.rodar("test_lib.T.test_dois")
        segundos = time.monotonic() - inicio
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("módulos=test_lib.T.test_dois (restrito por --modulos)", r.stdout)
        self.assertEqual(self.vereditos(r), ["tests.test_lib.T.test_dois · H=ok · B=falha · prova (asserção)"], r.stdout)
        self.assertLess(segundos, 60)
        log = (self.dir / ".forge/run/testes.log").read_text(encoding="utf-8")
        self.assertIn("modo=vermelho modulos=test_lib.T.test_dois ", log)
        self.assertIn(" saida=0", log)

    def test_teste_que_nao_existe_fica_sem_veredito_com_o_nome_pedido(self):  # ataque 2
        r = self.rodar("test_lib.T.test_inexistente")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("test_lib.T.test_inexistente · sem veredito (nenhum teste com esse nome no HEAD)", r.stdout)
        self.assertNotIn("prova", r.stdout.replace("nenhum teste prova", ""))

    def test_dois_testes_da_mesma_classe_tem_um_veredito_cada(self):  # ataque 4
        r = self.rodar("test_lib.T.test_um,tests.test_lib.T.test_dois")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(sorted(self.vereditos(r)),
                         ["tests.test_lib.T.test_dois · H=ok · B=falha · prova (asserção)",
                          "tests.test_lib.T.test_um · H=ok · B=ok · não prova (passa na base)"], r.stdout)

    def test_classe_e_modulo_inteiro_seguem_como_hoje(self):  # ataque 3 (a suíte do PR 1061 cobre o resto)
        esperado = ["tests.test_lib.T.test_dois · H=ok · B=falha · prova (asserção)",
                    "tests.test_lib.T.test_um · H=ok · B=ok · não prova (passa na base)"]
        for nome, linhas in (("test_lib.T", esperado),
                             ("test_lib", esperado + ["tests.test_lib.U.test_u · H=ok · B=ok · não prova (passa na base)"])):
            with self.subTest(nome):
                r = self.rodar(nome)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertEqual(sorted(self.vereditos(r)), linhas, r.stdout)

    def test_nome_de_teste_fora_da_forma_e_recusado_antes_de_rodar(self):  # ataque 5
        for nome in ("test_lib.T.t;rm", "test_lib.T.test_a/b", "test_lib.T..test_um", "test_lib.T.test_um.x",
                     "test_lib.T.Outra", "test_lib.T.test_um;rm"):
            with self.subTest(nome):
                r = self.rodar(nome)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn("--modulos: nomes de módulo de teste", r.stderr)
                self.assertNotIn("vermelho: base=", r.stdout)
                self.assertEqual(list(self.tmp.iterdir()), [])  # nenhuma cópia montada
                self.assertFalse((self.dir / ".forge/run/testes.log").exists())


if __name__ == "__main__":
    unittest.main()
