"""v052 E900.1223 (MUTANTE-DEFEITOS-TRIADOS, decisão do dono de 30/12, item 1): três recusas do `forge-mutante` que não eram
falha de teste. Cada caso tem o controle da recusa vizinha, que continua. Repositórios descartáveis; `python -I`, ambiente limpo."""
import json
import os
import re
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
LIB = "def f(x):\n    return x > 10\n"
MOTIVO = "o ramo saiu junto com o modo antigo, sem guarda"


def spec(arquivo="lib.py", de="x > 10", pedido="x", isentas=()):
    return json.dumps({"pedido": pedido, "isentas": list(isentas), "mutantes": [
        {"id": "M1", "guarda": "limite", "arquivo": arquivo, "de": de, "para": "x >= 10", "testes": ["tests.test_lib.T.test_a"]}]})


class TresCasos(unittest.TestCase):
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
        self.commit({"lib.py": LIB, "tests/test_lib.py":
                     "import unittest\nclass T(unittest.TestCase):\n    def test_a(self):\n        pass\n"})

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.dir, env=self.env, capture_output=True, text=True, check=True).stdout

    def commit(self, arquivos):
        """Grava e commita; devolve o commit de antes (o `--base` do que entrou agora)."""
        for nome, texto in arquivos.items():
            alvo = self.dir / nome
            alvo.parent.mkdir(parents=True, exist_ok=True)
            alvo.write_text(texto, encoding="utf-8")
        self.git("add", "--", *arquivos)
        self.git("commit", "-q", "-m", "x")
        return self.git("rev-list", "-2", "HEAD").split()[-1]

    def rodar(self, *args):
        """(código, linhas do stdout sem a `base=`, stderr)."""
        r = subprocess.run([sys.executable, "-I", str(FERRAMENTA), *args], cwd=self.dir, env=self.env, capture_output=True,
                           text=True, timeout=60)
        return r.returncode, [x for x in r.stdout.splitlines() if not x.startswith("base=")], r.stderr

    # caso 1 (I2312-1932): o arquivo de avaliação é teste
    def test_avaliacao_nao_e_cobrada_na_cobertura_e_o_codigo_ao_lado_e(self):
        guarda = "def g(x):\n    if x > 77:\n        return 1\n"
        base = self.commit({"tests/evals/test_x.py": guarda})
        self.assertEqual(self.rodar("--cobertura", "--base", base)[:2], (0, []))
        base = self.commit({"evals/x.py": guarda, "tests/apoio_x.py": guarda})  # controle: fora de tests/evals/, cobra
        self.assertEqual(self.rodar("--cobertura", "--base", base)[:2],
                         (1, ["sem mutante · evals/x.py:2 · x > 77", "sem mutante · tests/apoio_x.py:2 · x > 77"]))

    def test_avaliacao_nao_e_alvo_de_mutacao_e_o_codigo_ao_lado_e(self):
        self.commit({"tests/evals/test_x.py": LIB, "tests/apoio_x.py": LIB, "tests/mutantes/x.json": spec("tests/evals/test_x.py")})
        codigo, _, erro = self.rodar("--conferir", "--todas")
        self.assertEqual(codigo, 2)
        self.assertIn("M1: arquivo de teste não se muta", erro)
        self.commit({"tests/mutantes/x.json": spec("tests/apoio_x.py")})
        self.assertEqual(self.rodar("--conferir", "--todas")[0], 0)

    def test_modulo_comum_da_pasta_de_avaliacao_segue_codigo(self):
        guarda = "def g(x):\n    if x > 77:\n        return 1\n"
        base = self.commit({"tests/evals/__init__.py": guarda, "tests/evals/apoio.py": guarda})
        self.assertEqual(self.rodar("--cobertura", "--base", base)[:2], (1, ["sem mutante · tests/evals/apoio.py:2 · x > 77"]))
        self.commit({"tests/evals/apoio.py": LIB, "tests/mutantes/x.json": spec("tests/evals/apoio.py")})
        self.assertEqual(self.rodar("--conferir", "--todas")[0], 0)

    # caso 2 (ISENTA-NOME-CURTO, I2312-0192): a condição curta apagada
    def apagar(self, antes, *trechos, depois="z = 0\n"):
        """Tipos de linha da cobertura do commit que troca `antes` por `depois`, com uma isenta por trecho."""
        self.commit({"curto.py": antes})
        isentas = [{"arquivo": "curto.py", "trecho": t, "motivo": MOTIVO} for t in trechos]
        base = self.commit({"curto.py": depois, "tests/mutantes/x.json": spec(isentas=isentas)})
        codigo, linhas, self.erro = self.rodar("--cobertura", "--base", base)
        return codigo, [" · ".join(x.split(" · ")[:2]) for x in linhas if not x.startswith("spec ")]

    def test_condicao_curta_apagada_aceita_a_isenta_com_o_trecho_que_a_contem(self):
        self.assertEqual(self.apagar("a = 1\nz = 'sim' if m else 'não'\n", "'sim' if m else"), (0, ["isenta · curto.py:2(base)"]))

    def test_condicao_curta_sem_isenta_que_a_contenha_segue_apagada(self):
        velha = "isenta velha · tests/mutantes/x.json: curto.py"
        curta = "z = 'sim' if m else 'não'\n"
        for nome, antes, trecho in (("trecho ao lado", curta, "else 'não'"), ("começa depois do nó", curta, " else 'não'\n"),
                                    ("trecho repetido", curta + "# " + curta, "'sim' if m else"),
                                    ("trecho ausente", curta, "'sim' if outro else"),
                                    ("sete no nó, só parte", "z = 'sim' if abc.dez else 'não'\n", "'sim' if abc.d")):
            with self.subTest(nome):
                self.assertEqual(self.apagar(antes, trecho), (1, ["apagada · curto.py:1(base)", velha]))
        with self.subTest("sem isenta"):
            self.assertEqual(self.apagar(curta), (1, ["apagada · curto.py:1(base)"]))

    def test_condicao_de_oito_caracteres_segue_pedindo_o_trecho_dentro_dela(self):
        antes = "z = 'sim' if abcd.efg else 'não'\n"
        self.assertEqual(self.apagar(antes, "'sim' if abcd.efg else"),
                         (1, ["apagada · curto.py:1(base)", "isenta velha · tests/mutantes/x.json: curto.py"]))
        self.assertEqual(self.apagar(antes, "abcd.efg"), (0, ["isenta · curto.py:1(base)"]))

    def test_isenta_da_condicao_curta_cobre_uma_so(self):
        codigo, linhas = self.apagar("y = ('a' if p else 'b'), ('c' if q else 'd')\n", "'a' if p else 'b'), ('c' if q else")
        self.assertEqual((codigo, sorted(x.split(" · ")[0] for x in linhas)), (1, ["apagada", "isenta"]))

    def test_condicao_curta_nova_ou_apagada_duas_vezes_nao_ganha_a_isencao(self):
        velha = "isenta velha · tests/mutantes/x.json: curto.py"
        curta = "z = 'sim' if m else 'não'\n"
        self.assertEqual(self.apagar("z = 0\n", "'sim' if m else", depois=curta), (1, ["sem mutante · curto.py:1", velha]))
        self.assertEqual(self.apagar(curta + "y = 'a' if m else 'b'\n", "'sim' if m else 'não'"), (1, ["apagada · curto.py:1(base)", velha]))

    def test_nome_curto_repetido_so_a_isenta_da_que_saiu_vale(self):
        """Sondas S1 e S2 da segurança (E900.1247): a 2.ª sai e a 1.ª fica intocada."""
        primeira, segunda = "if m:\n    log()\n", "if m:\n    nega()\n"
        antes, depois = primeira + "y = 0\n" + segunda, primeira + "y = 0\nnega()\n"
        self.assertEqual(self.apagar(antes, primeira, depois=depois),
                         (1, ["apagada · curto.py:4(base)", "isenta velha · tests/mutantes/x.json: curto.py"]))
        self.assertEqual(self.apagar(antes, segunda, depois=depois), (0, ["isenta · curto.py:4(base)"]))

    def test_nome_curto_com_duas_copias_tocadas_nao_aceita_isenta(self):
        """Sondas S1 e S2 da segurança (E900.1273) e vizinhas: a 2.ª sai e o diff também toca a 1.ª; qual saiu é palpite."""
        log, nega, meio = "if m:\n    log()\n", "if m:\n    nega()\n", "a = 1\nb = 2\nc = 3\n"
        for nome, primeira, segunda, antes, depois, novas in (
                ("mesmo trecho", "x = 1 if m else 2", "y = 1 if m else 9", "x = 1 if m else 2\ny = 1 if m else 9\n",
                 "x = 3 if m else 2\ny = 1\n", []),
                ("movida", log, nega, log + meio + nega + meio, meio + "nega()\n" + meio + log, []),
                ("na linha mexida", "z = 1 if m else 2\n", nega, "z = 1 if m else 2\ny = 0\n" + nega,
                 "z = 3 if m else 2\ny = 0\nnega()\n", []),
                ("editada", log, nega, log + "y = 0\n" + nega, "if m or n:\n    log()\ny = 0\nnega()\n", ["sem mutante · curto.py:1"]),
                ("curta só no fonte", "x = 1 if m>1e9 else 2", "y = 1 if m>1e9 else 9",  # o unparse passa de 8
                 "x = 1 if m>1e9 else 2\ny = 1 if m>1e9 else 9\n", "x = 3 if m>1e9 else 2\ny = 1\n", [])):
            for quem, trecho in (("da que ficou", primeira), ("da que saiu", segunda)):
                with self.subTest(nome, isenta=quem):
                    self.assertEqual(self.apagar(antes, trecho, depois=depois),
                                     (1, [*novas, "apagada · curto.py:1(base)", "isenta velha · tests/mutantes/x.json: curto.py"]))

    def test_nome_curto_repetido_na_duvida_de_qual_saiu_nao_aceita_isenta(self):
        """Sondas S1 a S3 da segurança (E900.1304) e outras passagens da mesma conta: o diff não toca a que saiu, ou a que
        ficou muda. Cada isenta casaria com a cópia mostrada."""
        log, nega, meio = "if m:\n    log()\n", "if m:\n    nega()\n", "a = 1\nb = 2\nc = 3\n"
        texto = '"""\n' + nega + '"""\n'  # só insere as aspas: a condição sai sem linha tocada
        curta, longa = "x = 1 if not okay else 2\n", "y = 1 if not (okay) else 2\n"
        partida = "if not (\n\n        okay):\n    log()\n"
        for nome, antes, trecho, depois, linha in (
                ("S1: a 2.ª vira texto", log + meio + nega, log, log + meio + texto, 1),
                ("S2: idem, a 1.ª na linha mexida", "x = 1 if m else 2\n" + meio + nega, "x = 1 if m else 2",
                 "x = 3 if m else 2\n" + meio + texto, 1),
                ("S3: a mostrada é longa e a que saiu, curta", curta + meio + longa + meio + curta.replace("x", "w"), "not (okay)",
                 curta + meio + longa.replace("1", "3") + meio + "w = 1\n", 5),
                ("a 1.ª só perde a linha em branco de dentro", partida + meio + "if not okay:\n    nega()\n", "not (\n\n        okay)",
                 partida.replace("\n\n", "\n") + meio + '"""\nif not okay:\n    nega()\n"""\n', 1),
                ("a 1.ª sai e o corpo da 2.ª muda", log + nega, nega, "log()\n" + nega.replace("()", "(2)"), 3),
                ("a que ficou é igual à que saiu", log + log + "fim()\n", log + "fim()", "log()\n" + log + "fim(2)\n", 3),
                ("a 1.ª sai e a 2.ª muda de lugar", log + meio + nega + meio, log, "log()\n" + meio + meio + nega, 1)):
            with self.subTest(nome):
                self.assertEqual(self.apagar(antes, trecho, depois=depois),
                                 (1, [f"apagada · curto.py:{linha}(base)", "isenta velha · tests/mutantes/x.json: curto.py"]))

    def test_nome_curto_sem_duvida_de_qual_saiu_segue_aceitando_a_isenta(self):
        log, nega, meio = "if m:\n    log()\n", "if m:\n    nega()\n", "a = 1\nb = 2\nc = 3\n"
        for nome, antes, depois, linha in (
                ("cópia única que vira texto", nega, '"""\n' + nega + '"""\n', 1),
                ("a 3.ª de quatro, com outra condição antes", "if n:\n    sobe()\n" + log + meio + log + meio + nega + meio + log,
                 "if n:\n    sobe()\n" + log + meio + log + meio + "nega()\n" + meio + log, 13),
                ("a função da que ficou muda de nome", "def f(m):\n    if m:\n        log()\n" + meio + nega,
                 "def g(m):\n    if m:\n        log()\n" + meio + "nega()\n", 7)):
            antes, trecho, depois = (x.replace("nega", f"nega_{linha}") for x in (antes, nega, depois))  # a isenta já na base não vale
            with self.subTest(nome):
                self.assertEqual(self.apagar(antes, trecho, depois=depois), (0, [f"isenta · curto.py:{linha}(base)"]))

    def test_na_duvida_de_qual_saiu_a_recusa_diz_o_que_fazer(self):
        """Sondas do A3 do QA (E900.1352): nenhum trecho resolve, e só com isenta no arquivo o aviso interessa."""
        log, nega, meio = "if m:\n    log()\n", "if m:\n    nega()\n", "a = 1\nb = 2\nc = 3\n"
        aviso = ("(base): condição curta repetida sem como saber qual saiu não aceita isenta: se outra cópia mudou, faça essa "
                 "mudança em outro PR; se são iguais, diferencie-as num PR antes\n")
        editada = (log + meio + nega, log.replace("()", "(2)") + meio + "nega()\n")
        for nome, (antes, depois), trecho in (("sai a 2.ª e o corpo da 1.ª muda", editada, nega),
                                              ("sai uma de duas iguais", (log + meio + log, log + meio + "log()\n"), meio + log)):
            with self.subTest(nome):
                codigo, linhas = self.apagar(antes, trecho, depois=depois)
                self.assertEqual((codigo, linhas[0].split(":")[0], linhas[1:]),
                                 (1, "apagada · curto.py", ["isenta velha · tests/mutantes/x.json: curto.py"]))
                self.assertRegex(self.erro, r"(?m)^forge-mutante: curto\.py:\d+" + re.escape(aviso))
        with self.subTest("sem dúvida"):
            self.assertEqual(self.apagar(log + meio + nega, nega, depois=log + meio + "nega()\n")[0], 0)
            self.assertNotIn(aviso, self.erro)
        with self.subTest("a isenta é de outro arquivo"):
            self.commit({"curto.py": editada[0]})
            isentas = [{"arquivo": "lib.py", "trecho": nega, "motivo": MOTIVO}]
            base = self.commit({"curto.py": editada[1], "tests/mutantes/x.json": spec(isentas=isentas)})
            codigo, linhas, erro = self.rodar("--cobertura", "--base", base)
            self.assertEqual((codigo, linhas[-1].split(":")[0]), (1, "isenta velha · tests/mutantes/x.json"))
            self.assertNotIn(aviso, erro)

    def test_condicao_longa_com_duas_copias_tocadas_segue_aceitando_a_isenta(self):
        self.assertEqual(self.apagar("x = 1 if abcd.efg else 2\ny = 1 if abcd.efg else 9\n", "abcd.efg",
                                     depois="x = 3 if abcd.efg else 2\ny = 1\n"), (0, ["isenta · curto.py:1(base)"]))

    # caso 3 (I2312-0886, CONFERIR-TODAS-RUIDO-DE-ID-REPETIDO): só colide quem roda junto
    def test_specs_do_pedido_que_nao_rodam_juntas_podem_repetir_o_id(self):
        self.commit({"tests/mutantes/x-a.json": spec()})
        base = self.commit({"tests/mutantes/x-b.json": spec()})
        self.assertEqual(self.rodar("--conferir", "--base", base)[:2], (0, ["conferidas: o trecho de cada spec do diff está no lugar"]))
        self.assertEqual(self.rodar("--conferir", "--todas")[:2], (0, ["conferidas: 2 specs, o trecho de cada mutante no lugar"]))

    def test_na_mesma_rodada_o_id_repetido_segue_recusado(self):
        nomes = ("tests/mutantes/x-a.json", "tests/mutantes/x-b.json")
        base = self.commit({n: spec() for n in nomes})  # as duas no diff
        repetido = "{}: id de mutante repetido: M1 (também em {})"
        self.assertEqual(self.rodar("--conferir", "--base", base)[:2],
                         (1, [repetido.format(*nomes), repetido.format(*reversed(nomes))]))
        codigo, _, erro = self.rodar(*nomes)
        self.assertEqual(codigo, 2)
        self.assertIn("id de mutante repetido entre as specs: M1", erro)
        parte = "tests/mutantes/x-a-2.json"  # a outra parte da mesma spec, com a primeira fora do diff
        base = self.commit({parte: spec()})
        self.assertEqual(self.rodar("--conferir", "--base", base)[:2], (1, [repetido.format(parte, nomes[0])]))
        self.assertEqual(self.rodar("--conferir", "--todas")[:2],
                         (1, [repetido.format(parte, nomes[0]), repetido.format(nomes[0], parte)]))


if __name__ == "__main__":
    unittest.main()
