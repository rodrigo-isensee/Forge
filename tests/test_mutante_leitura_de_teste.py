"""v052 E900.1415 (MUTANTE-DEFEITOS-TRIADOS): a conferência do teste declarado resolve o nome como o `unittest` (tupla e
redefinição, I2312-1612), e o mutante que não muda a guarda do YAML não a cobre (I2312-2161)."""
import json
import os
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401  (guarda do .git/config comum)

COBRE = ("bin/forge-mutante",)
FERRAMENTA = Path(__file__).resolve().parent.parent / "bin" / "forge-mutante"
WF = ".github/workflows/x.yml"
INICIO = "on: push\njobs:\n  t:\n    steps:\n      - name: a\n"
FIM = "        shell: bash\n"


def classe(nome, teste, base="unittest.TestCase", recuo=""):
    return f"{recuo}class {nome}({base}):\n{recuo}    def {teste}(self):\n{recuo}        pass\n"


def spec(arquivo, de, para, testes=("tests.test_lib.T.test_a",)):
    return json.dumps({"pedido": "x", "mutantes": [
        {"id": f"M{i}", "guarda": "limite", "arquivo": arquivo, "de": de, "para": para, "testes": [t]}
        for i, t in enumerate(testes, 1)]})


class Repositorio(unittest.TestCase):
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
        self.commit({"lib.py": "x = 1 > 100000\n", WF: INICIO + FIM, "tests/test_lib.py": "import unittest\n" + classe("T", "test_a")})

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.dir, env=self.env, capture_output=True, text=True, check=True).stdout

    def commit(self, arquivos):
        for nome, texto in arquivos.items():
            alvo = self.dir / nome
            alvo.parent.mkdir(parents=True, exist_ok=True)
            alvo.write_text(texto, encoding="utf-8")
        self.git("add", "--", *arquivos)
        self.git("commit", "-q", "--allow-empty", "-m", "x")

    def rodar(self, *args):
        r = subprocess.run([sys.executable, "-I", str(FERRAMENTA), *args], cwd=self.dir, env=self.env, capture_output=True,
                           text=True, timeout=60)
        self.assertEqual(r.stderr, "")
        return r.returncode, [x for x in r.stdout.splitlines() if not x.startswith("base=")]


