"""VOLTA-BRIEF-SELADO-APAGADO (v048 E14.1231): a contagem das voltas do item (R-QA, 3.a volta em diante) vem das linhas `brief selado`
do `## Histórico` do pedido, não dos arquivos presentes em docs/briefs/. Apagar o brief de volta selado não baixa a contagem: o selado
sem arquivo legível tem a `Branch:` desconhecida e conta como volta do item (falha fechada, nunca zero)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_brief_volta_selada  # noqa: E402
from test_volta_por_delta import selar  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401


class _Base(test_brief_volta_selada._SemTestesHerdados):
    """A base do `BriefDeVolta` com o `gerar_cru` do `VoltaSelada`, sem rodar os testes deles aqui."""

    gerar_cru = test_brief_volta_selada.VoltaSelada.gerar_cru

    def voltas_seladas_apagadas(self, quantas):
        """Sela o anterior e `quantas` voltas em cadeia, uma a partir da outra, e apaga os arquivos delas (o selo fica no Histórico)."""
        selar(self.pedido, self.brief_anterior)
        de, criados = self.rel_anterior, []
        for i in range(quantas):
            rc, saida = self.gerar_cru(volta=de)
            self.assertEqual(rc, 0, saida)
            arq = self.repo / "docs" / "briefs" / f"pedido-sintetico-dev-exemplo-apagado-{i + 1}.md"
            arq.write_text(self.preenchido(saida), encoding="utf-8")
            selar(self.pedido, arq)
            de = f"docs/briefs/{arq.name}"
            criados.append(arq)
        for arq in criados:
            arq.unlink()


class VoltaContaPeloHistorico(_Base):
    def test_volta_apagada_nao_baixa_a_contagem_no_gerar(self):  # abuso: apagar a volta 1 selada e gerar de novo a partir do original
        self.voltas_seladas_apagadas(1)
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 0, saida)
        self.assertNotIn("## Entregar (volta 1)\n", saida)
        self.assertIn("## Entregar (volta 2)\n", saida)

    def test_duas_voltas_apagadas_trazem_a_restricao_da_terceira(self):
        self.voltas_seladas_apagadas(2)
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 0, saida)
        self.assertIn("## Entregar (volta 3)\n", saida)
        self.assertIn("Restrição da volta 3 (R-QA)", saida)

    def test_conferencia_conta_as_voltas_apagadas(self):  # o brief à mão "volta 1" depois de duas apagadas é a 3.a do item
        self.voltas_seladas_apagadas(2)
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 0, saida)
        a_mao = self.preenchido(saida).replace("## Entregar (volta 3)\n", "## Entregar (volta 1)\n")
        a_mao = "".join(l for l in a_mao.splitlines(keepends=True) if "Restrição da volta" not in l)
        rc, conferencia = self.conferir(a_mao, nome="pedido-sintetico-dev-exemplo-a-mao.md")
        self.assertNotEqual(rc, 0, conferencia)
        self.assertIn("(volta 3 do item) sem", conferencia)

    def test_selado_ilegivel_conta_como_volta(self):  # falha fechada: o nome selado que não é arquivo legível não some da contagem
        selar(self.pedido, self.brief_anterior)
        pasta = self.repo / "docs" / "briefs" / "pedido-sintetico-dev-exemplo-pasta.md"
        selar(self.pedido, self.brief_anterior, rel=f"docs/briefs/{pasta.name}", sha="1" * 64)
        pasta.mkdir()
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 0, saida)
        self.assertIn("## Entregar (volta 2)\n", saida)

    def test_selado_presente_de_outra_branch_segue_fora(self):  # controle: só o desconhecido conta; o legível de outra branch não
        selar(self.pedido, self.brief_anterior)
        outro = self.repo / "docs" / "briefs" / "pedido-sintetico-dev-exemplo-outra.md"
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 0, saida)
        texto = self.preenchido(saida).replace("Branch: melhoria/x ", "Branch: melhoria/outra ")  # volta de outro item, outro anterior
        texto = "".join("Volta-de: docs/briefs/outro-anterior.md sha256 " + "3" * 64 + "\n" if l.startswith("Volta-de:") else l
                        for l in texto.splitlines(keepends=True))
        outro.write_text(texto, encoding="utf-8")
        selar(self.pedido, outro)
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 0, saida)
        self.assertIn("## Entregar (volta 1)\n", saida)

    def test_nome_repetido_no_historico_conta_uma_vez(self):  # o brief selado de novo depois de editado é uma volta só
        self.voltas_seladas_apagadas(1)
        selar(self.pedido, self.brief_anterior, rel="docs/briefs/pedido-sintetico-dev-exemplo-apagado-1.md", sha="2" * 64)
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 0, saida)
        self.assertIn("## Entregar (volta 2)\n", saida)


if __name__ == "__main__":
    unittest.main()
