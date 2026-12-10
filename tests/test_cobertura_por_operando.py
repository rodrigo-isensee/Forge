"""MUTANTE-COBERTURA-POR-OPERANDO (v049 E1.1348): testes antes do código do `bin/forge-mutante --cobertura`.

P1a (v049 E1.1382, PR 1385): o teto soma os operandos de `and`/`or` e a `condicoes` usa a árvore que recebe (`Preparo`).

Desenho E1.1333 (P1: a condição sem par na base pede uma troca por operando de `and`/`or`; P2: a editada, só pelos
operandos novos) e ataques E1.1339 (A1 par-escudo e divergência --cobertura x catraca, A2 troca que cruza 2 operandos,
A3 teto, custo e cache pelo texto). Cada teste diz se cai na base (prova do aperto) ou se é guarda (verde na base e
depois: fixa a fronteira que o código novo não pode quebrar).

E1.1372: o desenho ajustado E1.1360 (crédito pelo ast nível a nível, por nó da condição) pede R6, S-A2d, S-A2e, S-A2f,
S-A1c, S-A3d e S-A3e; os ataques E1.1366 pedem A1b (pares em duas condições), A6 (o operador que absorve o vizinho) e
A7 (duas trocas na 2.ª cópia de `x or x`).
"""
import ast
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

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
EQUIVALENTE = "a troca não muda o que o teste observa neste ramo"


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, env=AMBIENTE, capture_output=True, text=True, check=True).stdout


def mutante(ident, de, para, arquivo="lib.py", **extra):
    return {"id": ident, "guarda": "g", "arquivo": arquivo, "de": de, "para": para,
            "testes": ["tests.test_lib.T.test_borda"], **extra}


def condicao(texto):
    """O lib.py do head: a condição na linha 2."""
    return f"x = 1\nif {texto}:\n    x = 2\n"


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

    @staticmethod
    def sem(operando, linha=2):
        return f"sem mutante · lib.py:{linha} · operando {operando}"

    def operandos_citados(self, linhas):
        return [x for x in linhas if " · operando " in x]


