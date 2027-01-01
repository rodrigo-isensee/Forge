"""v052 E900.1525: o item tirado de uma lista que um teste percorre é cobertura a menos e pede o rótulo, mesmo com item novo no
lugar. Só aperta: reordenar, reformatar, acrescentar ou mover no arquivo passa, e a lista que nenhum laço percorre fica de fora."""
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_catraca  # noqa: E402

catraca = test_catraca.catraca
trocar = test_catraca.trocar
ARQ = "tests/test_l.py"
L = '''import unittest
PASTAS = ["bin", "hooks"]
SOLTA = ["s1", "s2"]
FORA = {"f1", "f2"}
def monta():
    for nome in ("m1", "m2"):
        copia(nome)
class T(unittest.TestCase):
    DESCRICOES = {"docs/a.md": ("d1", "d2"), "docs/b.md": ()}
    CASOS = (("c1", 1), ("c2", 2))
    CORES = {"azul", "verde"}
    ANOTADA: tuple = ("n1", "n2")
    TODOS = PASTAS + ["mais"]
    def test_l(self):
        for arq, ds in self.DESCRICOES.items():
            for d in ds:
                self.assertIn(d, le(arq))
        for nome, n in self.CASOS:
            self.assertEqual(f(nome), n)
        for x in self.ANOTADA:
            self.assertTrue(f(x))
        faltam = [c for c in sorted(self.CORES) if not f(c)]
        self.assertEqual(faltam, [])
        self.assertTrue(all(f(p) for p in self.TODOS))
        for y in ("y1", "y2"):
            with self.subTest(y):
                self.assertTrue(f(y))
        self.assertTrue(all(f(z) for z in ("z1", "z2")))
        self.assertNotIn(g(), FORA)
'''