class NomeDoTeste(Repositorio):
    def conferir(self, modulo, existem=(), faltam=()):
        """Os ids que existem resolvem e os que faltam não, na conferência e no `unittest` de verdade."""
        ids = [*existem, *faltam]
        fonte = "import unittest\n" + modulo
        real = types.ModuleType("test_alvo")
        exec(compile(fonte, "test_alvo", "exec"), real.__dict__)
        for t in ids:
            carga = unittest.TestLoader()
            carga.loadTestsFromName(t, real)
            self.assertEqual(not carga.errors, t in existem, f"unittest: {t}")
        self.commit({"tests/test_alvo.py": fonte,
                     "tests/mutantes/x.json": spec("lib.py", "1 > 100000", "1 < 100000", [f"tests.test_alvo.{t}" for t in ids])})
        codigo, linhas = self.rodar("--conferir", "--todas")
        self.assertEqual([x.split("não resolve: tests.test_alvo.")[1].split(" (")[0] for x in linhas if "não resolve" in x],
                         list(faltam), linhas)
        self.assertEqual(codigo, 1 if faltam else 0, linhas)

    def test_nome_atribuido_em_tupla_lista_ou_estrela_resolve(self):
        duas = classe("P", "test_p") + classe("Q", "test_q")
        for alvo, valor in (("A, B", "P, Q"), ("[A, B]", "P, Q"), ("(A, (B, c))", "P, (Q, 1)"), ("A, B, *resto", "P, Q, 1")):
            with self.subTest(alvo):
                self.conferir(duas + f"{alvo} = {valor}\n", ["A.test_p", "B.test_q"], ["C.test_p"])

    def test_metodo_atribuido_em_tupla_resolve(self):
        self.conferir("class T(unittest.TestCase):\n    test_a, test_b = (lambda self: None), (lambda self: None)\n",
                      ["T.test_a", "T.test_b"], ["T.test_c"])

    def test_nome_so_lido_no_alvo_da_atribuicao_nao_conta(self):
        self.conferir("d = {}\nclass T(unittest.TestCase):\n    d[len('a')], y = 1, 2\n", faltam=["T.len"])

    def test_classe_redefinida_vale_a_ultima(self):
        self.conferir(classe("T", "test_a") + classe("T", "test_b"), ["T.test_b"], ["T.test_a"])

    def test_redefinida_por_atribuicao_ou_funcao(self):
        self.conferir(classe("T", "test_a") + classe("P", "test_p") + "T = P\n", ["T.test_p"])
        self.conferir(classe("T", "test_a") + "def T():\n    pass\n", [], ["T.test_a"])

    def test_anotacao_sem_valor_nao_redefine_nem_define(self):
        self.conferir(classe("T", "test_a") + "T: type\nU: type\n", ["T.test_a"], ["T.test_b", "U.test_a"])

    def test_redefinida_dentro_de_bloco_vale_qualquer_uma(self):
        """O bloco pode não rodar: o `unittest` acha a que rodou; as duas resolvem, e o nome que nenhuma tem, não."""
        for chave in ("True", "False"):
            with self.subTest(chave):
                self.conferir(f"if {chave}:\n" + classe("T", "test_a", recuo="    ") + "else:\n" + classe("T", "test_b", recuo="    "),
                              ["T.test_a" if chave == "True" else "T.test_b"], ["T.test_c"])
                self.conferir(classe("T", "test_a") + f"if {chave}:\n" + classe("T", "test_b", recuo="    "),
                              ["T.test_b" if chave == "True" else "T.test_a"], ["T.test_c"])
        self.conferir("if True:\n" + classe("T", "test_a", recuo="    ") + classe("T", "test_b"), ["T.test_b"], ["T.test_a"])

    def test_base_e_a_definida_acima_da_classe(self):
        self.conferir(classe("T", "test_a") + classe("T", "test_b", base="T"), ["T.test_a", "T.test_b"], ["T.test_c"])
        self.conferir(classe("B", "test_a") + classe("T", "test_t", base="B") + classe("B", "test_b"),
                      ["T.test_a", "B.test_b"], ["T.test_b", "B.test_a"])
        self.conferir("if True:\n" + classe("B", "test_a", recuo="    ") + "else:\n" + classe("B", "test_b", recuo="    ")
                      + classe("T", "test_t", base="B"), ["T.test_a"], ["T.test_c"])

    def test_base_so_abaixo_da_classe_segue_lida(self):
        """O módulo nem importa (sem o `unittest` de verdade aqui); a recusa que já existia continua."""
        self.commit({"tests/test_alvo.py": classe("T", "test_t", base="B") + classe("B", "test_b"),
                     "tests/mutantes/x.json": spec("lib.py", "1 > 100000", "1 < 100000", ["tests.test_alvo.T.test_c"])})
        self.assertEqual(self.rodar("--conferir", "--todas"),
                         (1, ["tests/mutantes/x.json: M1 · teste declarado não resolve: tests.test_alvo.T.test_c (T sem test_c)"]))

    def test_base_que_nao_e_nome_do_modulo_segue_contando(self):
        self.conferir("class N:\n" + classe("B", "test_a", recuo="    ") + classe("T", "test_t", base="N.B"), ["T.test_a", "T.test_t"])

    def test_nome_ora_classe_ora_atribuido_so_a_execucao_decide(self):
        self.conferir(classe("P", "test_p") + "if False:\n" + classe("T", "test_a", recuo="    ") + "else:\n    T = P\n", ["T.test_p"])

    def test_metodo_e_classe_de_dentro_redefinidos(self):
        dentro = "class T(unittest.TestCase):\n" + classe("D", "test_a", recuo="    ") + classe("D", "test_b", recuo="    ")
        self.conferir(dentro, ["T.D.test_b"], ["T.D.test_a"])


