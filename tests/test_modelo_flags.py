"""Modelo de feature flags do projeto (BP15 P2, E14.1098): inventário, regra de leitura do review, neutro de biblioteca."""
import json
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MODELO = RAIZ / "templates/projeto/docs/engineering/feature-flags.md"
PRATICAS = RAIZ / "templates/projeto/docs/engineering/praticas.md"
SKILL = RAIZ / "skills/engineering-practices/SKILL.md"
COLUNAS = ["Chave", "Tipo", "Dono", "Padrão", "Criada em", "Remover até", "Cartão de remoção"]
# Bibliotecas e serviços de flag conhecidos: o núcleo não cita nenhum (ADR 0001); a escolha é da stack.
BIBLIOTECAS = ("openfeature", "launchdarkly", "unleash", "flagsmith", "growthbook", "configcat",
               "split.io", "flipt", "togglz", "flipper", "posthog", "statsig")


def ler(caminho):
    return caminho.read_text(encoding="utf-8")


class ModeloFlags(unittest.TestCase):
    def test_inventario_tem_as_sete_colunas(self):
        cabecalho = next(l for l in ler(MODELO).splitlines() if l.startswith("| Chave"))
        self.assertEqual([c.strip() for c in cabecalho.strip("|").split("|")], COLUNAS)

    def test_regra_padrao_desligada_valor_padrao_na_falha_e_teto(self):
        texto = ler(MODELO)
        self.assertIn("O padrão é **desligada**", texto)
        self.assertRegex(texto, r"devolve esse valor padrão se a leitura falhar")
        self.assertRegex(texto, r"Teto de 10 flags vivas")
        self.assertIn("cartão de remoção", texto)

    def test_tipo_permissao_avaliada_no_servidor_sem_substituir_a_autorizacao(self):
        self.assertRegex(ler(MODELO), r"(?m)^- `permissão`: .*avaliada no servidor.*não substitui a autorização")

    def test_praticas_tem_a_linha_de_leitura_apontando_para_o_modelo(self):
        linhas = [l for l in ler(PRATICAS).splitlines() if "feature-flags.md" in l]
        self.assertEqual(len(linhas), 1)
        self.assertTrue(linhas[0].startswith("| Flag com dono"))
        self.assertTrue(linhas[0].rstrip().endswith("| leitura |"))

    def test_skill_aponta_para_o_modelo_dentro_do_limite(self):
        texto = ler(SKILL)
        self.assertIn("docs/engineering/feature-flags.md", texto)
        limite = json.loads(ler(RAIZ / "tests/config.json"))["limite_linhas"]["skill"]
        self.assertLessEqual(len(texto.splitlines()), limite)

    def test_nucleo_nao_cita_biblioteca_de_flag(self):
        for caminho in (MODELO, PRATICAS, SKILL):
            texto = ler(caminho).lower()
            for nome in BIBLIOTECAS:
                with self.subTest(arquivo=caminho.name, nome=nome):
                    self.assertIsNone(re.search(r"\b%s\b" % re.escape(nome), texto))


if __name__ == "__main__":
    unittest.main()