class ItemDeLista(unittest.TestCase):
    def setUp(self):
        self.repo = test_catraca.Repo()
        self.addCleanup(self.repo.tmp.cleanup)
        self.base({ARQ: L, "docs/a.md": "a\n", "docs/b.md": "b\n" * 9})

    def base(self, arquivos):
        for arq, texto in arquivos.items():
            self.repo.escreve(arq, texto)
        self.repo.commit()
        self.repo.git("tag", "-f", "base")

    def violacoes(self, novo, sai=(), **outros):
        """As violações desta regra com `novo` em ARQ (None o apaga), sem os arquivos `sai` e com os módulos `outros`."""
        self.repo.git("reset", "-q", "--hard", "base")
        for arq in (*sai, *([ARQ] if novo is None else [])):
            self.repo.git("rm", "-q", arq)
        for arq, texto in {**({} if novo is None else {ARQ: novo}), **{f"tests/{n}.py": t for n, t in outros.items()}}.items():
            self.repo.escreve(arq, texto)
        self.repo.commit()
        return [v for v in self.repo.violacoes() if " da lista que alimenta teste em " in v]

    def itens(self, *args, **outros):
        return sorted(re.search(r"\((.*)\) saiu da lista", v).group(1) for v in self.violacoes(*args, **outros))

    def test_item_tirado_barra(self):
        for nome, de, para, saiu in (
                ("lista", '["bin", "hooks"]', '["bin"]', ["'hooks'"]), ("tupla", '("c1", 1), ', "", ["'c1'"]),
                ("conjunto", '{"azul", "verde"}', '{"azul"}', ["'verde'"]), ("chave", ', "docs/b.md": ()', "", ["'docs/b.md'"]),
                ("valor do dicionário", '("d1", "d2")', '("d1",)', ["'d2'"]), ("soma de listas", '["mais"]', "[]", ["'mais'"]),
                ("anotada", '("n1", "n2")', '("n1",)', ["'n2'"]), ("no laço", '("y1", "y2")', '("y1",)', ["'y2'"]),
                ("na asserção", '("z1", "z2")', '("z1",)', ["'z2'"]),
                ("lista inteira", 'PASTAS = ["bin", "hooks"]', "PASTAS = []", ["'bin'", "'hooks'"])):
            with self.subTest(nome):
                self.assertEqual(self.itens(trocar(L, de, para)), saiu)

    def test_item_novo_no_lugar_nao_compensa(self):
        self.assertEqual(self.itens(trocar(L, '["bin", "hooks"]', '["bin", "outra"]')), ["'hooks'"])
        self.assertEqual(self.itens(trocar(L, '["bin", "hooks"]', '["bin", "a", "b", "c"]')), ["'hooks'"])

    def test_o_mesmo_item_em_outra_lista_nao_esconde(self):
        self.base({ARQ: trocar(L, '{"azul", "verde"}', '{"azul", "bin"}')})
        self.assertEqual(self.itens(trocar(L, '{"azul", "verde"}', '{"azul"}')), ["'bin'"])

    def test_item_acrescido_em_outro_modulo_nao_esconde(self):
        self.base({"tests/test_o.py": trocar(L, "class T", "class O")})
        outro = trocar(trocar(L, "class T", "class O"), '("y1", "y2")', '("y1", "y2", "hooks")')
        self.assertEqual(self.itens(trocar(L, '["bin", "hooks"]', '["bin"]'), test_o=outro), ["'hooks'"])

    def test_levado_para_lista_que_ninguem_percorre_barra(self):
        novo = trocar(trocar(L, '["bin", "hooks"]', '["bin"]'), '["s1", "s2"]', '["s1", "s2", "hooks"]')
        self.assertEqual(self.itens(novo), ["'hooks'"])

    def test_o_que_nao_tira_item_passa(self):
        for nome, novo in (
                ("reordenada", trocar(L, '["bin", "hooks"]', '["hooks", "bin"]')),
                ("reformatada", trocar(L, '["bin", "hooks"]', "[\n    'bin',  # nota\n    'hooks',\n]")),
                ("outro tipo", trocar(L, '["bin", "hooks"]', '("bin", "hooks")')),
                ("acrescida", trocar(L, '["bin", "hooks"]', '["bin", "nova", "hooks"]')),
                ("movida para outra lista", trocar(trocar(L, '["bin", "hooks"]', '["bin"]'), '["mais"]', '["mais", "hooks"]')),
                ("do laço para constante", trocar(trocar(L, "y in (\"y1\", \"y2\")", "y in YS"), "SOLTA", 'YS = ("y1", "y2")\nSOLTA')),
                ("valor do caso", trocar(L, '("c1", 1)', '("c1", 9)'))):
            with self.subTest(nome):
                self.assertEqual(self.itens(novo), [])

    def test_lista_que_nao_alimenta_teste_passa(self):
        for nome, de, para in (("solta", '["s1", "s2"]', '["s1"]'), ("só comparada", '{"f1", "f2"}', '{"f1"}'),
                               ("laço sem asserção", '("m1", "m2")', '("m1",)')):
            with self.subTest(nome):
                self.assertEqual(self.itens(trocar(L, de, para)), [])

    def test_arquivo_citado_apagado_ou_renomeado_no_pr_nao_solta_o_item(self):
        sem_a = trocar(L, '"docs/a.md": ("d1", "d2"), ', "")
        self.assertEqual(self.itens(sem_a, ["docs/a.md"]), ["'d1'", "'d2'", "'docs/a.md'"])
        self.repo.git("reset", "-q", "--hard", "base")
        self.repo.git("mv", "docs/b.md", "docs/c.md")
        self.repo.escreve(ARQ, trocar(L, ', "docs/b.md": ()', ""))
        self.repo.commit()
        self.assertEqual(sum("('docs/b.md') saiu da lista" in v for v in self.repo.violacoes()), 1)

    def test_modulo_movido_vale_pelos_itens_do_novo(self):
        self.assertEqual(self.itens(None, test_m=L), [])
        sem_hooks = trocar(L, '["bin", "hooks"]', '["bin"]')
        self.assertEqual(self.itens(None, test_m=sem_hooks), ["'hooks'"])
        self.base({ARQ: L, "tests/test_o.py": trocar(L, "class T", "class O")})  # o módulo que já existia não cobre o que saiu
        self.assertEqual(self.itens(None, test_n=sem_hooks, test_o=trocar(L, "class T", "class O") + "\n"), ["'hooks'"])

    def test_item_do_modulo_novo_cobre_um_modulo_so(self):
        outro = 'def test_o():\n    for x in ("hooks", "o1"):\n        assert f(x)\n'
        self.base({"tests/test_o.py": outro})
        sai = ["tests/test_o.py"]
        self.assertEqual(self.itens(None, sai, test_m=L), ["'hooks'", "'o1'"])
        self.assertEqual(self.itens(None, sai, test_m=L, test_n=outro), [])

    def test_lista_local_do_teste(self):
        local = L + """    def test_local(self):
        casos = ["v1", "v2"]
        mais = casos + ["v3", "v4"]
        soltos = ["w1", "w2"]
        for c in mais:
            with self.subTest(c):
                self.assertTrue(f(c))
        for s in soltos:
            prepara(s)
        todos = ("t1", "t2")
        self.assertTrue(all(f(x) for x in todos))
    def outra(self):
        mais = ["k1", "k2"]
        return mais
    async def test_do_modulo(self):
        ligada = SOLTA
        for x in ligada:
            assert x
"""
        self.base({ARQ: local})
        for nome, de, para, saiu in (
                ("no laço", ', "v4"', "", ["'v4'"]), ("por outra local", '["v1", "v2"]', '["v1"]', ["'v2'"]),
                ("trocado", '"v4"', '"novo"', ["'v4'"]), ("na asserção", '("t1", "t2")', '("t1",)', ["'t2'"]),
                ("constante por uma local", '["s1", "s2"]', '["s1"]', ["'s2'"]),
                ("laço sem asserção", '["w1", "w2"]', '["w1"]', []), ("nome igual em outra função", '["k1", "k2"]', '["k1"]', []),
                ("reordenada", '["v1", "v2"]', '["v2", "v1"]', []), ("levada ao laço", "in mais:", 'in casos + ["v3", "v4"]:', [])):
            with self.subTest(nome):
                self.assertEqual(self.itens(trocar(local, de, para)), saiu)

    def test_nome_de_caso_repetido_compara_o_caso_inteiro(self):
        repetido = trocar(L, '(("c1", 1), ("c2", 2))', '(("git", "reset"), ("git", "push"), ("c2", 2))')
        self.base({ARQ: repetido})
        for nome, de, para, saiu in (
                ("trocado", '("git", "reset")', '("git", "status")', ["('git', 'reset')"]),
                ("tirado", '("git", "reset"), ', "", ["('git', 'reset')"]),
                ("reordenado", '("git", "reset"), ("git", "push")', '("git", "push"), ("git", "reset")', []),
                ("acrescido", '("git", "push")', '("git", "push"), ("git", "status")', []),
                ("nome único", '("c2", 2)', '("c2", 9)', [])):
            with self.subTest(nome):
                self.assertEqual(self.itens(trocar(repetido, de, para)), saiu)

    def test_caso_que_passa_a_repetir_o_nome_nao_acusa_nem_esconde(self):
        dobra = trocar(L, '("c1", 1)', '("c1", 8), ("c1", 9)')
        self.assertEqual(self.itens(dobra), [])
        self.base({ARQ: trocar(L, '["mais"]', '["mais", "c1"]')})
        self.assertEqual(self.itens(trocar(L, '("c1", 1)', '("c1", 1), ("c3", 9)')), ["'c1'"])

    def test_lista_dentro_do_caso(self):
        dentro = trocar(L, '("c1", 1)', '("c1", ["i1", "i2"], roda(["r1", "r2"]))')
        self.base({ARQ: dentro})
        self.assertEqual(self.itens(trocar(dentro, '["i1", "i2"]', '["i1"]')), ["'i2'"])
        self.assertEqual(self.itens(trocar(dentro, '["r1", "r2"]', '["r1"]')), [])  # argumento de chamada não é lista do caso

    def test_modulo_ilegivel_no_head_barra(self):
        self.assertIn("'hooks'", self.itens(L + "def (\n"))

    def test_item_fundo_demais_no_head_barra_sem_cair(self):
        fundo = trocar(L, '["bin", "hooks"]', '["bin", "hooks", ' + "+".join(["b"] * 900) + "]")
        self.assertIn("'hooks'", self.itens(fundo))
        self.base({ARQ: fundo})
        self.assertEqual(self.itens(L), [])  # na base, conta como o módulo ilegível de antes

    def test_formas_raras_da_lista(self):
        raro = trocar(trocar(L, '["mais"]', '["mais", [], (), (h(), 1)]'), "    TODOS", "    VAZIA: tuple\n    RESTO = {**OUTRA, 'r': 1}\n    TODOS")
        raro += "    async def test_a(self):\n        async for q in ('q1', 'q2'):\n            assert q\n        for r in (*self.RESTO, *self.VAZIA):\n            f(r)\n"
        self.base({ARQ: raro})
        for de, para, saiu in (("**OUTRA, ", "", ["OUTRA"]), ("('q1', 'q2')", "('q1',)", ["'q2'"]), (", (h(), 1)", "", ["(h(), 1)"]),
                               ("[], ", "", ["[]"])):
            with self.subTest(de):
                self.assertEqual(self.itens(trocar(raro, de, para)), saiu)

    def test_so_modulo_python_de_tests_conta(self):
        fora = ("bin/l.py", "tests/catraca.py", "tests/l.txt")
        self.base(dict.fromkeys(fora, L))
        for arq in fora:
            self.repo.escreve(arq, trocar(L, '["bin", "hooks"]', '["bin"]'))
        self.repo.commit()
        self.assertEqual([v for v in self.repo.violacoes() if " saiu da lista " in v], [])

    def test_mensagem_e_rotulo(self):
        so_um = self.violacoes(trocar(L, '("n1", "n2")', "(40, 50)"))
        self.assertEqual(len(so_um), 2)
        self.assertRegex(so_um[0], r"^R-CONFORMIDADE: o item [0-9a-f]{8} \('n1'\) saiu da lista que alimenta teste em tests/test_l\.py, ou a lista "
                                   r"deixou de ser percorrida à vista\. Por quê: "
                                   r".+\. Corrigir: devolva o item .+`afrouxa-regra` ao dono \(docs/regras/R-CONFORMIDADE\.md\)$")
        self.assertNotIn(catraca.NAO_LIBERAVEL, so_um[0])

    def test_o_rotulo_de_um_item_nao_vale_para_outro(self):
        longo = "x" * 200
        self.base({ARQ: trocar(L, '("n1", "n2")', f'(40, 50, "{longo}1", "{longo}2")')})
        fica = [f'(50, "{longo}1", "{longo}2")', f'(40, "{longo}1", "{longo}2")', f'(40, 50, "{longo}2")', f'(40, 50, "{longo}1")']
        sem_40, sem_50, sem_1, sem_2 = (self.violacoes(trocar(L, '("n1", "n2")', f)) for f in fica)
        self.assertEqual(catraca.violacoes_novas(sem_40, sem_40), [])
        self.assertEqual(catraca.violacoes_novas(sem_50, sem_40), sem_50)
        self.assertEqual(catraca.violacoes_novas(sem_2, sem_1), sem_2)
        self.assertLess(len(sem_1[0]), 500)


if __name__ == "__main__":
    unittest.main()
