"""v049 E1.942 (SUG-MOCK-NO-CONTRATO-MUDADO, lote J1): o portão de qualidade do modelo de constituição.

Contrato mudado entrega o mock do consumidor atualizado e o E2E de aceite rodando contra ele, num item
da seção `## Portões de qualidade` que cita `R-QA` e a skill `qa-testing` sem copiar o texto da regra.
Texto puro: o teste corta a seção, sem copiar a frase do item.
"""
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CONSTITUICAO = RAIZ / "templates" / "projeto" / "docs" / "constituicao.md"
REGRA = RAIZ / "docs" / "regras" / "R-QA.md"


def secao(texto, inicio="## Portões de qualidade", fim="## Governança"):
    a = texto.index(inicio)
    return texto[a:texto.index(fim, a)]


def itens(trecho):
    return [linha for linha in trecho.splitlines() if linha.startswith("- ")]


def item_do_mock(trecho):
    achados = [i for i in itens(trecho) if re.search(r"\bmock\b", i, re.IGNORECASE)]
    return achados[0] if len(achados) == 1 else None


class PortaoMockNoContratoMudado(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = CONSTITUICAO.read_text(encoding="utf-8")
        cls.portoes = secao(cls.texto)

    def test_ataque1_secao_pede_contrato_mock_e_e2e_no_mesmo_item(self):
        item = item_do_mock(self.portoes)
        self.assertIsNotNone(item, "a seção Portões de qualidade não tem um item (só um) sobre o mock")
        for palavra in ("contrato", "mock", "E2E"):
            self.assertIn(palavra.lower(), item.lower(), palavra)

    def test_ataque1_o_corte_e_pela_secao(self):
        # O mesmo item em Governança não vale: o corte para no título seguinte.
        sem = "".join(l for l in self.texto.splitlines(keepends=True) if not re.search(r"\bmock\b", l, re.I))
        movido = sem.replace("## Governança\n", "## Governança\n- contrato mudado: mock e E2E\n")
        self.assertIn("mock", movido)
        self.assertIsNone(item_do_mock(secao(movido)))

    def test_ataque2_cita_r_qa_e_a_skill_sem_copiar_a_regra(self):
        item = item_do_mock(self.portoes) or ""
        self.assertIn("`R-QA`", item)
        self.assertIn("`qa-testing`", item)
        corpo = REGRA.read_text(encoding="utf-8").split("\n---\n", 1)[1]
        frases = [linha[2:].strip() for linha in corpo.splitlines() if linha.startswith("- ")]
        self.assertGreaterEqual(len(frases), 5, "a regra mudou de forma: releia o ataque")
        for frase in frases:
            for pedaco in re.split(r"[.;:]\s", frase):
                if len(pedaco) >= 40:
                    self.assertNotIn(pedaco, self.portoes, "o portão copia a regra: cite o ID")

    def test_ataque3_itens_antigos_seguem_e_o_novo_fica_entre_eles(self):
        lista = itens(self.portoes)
        pronto = next(n for n, i in enumerate(lista) if "Comando de pronto verde" in i)
        discovery = next(n for n, i in enumerate(lista) if "Discovery com interface" in i)
        mock = next(n for n, i in enumerate(lista) if i == item_do_mock(self.portoes))
        self.assertLess(pronto, mock)
        self.assertLess(mock, discovery)
        self.assertEqual(self.portoes.rstrip("\n").splitlines()[-1].strip(), "-", "o item vazio do fim sumiu")

    def test_ataque4_sem_ferramenta_de_mock_nem_stack(self):
        item = (item_do_mock(self.portoes) or "").lower()
        for nome in ("wiremock", "msw", "mockserver", "prism", "pact", "nock", "jest", "playwright", "cypress"):
            self.assertNotIn(nome, item, nome)

    def test_ataque5_modelo_copiavel_sem_marcador(self):
        self.assertTrue(CONSTITUICAO.is_file())
        self.assertNotIn("{{", self.texto)


if __name__ == "__main__":
    unittest.main()