class CondicaoNova(Repositorio):
    """P1: a condição sem par na base pede, para cada operando, uma troca que cruze só ele."""

    def test_operando_novo_sem_mutante_numa_condicao_com_mutante_sai_1(self):  # T1, o caso do cartão (#974); cai na base
        rc, linhas, _ = self.cobertura(condicao("aaa > 100 or bbb_flag"), mutante("M1", "if aaa > 100 or", "if aaa > 1000 or"))
        self.assertEqual(rc, 1, linhas)
        self.assertIn(self.sem("bbb_flag"), linhas)
        self.assertNotIn(self.sem("aaa > 100"), linhas)

    def test_troca_da_condicao_inteira_nao_cobre_operando(self):  # T2 e A2; cai na base
        rc, linhas, _ = self.cobertura(condicao("aaa > 100 or bbb_flag"), mutante("M1", "if aaa > 100 or bbb_flag:", "if True:"))
        self.assertEqual(rc, 1, linhas)
        self.assertIn(self.sem("aaa > 100"), linhas)
        self.assertIn(self.sem("bbb_flag"), linhas)

    def test_troca_so_do_operador_nao_cobre_operando(self):  # T3; cai na base
        rc, linhas, _ = self.cobertura(condicao("aaa > 100 or bbb_flag"),
                                       mutante("M1", "aaa > 100 or bbb_flag", "aaa > 100 and bbb_flag"))
        self.assertEqual(rc, 1, linhas)
        self.assertIn(self.sem("aaa > 100"), linhas)
        self.assertIn(self.sem("bbb_flag"), linhas)

    def test_bool_aninhado_conta_cada_folha(self):  # T4 (G1); cai na base
        rc, linhas, _ = self.cobertura(condicao("aaa > 1 and (bbb_flag or ccc_flag)"),
                                       mutante("M1", "if aaa > 1 and", "if aaa > 2 and"),
                                       mutante("M2", "(bbb_flag or", "(bbb_flog or"))
        self.assertEqual(rc, 1, linhas)
        self.assertEqual(self.operandos_citados(linhas), [self.sem("ccc_flag")])

    def test_operando_so_com_equivalente_sai_so_equivalente(self):  # T5 (G6); cai na base
        rc, linhas, _ = self.cobertura(condicao("aaa > 100 or bbb_flag"),
                                       mutante("M1", "if aaa > 100 or", "if aaa > 1000 or"),
                                       mutante("M2", "or bbb_flag:", "or bbb_flog:", equivalente=EQUIVALENTE))
        self.assertEqual(rc, 1, linhas)
        self.assertTrue(any(x.startswith("só equivalente · lib.py:2 · operando bbb_flag") for x in linhas), linhas)
        self.assertFalse(any("operando aaa > 100" in x for x in linhas), linhas)

    def test_soma_de_operandos_acima_do_teto_sai_2(self):  # T6 e S-A3a (G7); 5001 cai na base, 5000 é guarda
        teto = self.f.MAXIMO_DE_CONDICOES
        for total, esperado in ((teto + 1, 2), (teto, 1)):
            with self.subTest(operandos=total):
                git(self.dir, "reset", "-q", "--hard", self.base)
                grande = " or ".join(f"a{n}" for n in range(total - 2))  # 2 condições de um operando cada completam a soma
                rc, linhas, erro = self.cobertura(f"if {grande}:\n    x = 2\nif bb0:\n    x = 3\nif bb1:\n    x = 4\n")
                self.assertEqual(rc, esperado, erro + "\n".join(linhas[:3]))

    # Guardas (verdes na base e depois): o idioma da casa segue cobrindo o seu operando.
    def test_apagar_operando_com_o_or_cobre_so_ele(self):  # R1 e S-A2c (M1/M2 de v0481-s1-gancho); guarda
        rc, linhas, _ = self.cobertura(condicao("aaa_flag or bbb_limite"),
                                       mutante("M1", "if aaa_flag or bbb_limite:", "if bbb_limite:"),
                                       mutante("M2", "if aaa_flag or bbb_limite:", "if aaa_flag:"))
        self.assertEqual((rc, self.operandos_citados(linhas)), (0, []), linhas)

    def test_apagar_operando_de_sufixo_igual_ao_do_outro_cobre_so_ele(self):  # R1 com o deslizamento; guarda
        # `if aaa_flag:` desliza de p=6 (corta `_flag or bbb`, cruza os dois) a p=11 (corta ` or bbb_flag`): pelo ast,
        # só `bbb_flag` sai. A correção (b) do A2 ("todo alinhamento no mesmo operando") reprovaria este idioma.
        rc, linhas, _ = self.cobertura(condicao("aaa_flag or bbb_flag"),
                                       mutante("M1", "if aaa_flag or bbb_flag:", "if bbb_flag:"),
                                       mutante("M2", "if aaa_flag or bbb_flag:", "if aaa_flag:"))
        self.assertEqual((rc, self.operandos_citados(linhas)), (0, []), linhas)

    def test_insercao_na_borda_do_operando_cobre_so_ele(self):  # R2 (G2, G4); guarda
        casos = {"not no começo e + 1 no fim": ("aaa_limite > 100 or bbb_limite > 7",
                                                 ("if aaa_limite > 100 or", "if not aaa_limite > 100 or"),
                                                 ("or bbb_limite > 7:", "or bbb_limite > 7 + 1:")),
                 "and False colado": ("aaa_limite > 100 or bbb_limite > 7",
                                      ("if aaa_limite > 100 or", "if aaa_limite > 100 and False or"),
                                      ("or bbb_limite > 7:", "or bbb_limite > 7 and False:"))}
        for nome, (texto, (de1, para1), (de2, para2)) in casos.items():
            with self.subTest(nome):
                git(self.dir, "reset", "-q", "--hard", self.base)
                rc, linhas, _ = self.cobertura(condicao(texto), mutante("M1", de1, para1), mutante("M2", de2, para2))
                self.assertEqual((rc, self.operandos_citados(linhas)), (0, []), linhas)

    def test_not_e_folha_inteira(self):  # R6 (G2: o `not` do lado do head); guarda
        rc, linhas, _ = self.cobertura(condicao("aaa_flag or not bbb_flag"),
                                       mutante("M1", "or not bbb_flag:", "or bbb_flag:"),
                                       mutante("M2", "if aaa_flag or", "if aaa_flog or"))
        self.assertEqual((rc, self.operandos_citados(linhas)), (0, []), linhas)

    def test_condicao_sem_boolop_segue_como_hoje(self):  # R3; guarda
        rc, linhas, _ = self.cobertura(condicao("aaa > 100"), mutante("M1", "x = 2", "x = 3", arquivo="outro.py"))
        self.assertEqual((rc, linhas), (1, ["sem mutante · lib.py:2 · aaa > 100"]))
        git(self.dir, "reset", "-q", "--hard", self.base)
        rc, linhas, _ = self.cobertura(condicao("aaa > 100"), mutante("M1", "if aaa > 100:", "if aaa > 1000:"))
        self.assertEqual((rc, linhas), (0, [f"coberta · lib.py:2 · {SPEC}:M1 · declarado, não provado"]))

    def test_mutante_de_outro_arquivo_nao_credita_e_sem_cobrir_sai_a_condicao_inteira(self):  # E1.1418; cai na base
        # O `de` do M2 está no lib.py, mas o mutante é do outro.py: não credita `bbb_flag`.
        rc, linhas, _ = self.cobertura(condicao("aaa_flag or bbb_flag"), mutante("M1", "if aaa_flag or", "if aaa_flog or"),
                                       mutante("M2", "or bbb_flag:", "or bbb_flog:", arquivo="outro.py"))
        self.assertEqual((rc, self.operandos_citados(linhas)), (1, [self.sem("bbb_flag")]), linhas)
        git(self.dir, "reset", "-q", "--hard", self.base)  # sem mutante que cubra: a linha da condição inteira, como hoje
        rc, linhas, _ = self.cobertura(condicao("aaa_flag or bbb_flag"), mutante("M1", "x = 2", "x = 3", arquivo="outro.py"))
        self.assertEqual((rc, linhas), (1, ["sem mutante · lib.py:2 · aaa_flag or bbb_flag"]))

    def test_condicao_sem_and_or_segue_pelo_piso_mesmo_sem_credito(self):  # R3 com a contagem mudada; guarda
        rc, linhas, _ = self.cobertura("x = 1\ny = aaa_limite > 100\n",
                                       mutante("M1", "y = aaa_limite > 100", "y = aaa_limite + 100"))
        self.assertEqual((rc, linhas), (0, [f"coberta · lib.py:2 · {SPEC}:M1 · declarado, não provado"]))

    def test_isenta_da_condicao_libera_todos_os_operandos(self):  # R4; guarda
        isenta = {"arquivo": "lib.py", "trecho": "aaa > 100 or", "motivo": "ramo sem teste possível neste ambiente"}
        rc, linhas, _ = self.cobertura(condicao("aaa > 100 or bbb_flag"), mutante("M1", "x = 2", "x = 3", arquivo="outro.py"),
                                       isentas=[isenta])
        self.assertEqual((rc, linhas), (0, [f"isenta · lib.py:2 · {isenta['motivo']}"]))