class GuardaDoYaml(Repositorio):
    def cobre(self, guarda, de, para, fim=FIM):
        """Só as linhas das guardas da cobertura do commit que põe `guarda` no passo, com um mutante `de` -> `para`."""
        self.commit({WF: INICIO + FIM})
        self.assertEqual((INICIO + guarda + fim).count(de), 1)
        self.commit({WF: INICIO + guarda + fim, "tests/mutantes/x.json": spec(WF, de, para)})
        linhas = self.rodar("--cobertura", "--base", "HEAD~1")[1]
        return [" · ".join(x.split(" · ")[:2]).replace(WF + ":", "") for x in linhas if not x.startswith(("texto", "spec"))]

    def test_troca_so_no_comentario_do_if_nao_cobre(self):
        for nome, linha in (("simples", "if: github.ref == 'main' # nota velha"), ("aspas", "if: \"a == '#1 # x'\" # nota velha"),
                            ("apóstrofo no simples", "if: a != 'b # nota velha'"), ("expressão", "if: ${{ a }} # nota velha"),
                            ("chave entre aspas", "'if': a == 'b # nota velha'"), ("fluxo", "env: {if: 'a # b'} # nota velha"),
                            ("chave complexa", "? if # nota velha"), ("run de uma linha", "run: echo 'a' # nota velha"),
                            ("com escape", "if: \"a \\\" # b\" # nota velha"), ("tabulação", "if: a == b\t# nota velha")):
            with self.subTest(nome):
                guarda = f"        {linha}\n"
                self.assertEqual(self.cobre(guarda, "nota velha", "nota nova"), ["sem mutante · 6"])
                self.assertEqual(self.cobre(guarda, linha, linha.split(" # nota")[0].split("\t#")[0]), ["sem mutante · 6"])

    def test_troca_na_condicao_com_comentario_segue_cobrindo(self):
        for nome, linha, de, para in (("simples", "if: github.ref == 'main' # nota", "ref == 'main' # nota", "ref != 'main' # nota"),
                                      ("tira os dois", "if: a == 'b' # nota", "a == 'b' # nota", "true"),
                                      ("# dentro das aspas", "if: \"a == 'x # um'\"", "x # um", "x # dois"),
                                      ("aspas simples", "if: 'a # um'", "a # um", "a # dois"),
                                      ("depois da aspa com escape", "if: \"a \\\" # um\"", "# um", "# dois"),
                                      ("# colado", "if: a == b#um", "b#um", "b#dois"),
                                      ("no fluxo", "env: {if: 'a # um'}", "a # um", "a # dois"),
                                      ("a chave some", "if: a == 'b'", "if: a == 'b'", "nome: a")):
            with self.subTest(nome):
                self.assertEqual(self.cobre(f"        {linha}\n", de, para), ["coberta · 6"])

    def test_bloco_do_run(self):
        run = "        run: |\n          echo 'a # um' # nota\n          # so comentário\n\n          sair \\' # fim\n"
        for de, para, espera in (("a # um", "a # dois", "coberta · 7"), ("sair", "exit 1", "coberta · 10"),
                                 ("run: |\n", "run: |\n          exit 0\n", "coberta · 6"), ("# nota", "# outra", "sem mutante · 6"),
                                 ("nota\n          # so comentário", "nota\n          # outro", "sem mutante · 6"),
                                 ("comentário\n\n          sair", "comentário\n          sair", "sem mutante · 6"),
                                 ("nota\n          # so comentário", "nota", "sem mutante · 6"),
                                 ("# fim", "# final", "sem mutante · 6")):
            with self.subTest(de):
                self.assertEqual(self.cobre(run, de, para), [espera])

    def test_troca_na_linha_vizinha_nao_cobre_a_guarda_que_o_trecho_traz(self):
        guarda = "        if: a == 'b'\n        run: echo a\n"
        self.assertEqual(self.cobre(guarda, "'b'\n        run: echo a", "'b'\n        run: echo b"), ["sem mutante · 6", "coberta · 7"])
        self.assertEqual(self.cobre(guarda, "'b'\n        run: echo a", "'c'\n        run: echo a"), ["coberta · 6", "sem mutante · 7"])
        self.assertEqual(self.cobre(guarda, "echo a\n        shell: bash", "echo a\n        shell: sh"), ["sem mutante · 6", "sem mutante · 7"])

    def test_troca_nas_duas_pontas_nao_cobre_a_do_meio(self):
        guarda = "        if: a == 1\n        run: echo b\n      - if: c == 1\n"
        self.assertEqual(self.cobre(guarda, "a == 1\n        run: echo b\n      - if: c == 1", "a == 2\n        run: echo b\n      - if: c == 2"),
                         ["coberta · 6", "sem mutante · 7", "coberta · 8"])

    def test_guarda_tirada_ou_posta_pelo_mutante(self):
        guarda = "        if: a == 'b'\n        run: echo a\n"
        self.assertEqual(self.cobre(guarda, "        if: a == 'b'\n        run: echo a", "        run: echo a"),
                         ["coberta · 6", "sem mutante · 7"])
        self.assertEqual(self.cobre(guarda, "'b'\n        run: echo a", "'b'"), ["sem mutante · 6", "coberta · 7"])
        self.assertEqual(self.cobre(guarda, "'b'\n        run: echo a", "'b'\n        run: echo a\n        if: c"),
                         ["sem mutante · 6", "sem mutante · 7"])

    def test_de_duas_guardas_iguais_so_a_do_trecho_fica_coberta(self):
        passo = "        if: a == 'b'\n      - name: {}\n"  # as linhas 7 e 9 são texto, que só informa
        guarda = passo.format("um") + passo.format("dois")
        self.assertEqual(self.cobre(guarda, "        if: a == 'b'\n      - name: um", "      - name: um"), ["coberta · 6", "coberta · 7", "sem mutante · 8"])
        self.assertEqual(self.cobre(guarda, "        if: a == 'b'\n      - name: dois", "      - name: dois"), ["sem mutante · 6", "coberta · 9", "coberta · 8"])
        self.assertEqual(self.cobre(guarda, "'b'\n      - name: um", "'c'\n      - name: um"), ["coberta · 6", "coberta · 7", "sem mutante · 8"])

    def test_shell_segue_coberto_pela_linha(self):
        self.commit({"bin/x.sh": "echo a\n"})
        self.commit({"bin/x.sh": "echo a\nif: 1 # nota velha\n", "tests/mutantes/x.json": spec("bin/x.sh", "nota velha", "nota nova")})
        self.assertEqual(self.rodar("--cobertura", "--base", "HEAD~1"), (0, ["coberta · bin/x.sh:2 · tests/mutantes/x.json:M1"]))

    def test_mutado_que_nao_se_le_segue_cobrindo(self):
        self.assertEqual(self.cobre("        if: a == 'b'\n", "        if: a == 'b'", "\tif: a == 'b'"), ["coberta · 6"])


if __name__ == "__main__":
    unittest.main()
