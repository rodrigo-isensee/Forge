"""v052 E900.1080 (MUTANTE-DEFEITOS-TRIADOS, grupo 2): o nome estranho de arquivo não forja linha na saída do `forge-mutante`
nem passa sem conferência. Repositórios descartáveis; subprocesso com `python -I` e ambiente limpo."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401  (guarda do .git/config comum)

COBRE = ("bin/forge-mutante",)
FERRAMENTA = Path(__file__).resolve().parent.parent / "bin" / "forge-mutante"
FORA_DO_UTF8 = os.fsdecode(b"tests/mutantes/x\xff.json")


def spec(de="x > 10"):
    return json.dumps({"pedido": "x", "executor": "unittest", "mutantes": [
        {"id": "M1", "guarda": "limite", "arquivo": "lib.py", "de": de, "para": "x >= 10", "testes": ["tests.test_lib.T.test_a"]}]})


class NomeEstranho(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.dir = Path(pasta.name) / "repo"
        self.dir.mkdir()
        self.env = sem_manutencao({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": pasta.name, "LC_ALL": "C.UTF-8",
                                   "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
                                   **{f"GIT_{quem}_{o}": "t@example.invalid" for quem in ("AUTHOR", "COMMITTER")
                                      for o in ("NAME", "EMAIL")}})
        self.git("init", "-q")
        self.commit(**{"lib.py": "def f(x):\n    return x > 10\n"})
        self.base = self.git("rev-parse", "HEAD").strip()

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.dir, env=self.env, capture_output=True, text=True, check=True).stdout

    def commit(self, **arquivos):
        for nome, texto in arquivos.items():
            alvo = self.dir / nome
            alvo.parent.mkdir(parents=True, exist_ok=True)
            alvo.write_bytes(texto.encode())
        self.git("add", "--", *arquivos)
        self.git("commit", "-q", "-m", "x")

    def rodar(self, *args):
        """(código, linhas do stdout sem a `base=`, linhas do stderr)."""
        r = subprocess.run([sys.executable, "-I", str(FERRAMENTA), *args], cwd=self.dir, env=self.env, capture_output=True,
                           text=True, timeout=60)
        return r.returncode, [x for x in r.stdout.splitlines() if not x.startswith("base=")], r.stderr.splitlines()

    def test_quebra_de_linha_no_nome_da_spec_nao_forja_linha_da_conferencia(self):
        self.commit(**{"tests/mutantes/a\nconferidas: b.json": spec("não existe")})
        for modo in (("--base", self.base), ("--todas",)):
            with self.subTest(modo=modo[0]):
                codigo, saida, _ = self.rodar("--conferir", *modo)
                self.assertEqual(codigo, 1)
                self.assertTrue(saida)
                self.assertEqual([x for x in saida if not x.startswith("tests/mutantes/a?conferidas: b.json: M1 · ")], [])

    def test_quebra_de_linha_no_nome_da_spec_nao_forja_linha_da_recusa(self):
        self.commit(**{"tests/mutantes/a\nconferidas: b.json": "{"})
        for modo in ("--conferir", "--cobertura"):
            with self.subTest(modo=modo):
                codigo, saida, erro = self.rodar(modo, "--base", self.base)
                self.assertEqual((codigo, saida, len(erro)), (2, [], 1), erro)
                self.assertIn("tests/mutantes/a?conferidas: b.json: JSON inválido (", erro[0])

    def test_quebra_de_linha_no_nome_do_python_nao_forja_linha_da_cobertura(self):
        self.commit(**{"a\ncoberta · b.py": "def g(y):\n    if y:\n        return 1\n"})
        codigo, saida, _ = self.rodar("--cobertura", "--base", self.base)
        self.assertEqual((codigo, saida), (1, ["sem mutante · a?coberta · b.py:2 · y"]))

    def test_spec_de_nome_fora_do_utf8_e_recusada_com_o_nome(self):
        self.commit(**{FORA_DO_UTF8: spec("não existe")})
        for modo in (("--base", self.base), ("--todas",)):
            for rev in ((), ("--rev", "HEAD")):
                with self.subTest(modo=modo[0], rev=rev):
                    codigo, saida, erro = self.rodar("--conferir", *modo, *rev)
                    self.assertEqual((codigo, saida, len(erro)), (2, [], 1), erro)
                    self.assertRegex(erro[0], r"tests/mutantes/x[?\ufffd]\.json: ilegível")

    def test_spec_de_nome_fora_do_utf8_ainda_nao_versionada_e_recusada(self):
        (self.dir / "tests/mutantes").mkdir(parents=True)
        (self.dir / FORA_DO_UTF8).write_text(spec(), encoding="utf-8")
        codigo, saida, erro = self.rodar("--conferir", "--base", self.base)
        self.assertEqual((codigo, saida), (2, []))
        self.assertIn("tests/mutantes/x?.json: ilegível", erro[-1])

    def test_spec_de_nome_fora_do_utf8_apagada_da_arvore_nao_conta(self):
        self.commit(**{FORA_DO_UTF8: spec("não existe"), "tests/mutantes/boa.json": spec()})
        (self.dir / FORA_DO_UTF8).unlink()
        self.assertEqual(self.rodar("--conferir", "--base", self.base)[0], 0)

    def test_inteiro_enorme_e_recusado_com_o_nome_da_spec(self):
        self.commit(**{"tests/mutantes/enorme.json": '{"pedido": ' + "9" * 5000 + "}"})
        for modo in ("--conferir", "--cobertura"):
            with self.subTest(modo=modo):
                codigo, saida, erro = self.rodar(modo, "--base", self.base)
                self.assertEqual((codigo, saida, len(erro)), (2, [], 1), erro)
                self.assertIn("tests/mutantes/enorme.json: JSON inválido (", erro[0])

    def test_nome_com_acento_e_espaco_segue_aceito_e_inteiro_na_saida(self):
        self.commit(**{"tests/mutantes/ação boa.json": spec()})
        self.assertEqual(self.rodar("--conferir", "--base", self.base)[:2],
                         (0, ["conferidas: o trecho de cada spec do diff está no lugar"]))
        self.commit(**{"tests/mutantes/ação velha.json": spec("não existe").replace("M1", "M2"),
                       "módulo novo.py": "def g(y):\n    if y:\n        return 1\n"})
        codigo, saida, _ = self.rodar("--conferir", "--base", self.base)
        self.assertEqual((codigo, len(saida)), (1, 1))
        self.assertTrue(saida[0].startswith("tests/mutantes/ação velha.json: M2 · "), saida)
        self.assertEqual(self.rodar("--cobertura", "--base", self.base)[:2], (1, ["sem mutante · módulo novo.py:2 · y"]))


if __name__ == "__main__":
    unittest.main()