class TrocaLarga(Repositorio):
    """A2: cada troca credita no máximo um operando; a inserção entre operandos não credita nenhum."""

    def test_disjunto_inserido_entre_operandos_nao_cobre_nenhum(self):  # S-A2a: desliza de p=8 a p=12; cai na base
        rc, linhas, _ = self.cobertura(condicao("aaa_flag or bbb_flag"),
                                       mutante("M1", "aaa_flag or bbb_flag", "aaa_flag or xxx or bbb_flag"))
        self.assertEqual(rc, 1, linhas)
        self.assertIn(self.sem("aaa_flag"), linhas)
        self.assertIn(self.sem("bbb_flag"), linhas)
        self.assertIn(f"por quê · lib.py:2 · {SPEC}:M1 · a troca não tira operando", linhas)  # E1.1418

    def test_operador_e_operando_trocados_juntos_nao_cobrem(self):  # S-A2d (G4); cai na base
        rc, linhas, _ = self.cobertura(condicao("aaa > 100 or bbb_flag"), mutante("M1", "aaa > 100 or", "aaa > 1000 and"))
        self.assertEqual(rc, 1, linhas)
        self.assertIn(self.sem("aaa > 100"), linhas)
        self.assertIn(self.sem("bbb_flag"), linhas)

    def test_operando_trocado_por_dois_nao_cobre(self):  # S-A2e (G13); cai na base
        rc, linhas, _ = self.cobertura(condicao("aaa_flag or bbb_flag"),
                                       mutante("M1", "aaa_flag or", "xxx_flag or yyy_flag or"),
                                       mutante("M2", "or bbb_flag:", "or bbb_flog:"))
        self.assertEqual(rc, 1, linhas)
        self.assertEqual(self.operandos_citados(linhas), [self.sem("aaa_flag")])

    def test_duas_trocas_na_mesma_copia_nao_cobrem_a_outra(self):  # S-A2f (G14: crédito ao nó, não ao texto); cai na base
        rc, linhas, _ = self.cobertura(condicao("aaa_flag and (bbb_flag or aaa_flag)"),
                                       mutante("M1", "if aaa_flag and", "if aaa_flog and"),
                                       mutante("M2", "if aaa_flag and", "if not aaa_flag and"),
                                       mutante("M3", "(bbb_flag or", "(bbb_flog or"))
        self.assertEqual(rc, 1, linhas)
        self.assertEqual(self.operandos_citados(linhas), [self.sem("aaa_flag")])

    def test_troca_do_operador_que_absorve_o_vizinho_nao_cobre(self):  # A6 (janela pareada por posição); cai na base
        # `or bbb_flag or` -> `or bbb_flag and` faz `Or[aaa, And[bbb, ccc]]`: tira 2 folhas, mas `ccc_flag` começa um byte
        # depois do `de` e a janela por toque o deixa de fora. A variante à esquerda já tira 2 pela janela do desenho.
        casos = {"absorve à direita": ("or bbb_flag or", "or bbb_flag and"),
                 "absorve à esquerda": ("bbb_flag or ccc_flag:", "bbb_flag + ccc_flag:")}
        for nome, (de, para) in casos.items():
            with self.subTest(nome):
                git(self.dir, "reset", "-q", "--hard", self.base)
                rc, linhas, _ = self.cobertura(condicao("aaa_flag or bbb_flag or ccc_flag"), mutante("M1", de, para))
                self.assertEqual(rc, 1, linhas)
                self.assertEqual(self.operandos_citados(linhas),
                                 [self.sem("aaa_flag"), self.sem("bbb_flag"), self.sem("ccc_flag")])

    def test_duas_trocas_na_segunda_copia_nao_cobrem_a_primeira(self):  # A7 (2+ candidatos de mesmo dump); cai na base
        # O `de` do M2 começa no byte em que o do M1 termina; com a borda inclusiva, as duas trocas tocam só a 2.ª cópia.
        rc, linhas, _ = self.cobertura(condicao("aaa_flag or aaa_flag"),
                                       mutante("M1", "or aaa_flag:", "or not aaa_flag:"),
                                       mutante("M2", " or aaa_flag:", " or aaa_flog:"))
        self.assertEqual(rc, 1, linhas)
        self.assertEqual(self.operandos_citados(linhas), [self.sem("aaa_flag")])

    def test_troca_que_casa_duas_copias_credita_uma_so(self):  # S-A2b: `aa_flag or aa_flag` -> `aa_flag`; cai na base
        rc, linhas, _ = self.cobertura(condicao("aa_flag or aa_flag"), mutante("M1", "aa_flag or aa_flag", "aa_flag"))
        self.assertEqual(rc, 1, linhas)
        self.assertIn(self.sem("aa_flag"), linhas)

    # E1.1418 (P1b): os ramos da `sai` e da `operandos_sem_credito` que nenhum teste acima mata.
    def test_apagar_grupo_inteiro_nao_cobre_e_so_quem_toca_diz_por_que(self):  # cai na base
        # Apagar `(bbb_flag and ccc_flag)` tira 2 folhas de uma vez; o M3, de fora da condição, não entra no `por quê`.
        lib = "x = 1\nif aaa_flag or (bbb_flag and ccc_flag):\n    x = 2\ny = 3\n"
        rc, linhas, _ = self.cobertura(lib, mutante("M1", "aaa_flag or (bbb_flag and ccc_flag)", "aaa_flag"),
                                       mutante("M2", "if aaa_flag or", "if aaa_flog or"),
                                       mutante("M3", "x = 2\ny = 3", "x = 2\ny = 4"))
        self.assertEqual(rc, 1, linhas)
        self.assertEqual(self.operandos_citados(linhas), [self.sem("bbb_flag"), self.sem("ccc_flag")])
        self.assertEqual([x for x in linhas if x.startswith("por quê")],
                         [f"por quê · lib.py:2 · {SPEC}:M1 · tira 2+ operandos"])

    def test_troca_que_desfaz_a_condicao_nao_cobre(self):  # `or` -> `+`: some a condição; cai na base
        rc, linhas, _ = self.cobertura("x = 1\ny = aaa_flag or bbb_flag\n",
                                       mutante("M1", "y = aaa_flag or bbb_flag", "y = aaa_flag + bbb_flag"))
        self.assertEqual(rc, 1, linhas)
        self.assertEqual(self.operandos_citados(linhas), [self.sem("aaa_flag"), self.sem("bbb_flag")])


