"""Modelo do corpo do PR do Forge (.github/pull_request_template.md), cartão PR-REVERSAO-E-CANO (v049, lote C1): as seções
opcionais `## Critério de reversão` e `## O que não foi verificado`, sem trava nova (a catraca não as exige)."""
import importlib.util
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MODELO = RAIZ / ".github" / "pull_request_template.md"
NOVAS = ("Critério de reversão", "O que não foi verificado")
spec = importlib.util.spec_from_file_location("catraca", RAIZ / "tests" / "catraca.py")
catraca = importlib.util.module_from_spec(spec)
spec.loader.exec_module(catraca)


def sem_as_novas(texto):
    """O modelo como era antes das seções opcionais: cada `## <nova>` some até o próximo cabeçalho."""
    for t in NOVAS:
        texto = re.sub(rf"^## {re.escape(t)}\n.*?(?=^## )", "", texto, flags=re.M | re.S)
    return texto


def preenchido(texto):
    """Corpo de PR com as seções que a catraca exige preenchidas, como o autor o mandaria."""
    for t in ("Projeto de origem", "Como medir"):
        texto = re.sub(rf"^(## {re.escape(t)}\n)", rf"\g<1>Texto de exemplo com mais de vinte caracteres.\n", texto, flags=re.M)
    return texto


class ModeloDoPr(unittest.TestCase):
    def setUp(self):
        self.texto = MODELO.read_text(encoding="utf-8")

    def test_modelo_traz_as_duas_secoes_opcionais_com_comentario_de_uma_linha(self):
        linhas = self.texto.splitlines()
        for t in NOVAS:
            with self.subTest(secao=t):
                self.assertEqual(linhas.count(f"## {t}"), 1)
                seguinte = linhas[linhas.index(f"## {t}") + 1]
                self.assertRegex(seguinte, r"^<!-- \S.*\S -->$")

    def test_catraca_nao_exige_as_secoes_novas(self):
        antigo = sem_as_novas(self.texto)
        self.assertNotIn("## Critério de reversão", antigo)  # a sonda tirou as duas, senão o teste não prova nada
        self.assertNotIn("## O que não foi verificado", antigo)
        self.assertEqual(catraca.violacoes_do_texto(preenchido(antigo)), [])
        self.assertEqual(catraca.violacoes_do_texto(preenchido(self.texto)), [])

    def test_catraca_segue_exigindo_as_obrigatorias(self):
        self.assertEqual(len(catraca.violacoes_do_texto(self.texto)), 2)  # o modelo cru só tem comentários


if __name__ == "__main__":
    unittest.main()
