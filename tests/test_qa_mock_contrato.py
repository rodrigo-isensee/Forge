"""SUG-MOCK-NO-CONTRATO-MUDADO (v049 E1.941, lote I1): o Critério de pronto da skill de QA exige,
com contrato mudado, o mock do consumidor atualizado no mesmo item e o E2E de aceite contra ele."""
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SKILL = RAIZ / "skills" / "qa-testing" / "SKILL.md"
TITULO = "## Critério de pronto"
EXIGIDAS = ("contrato", "mock", "e2e", "mesmo item")
FERRAMENTAS_DE_MOCK = ("msw", "wiremock", "pact", "nock", "mockito", "mirage", "prism")


def secao(texto, titulo=TITULO):
    """O trecho do título até a próxima seção `## ` (ou o fim); vazio se o título não existe."""
    linhas = texto.splitlines()
    if titulo not in linhas:
        return ""
    inicio = linhas.index(titulo) + 1
    fim = next((i for i in range(inicio, len(linhas)) if linhas[i].startswith("## ")), len(linhas))
    return "\n".join(linhas[inicio:fim])


class CriterioDePronto(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.trecho = secao(SKILL.read_text(encoding="utf-8"))

    def test_secao_existe(self):
        self.assertTrue(self.trecho.strip(), f"{TITULO} sumiu de {SKILL}")

    def test_contrato_mudado_exige_mock_e_e2e_no_mesmo_item(self):  # ataque 1
        baixo = self.trecho.lower()
        for palavra in EXIGIDAS:
            with self.subTest(palavra=palavra):
                self.assertIn(palavra, baixo)
        self.assertIn("não está pronto", baixo)

    def test_frase_anterior_segue(self):  # ataque 3: só as palavras-chave, sem copiar a frase
        baixo = self.trecho.lower()
        for palavra in ("prioridade alta", "crítico", "acessibilidade"):
            with self.subTest(palavra=palavra):
                self.assertIn(palavra, baixo)

    def test_linhas_ate_100_colunas(self):  # ataque 4: o teto linhas_longas não sobe
        longas = [linha for linha in self.trecho.splitlines() if len(linha) > 100]
        self.assertEqual(longas, [])

    def test_sem_ferramenta_de_mock(self):  # ataque 5: neutralidade, sem ferramenta nomeada
        palavras = set(self.trecho.lower().replace("`", " ").split())
        self.assertFalse(palavras & set(FERRAMENTAS_DE_MOCK), palavras & set(FERRAMENTAS_DE_MOCK))


class CortePelaSecao(unittest.TestCase):
    """Ataque 2: a frase em outra seção não vale; o corte é pela seção, não pelo arquivo."""

    FRASE = "Contrato mudado: mock novo no mesmo item e E2E contra ele, senão não está pronto."

    def test_frase_em_e2e_nao_conta(self):
        texto = f"## E2E\n{self.FRASE}\n\n{TITULO}\nCenários de prioridade alta passando.\n"
        self.assertNotIn("mock", secao(texto).lower())

    def test_frase_no_criterio_conta_e_para_na_proxima_secao(self):
        texto = f"{TITULO}\n{self.FRASE}\n## Outra\nmock solto\n"
        self.assertEqual(secao(texto), self.FRASE)

    def test_sem_titulo_o_trecho_e_vazio(self):
        self.assertEqual(secao("## E2E\nmock\n"), "")


if __name__ == "__main__":
    unittest.main()