class ParEscudo(Repositorio):
    """A1: o mutante de várias trocas cujos pares caem em 2+ operandos não cobre nenhum, igual no --cobertura (que
    expande o mutante em uma entrada por par) e na catraca (que passa o mutante cru a `analisar_com_textos`)."""
    LIB = condicao("aaa_flag or bbb_flag")
    ESCUDO = mutante("M1", ["aaa_flag", "bbb_flag"], ["False", "False"])

    def pela_catraca(self, lib, *mutantes):
        """As faltas de `analisar_com_textos` com os mutantes crus e os hunks do `git diff -U0`, como a catraca."""
        corpo = git(self.dir, "diff", "-U0", "--no-renames", "--no-color", self.base, "HEAD", "--", "lib.py")
        hunks = [(range(int(a), int(a) + int(n or 1)), range(int(c), int(c) + int(m or 1)))
                 for a, n, c, m in self.f.HUNK.findall(corpo)]
        saida, _ = self.f.analisar_com_textos("lib.py", hunks, self.BASE, lib, [(SPEC, m) for m in mutantes], [], set())
        return [x for x in saida if x.startswith(("sem mutante", "só equivalente", "apagada"))]

    def test_pares_em_dois_operandos_nao_cobrem_nenhum(self):  # S-A1; cai na base
        rc, linhas, _ = self.cobertura(self.LIB, self.ESCUDO)
        self.assertEqual(rc, 1, linhas)
        self.assertIn(self.sem("aaa_flag"), linhas)
        self.assertIn(self.sem("bbb_flag"), linhas)

    def test_cobertura_e_catraca_dao_as_mesmas_faltas(self):  # S-A1, as duas fontes; cai na base
        rc, linhas, _ = self.cobertura(self.LIB, self.ESCUDO)
        faltas = [x for x in linhas if x.startswith(("sem mutante", "só equivalente", "apagada"))]
        self.assertEqual(self.pela_catraca(self.LIB, self.ESCUDO), faltas)
        self.assertIn(self.sem("bbb_flag"), faltas)

    def test_pares_no_mesmo_operando_cobrem_esse_operando(self):  # o uso legítimo do VARIAS-TROCAS; guarda
        lib = condicao("aaa_limite > 100 or bbb_flag")
        varias = mutante("M1", ["if aaa_limite", "> 100 or"], ["if aaa_limitf", "> 101 or"])
        rc, linhas, _ = self.cobertura(lib, varias, mutante("M2", "or bbb_flag:", "or bbb_flog:"))
        self.assertEqual((rc, self.operandos_citados(linhas)), (0, []), linhas)
        self.assertEqual(self.pela_catraca(lib, varias, mutante("M2", "or bbb_flag:", "or bbb_flog:")), [])

    def test_pares_no_mesmo_operando_creditam_um_no_nas_duas_fontes(self):  # S-A1c (G10: crédito em conjunto); cai na base
        lib = condicao("aaa_limite > 100 or bbb_flag or aaa_limite > 100")
        varias = mutante("M1", ["if aaa_limite", "> 100 or bbb"], ["if aaa_limitf", "> 101 or bbb"])
        outro = mutante("M2", "or bbb_flag or", "or bbb_flog or")
        rc, linhas, _ = self.cobertura(lib, varias, outro)
        faltas = [x for x in linhas if x.startswith(("sem mutante", "só equivalente", "apagada"))]
        self.assertEqual(rc, 1, linhas)
        self.assertEqual(self.operandos_citados(linhas), [self.sem("aaa_limite > 100")])
        self.assertEqual(self.pela_catraca(lib, varias, outro), faltas)

    def test_pares_em_duas_condicoes_nao_cobrem_operando(self):  # A1b (todos os pares dentro de C); cai na base
        lib = "x = 1\nif aaa_flag or bbb_flag:\n    x = 2\nif ccc_flag or ddd_flag:\n    x = 2\n"
        mutantes = (mutante("M1", ["or bbb_flag:", "or ddd_flag:"], ["or False:", "or False:"]),
                    mutante("M2", "if aaa_flag or", "if aaa_flog or"), mutante("M3", "if ccc_flag or", "if ccc_flog or"))
        rc, linhas, _ = self.cobertura(lib, *mutantes)
        faltas = [x for x in linhas if x.startswith(("sem mutante", "só equivalente", "apagada"))]
        self.assertEqual(rc, 1, linhas)
        self.assertEqual(self.operandos_citados(linhas), [self.sem("bbb_flag"), self.sem("ddd_flag", linha=4)])
        self.assertEqual(self.pela_catraca(lib, *mutantes), faltas)

    def test_par_ausente_do_arquivo_nao_cobre(self):  # E1.1418: o `de` que não está no arquivo; cai na base
        mutantes = (mutante("M1", ["if aaa_flag or", "zzz_ausente"], ["if aaa_flog or", "zzz_outro"]),
                    mutante("M2", "or bbb_flag:", "or bbb_flog:"))
        rc, linhas, _ = self.cobertura(self.LIB, *mutantes)
        self.assertEqual((rc, self.operandos_citados(linhas)), (1, [self.sem("aaa_flag")]), linhas)


