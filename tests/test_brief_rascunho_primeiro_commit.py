"""PR-RASCUNHO-NO-PRIMEIRO-COMMIT (v052 E900.1320, ordem do dono de 30/12): o brief de código do Forge manda abrir o PR em rascunho já
no primeiro commit, e o guia do fechamento não manda esperar a entrega. BRIEF-GERAR-PAPEL-CONTRA-O-HOOK, caso 3 (v052 E900.1877): a
ordem só vai a quem o hook `conformidade` deixa abrir PR. Sem rede: a decisão é lida no brief montado."""
import json
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_pre_envio_brief as pre  # noqa: E402  (o módulo, não a classe: os testes de lá não rodam de novo aqui)

ABRIR = "abra o PR em rascunho já no primeiro commit"
CRIAR = "o corpo do `gh pr create --body-file"
ENVIO = "o envio da branch é seu e quem abre o PR é o tech-lead"
CORPO = "o corpo do PR, que o tech-lead abre com o `--body-file"
TECH_LEAD = "forge:tech-lead"
NAO_ABREM = ("forge:devops-engineer", "forge:qa-engineer", "forge:security-engineer", "forge:agile-coach", "forge:dev-exemplo")
COM_PR = ({"number": 7, "state": "OPEN", "head": "a" * 40}, None)


class RascunhoNoPrimeiroCommit(unittest.TestCase):
    setUp = pre.Gerar.setUp

    def gerar(self, etapa, cobre, destino=TECH_LEAD, **args):
        """O brief a `destino`, que passa a ser o dono das etapas de código do pedido de mentira."""
        pedido = pre.PEDIDO.replace("(dev-exemplo)", f"({destino.partition(':')[2]})")
        (self.tmp / "docs" / "pedidos" / "exemplo.md").write_text(pedido, encoding="utf-8")
        return pre.Gerar.gerar(self, etapa, cobre, destino=destino, **args)

    def test_brief_de_codigo_manda_abrir_no_primeiro_commit_uma_vez(self):
        for pr in ({}, None), (None, "sem gh"), COM_PR:
            with self.subTest(pr=pr):
                saida = self.gerar("codigo", "E1.1", pr=pr)
                self.assertEqual([saida.count(t) for t in (ABRIR, CRIAR, ENVIO, CORPO)], [1, 1, 0, 0])

    def test_papel_que_o_hook_nao_deixa_abrir_pr_nao_recebe_a_ordem(self):
        for destino in NAO_ABREM:
            with self.subTest(destino=destino):
                saida = self.gerar("codigo", "E1.1", destino=destino)
                self.assertEqual([saida.count(t) for t in ("abra o PR", "gh pr create", ENVIO, CORPO)], [0, 0, 1, 1])

    def test_fora_as_duas_frases_as_provas_sao_as_do_tech_lead(self):
        def provas(destino):
            return [linha for linha in self.gerar("codigo", "E1.1", destino=destino).splitlines() if linha.startswith("- PQ-N (")]
        esperadas = [linha.replace(ABRIR, ENVIO).replace(CRIAR, CORPO) for linha in provas(TECH_LEAD)]
        self.assertGreaterEqual(len(esperadas), 6)
        for destino in NAO_ABREM:
            with self.subTest(destino=destino):
                self.assertEqual(provas(destino), esperadas)

    def test_sem_branch_o_marcador_segue_a_mesma_regra(self):
        for destino, frase in ((TECH_LEAD, CRIAR), (NAO_ABREM[0], CORPO)):
            with self.subTest(destino=destino), mock.patch.object(pre.fc, "e_o_forge", return_value=True):
                linha = pre.fc.pqs_de_pre_envio(self.tmp, "codigo", corpo_de=pre.fc.frases_do_pr(destino)[1])[0]
                self.assertTrue(linha.endswith(f"PREENCHER: {frase}`"), linha)

    def test_quem_abre_vem_da_politica_do_hook(self):
        politica = json.loads((pre.RAIZ / "hooks" / "conformidade.json").read_text(encoding="utf-8"))
        self.assertEqual(politica["acoes"]["pr_criar"], ["tech-lead"])  # o nome que as frases dizem: mudou a política, mude as frases
        politica["acoes"]["pr_criar"] = ["devops"]
        (self.tmp / "hooks").mkdir()
        for texto, abrem in ((json.dumps(politica), ["forge:devops-engineer"]), ("{", [])):  # ilegível: o hook recusa a todos
            (self.tmp / "hooks" / "conformidade.json").write_text(texto, encoding="utf-8")
            with self.subTest(abrem=abrem), mock.patch.object(pre.fc, "PLUGIN", self.tmp):
                self.assertEqual([d for d in (TECH_LEAD, *NAO_ABREM) if ABRIR in pre.fc.frases_do_pr(d)[0]], abrem)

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
