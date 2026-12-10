"""MUTANTE-COBERTURA-POR-OPERANDO, P1a (v049 E1.1382): a preparação sem crédito por operando do `bin/forge-mutante`.

O teto de condições por arquivo passa a somar os operandos de `and`/`or` (T6 e S-A3a dos ataques E1.1339): 5001
operandos caem na base e saem 2; 5000 é guarda. A `condicoes` usa a árvore que recebe, sem analisar o texto
de novo. Os demais testes do cartão entram com o P1b, que os deixa verdes.
"""
import ast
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
from test_forge_mutante import carregar  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
FERRAMENTA = RAIZ / "bin" / "forge-mutante"
AMBIENTE = sem_manutencao({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": os.environ.get("HOME", "/"),
                           "LANG": "C.UTF-8", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
                           "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                           "GIT_COMMITTER_EMAIL": "t@t"})
SPEC = "tests/mutantes/x.json"


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, env=AMBIENTE, capture_output=True, text=True, check=True).stdout


class Repositorio(unittest.TestCase):
    """Um repositório git temporário com a base `lib.py` e o `--cobertura --base` rodado de fora (python -I)."""
    BASE = "x = 1\n"

    @classmethod
    def setUpClass(cls):
        cls.f = carregar()

    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.dir = Path(self._t.name)
        git(self.dir, "init", "-q", "-b", "develop")
        self.salvar({"lib.py": self.BASE})
        self.base = git(self.dir, "rev-parse", "HEAD").strip()

    def salvar(self, arquivos):
        for nome, texto in arquivos.items():
            alvo = self.dir / nome
            alvo.parent.mkdir(parents=True, exist_ok=True)
            alvo.write_text(texto, encoding="utf-8")
        git(self.dir, "add", "-A")
        git(self.dir, "commit", "-qm", "c")

    def cobertura(self, lib, *mutantes, isentas=()):
        """Grava o head (`lib.py` e, com mutantes, a spec) e devolve (rc, linhas da saída sem o cabeçalho, stderr)."""
        arquivos = {"lib.py": lib}
        if mutantes:
            dados = {"pedido": "x", "mutantes": list(mutantes), **({"isentas": list(isentas)} if isentas else {})}
            arquivos[SPEC] = json.dumps(dados)
        self.salvar(arquivos)
        r = subprocess.run([sys.executable, "-I", str(FERRAMENTA), "--cobertura", "--base", self.base], cwd=self.dir,
                           env=AMBIENTE, capture_output=True, text=True)
        return r.returncode, r.stdout.splitlines()[1:], r.stderr


class CondicaoNova(Repositorio):
    """O teto de condições por arquivo conta os operandos de `and`/`or`."""

    def test_soma_de_operandos_acima_do_teto_sai_2(self):  # T6 e S-A3a (G7); 5001 cai na base, 5000 é guarda
        teto = self.f.MAXIMO_DE_CONDICOES
        for total, esperado in ((teto + 1, 2), (teto, 1)):
            with self.subTest(operandos=total):
                git(self.dir, "reset", "-q", "--hard", self.base)
                grande = " or ".join(f"a{n}" for n in range(total - 2))  # 2 condições de um operando cada completam a soma
                rc, linhas, erro = self.cobertura(f"if {grande}:\n    x = 2\nif bb0:\n    x = 3\nif bb1:\n    x = 4\n")
                self.assertEqual(rc, esperado, erro + "\n".join(linhas[:3]))


class Preparo(unittest.TestCase):
    """As peças do P1a que o veredito de hoje não exercita sozinho."""

    def test_condicoes_usa_a_arvore_recebida(self):
        f = carregar()
        self.assertEqual(f.condicoes("x = 1\n", ast.parse("if aaa_flag:\n    pass\n")), [("aaa_flag", 1, 1, 3, 11)])
        self.assertEqual(f.condicoes("x = 1\n"), [])


if __name__ == "__main__":
    unittest.main()