class CustoECache(unittest.TestCase):
    """A3: o `ast.parse` do texto mutado uma vez por troca, e o veredito "muda o ast" preso ao texto, não ao nome."""

    @classmethod
    def setUpClass(cls):
        cls.f = carregar()

    def analisar(self, texto, *mutantes):
        hunks = [(range(0, 0), range(1, texto.count("\n") + 1))]
        return self.f.analisar_com_textos("lib.py", hunks, "", texto, [(SPEC, m) for m in mutantes], [], set())[0]

    def test_parse_do_mutado_uma_vez_por_troca_em_condicao_de_muitos_operandos(self):  # S-A3b; guarda
        total = 64
        texto = condicao(" or ".join(f"limite_{n:03} > {n}" for n in range(total)))
        mutantes = [mutante(f"M{n}", f"limite_{n:03} > {n}", f"limite_{n:03} >= {n}") for n in range(total)]
        real, mutados = ast.parse, []

        def contar(fonte, *args, **kwargs):
            if fonte not in (texto, ""):  # o head e a base vazia (arquivo novo) não são texto mutado
                mutados.append(fonte)
            return real(fonte, *args, **kwargs)

        inicio = time.monotonic()
        with mock.patch.object(self.f.ast, "parse", contar):
            saida = self.analisar(texto, *mutantes)
        self.assertLess(time.monotonic() - inicio, 20)
        self.assertEqual([x for x in saida if " · operando " in x], [])
        self.assertLessEqual(len(mutados), total)
        self.assertEqual(len(mutados), len(set(mutados)), "o mesmo texto mutado analisado 2 vezes")

    def test_veredito_de_fachada_segue_o_texto_e_nao_o_nome_do_arquivo(self):  # S-A3c (G8); guarda
        # A mesma troca põe parênteses em volta: em `bbb_flag == 1` muda a precedência (muda o ast); em `:` não muda.
        troca = mutante("M1", "aaa_flag or bbb_flag", "(aaa_flag or bbb_flag)")
        muda, fachada = condicao("aaa_flag or bbb_flag == 1"), condicao("aaa_flag or bbb_flag")
        self.analisar(muda, troca)
        with self.assertRaisesRegex(ValueError, "não muda o ast"):
            self.analisar(fachada, troca)
        self.analisar(muda, troca)  # o veredito de fachada não fica preso ao nome lib.py


    def test_janela_limita_a_comparacao_de_filhos(self):  # S-A3d (G12); guarda
        folhas, total = 4998, 64
        texto = condicao(" or ".join(f"limite_{n:04} > {n}" for n in range(folhas)))
        mutantes = [mutante(f"M{n}", f"limite_{n:04} > {n}", f"limite_{n:04} >= {n}") for n in range(total)]
        real, chamadas = ast.dump, []

        def contar(no, *args, **kwargs):
            chamadas.append(1)
            return real(no, *args, **kwargs)

        inicio = time.monotonic()
        with mock.patch.object(self.f.ast, "dump", contar):
            self.analisar(texto, *mutantes)
        self.assertLess(time.monotonic() - inicio, 20)
        self.assertLessEqual(len(chamadas), 4 * (total + folhas))

    def test_chave_do_cache_tem_o_para(self):  # S-A3e; guarda
        # O mesmo `de` em dois mutantes da mesma chamada: o 1.º muda o ast, o 2.º só põe parênteses (fachada).
        muda = mutante("M1", "aaa_flag or bbb_flag", "aaa_flog or bbb_flag")
        fachada = mutante("M2", "aaa_flag or bbb_flag", "(aaa_flag or bbb_flag)")
        with self.assertRaisesRegex(ValueError, "M2: a troca não muda o ast"):
            self.analisar(condicao("aaa_flag or bbb_flag"), muda, fachada)


