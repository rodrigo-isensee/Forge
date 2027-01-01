"""v052 E900.1342: o teste só renomeado, com o corpo igual na mesma classe do mesmo módulo, passa mesmo quando a asserção dele
está num ajudante de outro módulo (a catraca conta zero ali). Cada ataque que usaria a troca de nome segue recusado."""
import ast
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_catraca  # noqa: E402

catraca = test_catraca.catraca
trocar = test_catraca.trocar
ARQ = "tests/test_r.py"
R = '''import unittest
from ajudas import Ajudas
class T(Ajudas, unittest.TestCase):
    def test_sai(self):
        self.confere_fora("a", 1)
    def test_outro(self):
        self.confere_fora("b", 2)
    def test_soma(self):
        self.assertEqual(soma(1, 2), 3)
        self.assertTrue(g())
    def test_dobro(self):
        self.assertEqual(dobro(2), 4)
class U(Ajudas, unittest.TestCase):
    def test_u(self):
        self.assertTrue(h())
'''
SAI = '    def test_sai(self):\n        self.confere_fora("a", 1)\n'
FICA = SAI.replace("test_sai", "test_fica")
APAGADO = [f"R-CONFORMIDADE: o teste {ARQ}::T.test_sai foi apagado ou renomeado"]


class RenomearTeste(unittest.TestCase):
    def setUp(self):
        self.repo = test_catraca.Repo()
        self.addCleanup(self.repo.tmp.cleanup)
        self.base(R)

    def base(self, texto):
        self.repo.escreve(ARQ, texto)
        self.repo.commit()
        self.repo.git("tag", "-f", "base")

    def achadas(self, novo, **outros):
        self.repo.git("reset", "-q", "--hard", "base")
        for arq, texto in {ARQ: novo, **{f"tests/{n}.py": t for n, t in outros.items()}}.items():
            self.repo.escreve(arq, texto)
        self.repo.commit()
        return [v.split(". Por quê")[0] for v in self.repo.violacoes() if v.startswith("R-CONFORMIDADE: o teste ")]

    def test_so_renomeado_com_o_corpo_igual_passa(self):
        self.assertEqual(self.achadas(trocar(R, SAI, FICA)), [])
        self.assertEqual(self.achadas(trocar(R, SAI, "") + "\n" + "class V:\n    pass\n"), APAGADO)

    def test_apagado_com_outro_sem_relacao_criado_barra(self):
        for nome, novo in (("outro corpo", "    def test_novo(self):\n        prepara()\n"),
                           ("outro argumento", FICA.replace('"a"', '"z"')), ("async", FICA.replace("def", "async def")),
                           ("a mais no corpo", FICA + "        prepara()\n")):
            with self.subTest(nome):
                self.assertEqual(self.achadas(trocar(R, SAI, novo)), APAGADO)

    def test_renomeado_e_esvaziado_barra(self):
        for corpo in ("pass", '"Só o texto."', "return"):
            with self.subTest(corpo):
                self.assertEqual(self.achadas(trocar(R, SAI, f"    def test_fica(self):\n        {corpo}\n")), APAGADO)

    def test_renomeado_com_assercao_mais_fraca_barra(self):
        for de, para in (("        self.assertTrue(g())\n", ""), ("soma(1, 2), 3", "soma(1, 2), 4"),
                         ("assertEqual(soma(1, 2), 3)", "assertTrue(soma(1, 2))")):
            with self.subTest(de):
                novo = trocar(trocar(R, "test_soma", "test_total"), de, para)
                self.assertEqual(self.achadas(novo), [f"R-CONFORMIDADE: o teste {ARQ}::T.test_soma foi apagado ou renomeado"])

    def test_renomeado_e_pulado_barra(self):
        self.assertEqual(self.achadas(trocar(R, SAI, "    @unittest.skip('x')\n" + FICA)), APAGADO)
        classe_pulada = trocar(trocar(R, SAI, FICA), "class T(", "@unittest.skip('x')\nclass T(")
        self.assertIn(APAGADO[0], self.achadas(classe_pulada))

    def test_dois_nomes_trocados_entre_si_barram(self):
        novo = R.replace("test_soma", "test_x").replace("test_dobro", "test_soma").replace("test_x", "test_dobro")
        self.assertEqual(self.achadas(novo), [f"R-CONFORMIDADE: o teste {ARQ}::T.test_soma perdeu asserção"])

    def test_renomeado_e_movido_de_classe_ou_de_modulo_barra(self):
        self.assertEqual(self.achadas(trocar(R, SAI, "") + FICA), APAGADO)
        self.assertEqual(self.achadas(trocar(R, SAI, ""), test_s="class T(Ajudas):\n" + FICA), APAGADO)

    def test_um_nome_novo_serve_a_um_apagado_so(self):
        self.base(trocar(R, SAI, SAI + SAI.replace("test_sai", "test_sai2")))
        self.assertEqual(self.achadas(trocar(R, SAI, FICA)), [APAGADO[0].replace("test_sai", "test_sai2")])

    def test_corpo_fundo_demais_para_comparar_barra(self):
        fundo = catraca.testes_da_arvore(ast.parse("def test_a():\n    f()\n"))["test_a"]
        no = fundo[4][1].body[0]
        for _ in range(5_000):
            no.value = ast.Await(value=no.value)
        self.assertFalse(catraca.so_renomeado(fundo, fundo))


if __name__ == "__main__":
    unittest.main()
