"""PR-RASCUNHO-NO-PRIMEIRO-COMMIT (v052 E900.1320, ordem do dono de 30/12): o brief de código do Forge manda abrir o PR em rascunho já
no primeiro commit, e o guia do fechamento não manda esperar a entrega. Sem rede: a decisão é lida no brief montado."""
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_pre_envio_brief as pre  # noqa: E402  (o módulo, não a classe: os testes de lá não rodam de novo aqui)

ABRIR = "abra o PR em rascunho já no primeiro commit"
COM_PR = ({"number": 7, "state": "OPEN", "head": "a" * 40}, None)


class RascunhoNoPrimeiroCommit(unittest.TestCase):
    setUp, gerar = pre.Gerar.setUp, pre.Gerar.gerar

    def test_brief_de_codigo_manda_abrir_no_primeiro_commit_uma_vez(self):
        for pr in ({}, None), (None, "sem gh"), COM_PR:
            with self.subTest(pr=pr):
                self.assertEqual(self.gerar("codigo", "E1.1", pr=pr).count(ABRIR), 1)

    def test_parecer_e_projeto_fora_do_forge_ficam_sem_a_ordem(self):
        self.assertNotIn(ABRIR, self.gerar("review", "E1.4", destino="forge:revisor-exemplo", pr=COM_PR))
        self.assertNotIn(ABRIR, self.gerar("codigo", "E1.1", forge=False))  # no projeto, o rascunho também exige o parecer (docs/hooks.md)

    def test_sem_pr_a_prova_segue_pendente_e_nao_descumprida(self):
        self.assertIn("relate `pendente até o PR`, não `não cumprido`", pre.fc.PENDENTE_ATE_O_PR)
        self.assertNotIn("ainda não tem PR", self.gerar("codigo", "E1.1"))  # valia só na hora de gerar, não na da entrega

    def test_guia_manda_o_mesmo_e_registra_a_troca_da_decisao(self):
        guia = (pre.RAIZ / "docs" / "fechamento-integrador.md").read_text(encoding="utf-8")
        secao = re.search(r"^## PR só para ver o CI\n(.+?)^## ", guia, re.M | re.S).group(1)
        self.assertNotIn("o PR nasce na entrega", secao)
        for trecho in ("em rascunho já no primeiro commit", "ordem do dono de 2026-12-30", "supera a decisão Q9 de 2026-11-03"):
            self.assertIn(trecho, secao)


if __name__ == "__main__":
    unittest.main()