class Preparo(unittest.TestCase):
    """As peças do P1a que o veredito de hoje não exercita sozinho."""

    def test_condicoes_usa_a_arvore_recebida(self):
        f = carregar()
        self.assertEqual(f.condicoes("x = 1\n", ast.parse("if aaa_flag:\n    pass\n")), [("aaa_flag", 1, 1, 3, 11)])
        self.assertEqual(f.condicoes("x = 1\n"), [])

    def test_descontar_editadas_devolve_os_pares_usados(self):  # A1 da review do PR 1385; guarda
        # O par de mais nomes em comum vence a ordem do hunk; cada velha num par só; a nova sem velha fica de fora.
        f = carregar()
        velhas = [("aaa_flag or bbb_flag",), ("ccc_limite > 1",)]
        novas = [("ccc_limite > 2",), ("aaa_flag",), ("aaa_flag or bbb_flag or x",)]
        falta = f.Counter({"aaa_flag or bbb_flag": 1, "ccc_limite > 1": 1})
        self.assertEqual(f.descontar_editadas(velhas, novas, falta), {0: 1, 2: 0})
        self.assertEqual(+falta, f.Counter())


class CondicaoEditada(Repositorio):
    """A condição editada (com par na base) segue pelo piso no P1. Os casos dos operandos novos frente à velha pareada
    (T7, 1.º caso, e T8; commit eec1a254) entram com o P2, que os deixa verdes."""

    def test_operando_velho_da_condicao_editada_nao_pede_mutante(self):  # T7, 2.º caso (G9); guarda
        self.salvar({"lib.py": condicao("aaa > 100")})
        self.base = git(self.dir, "rev-parse", "HEAD").strip()
        rc, linhas, _ = self.cobertura(condicao("aaa > 100 or novo_flag"), mutante("M1", "or novo_flag:", "or novo_flog:"))
        self.assertEqual((rc, self.operandos_citados(linhas)), (0, []), linhas)

    def test_editada_so_no_operador_segue_pelo_piso(self):  # R5 (G11); guarda
        self.salvar({"lib.py": condicao("aaa_flag or bbb_flag")})
        self.base = git(self.dir, "rev-parse", "HEAD").strip()
        rc, linhas, _ = self.cobertura(condicao("aaa_flag and bbb_flag"),
                                       mutante("M1", "aaa_flag and bbb_flag", "aaa_flag or bbb_flag"))
        self.assertEqual((rc, self.operandos_citados(linhas)), (0, []), linhas)
        git(self.dir, "reset", "-q", "--hard", self.base)
        rc, linhas, _ = self.cobertura(condicao("aaa_flag and bbb_flag"), mutante("M1", "x = 2", "x = 3", arquivo="outro.py"))
        self.assertEqual((rc, linhas), (1, ["sem mutante · lib.py:2 · aaa_flag and bbb_flag"]))


if __name__ == "__main__":
    unittest.main()
