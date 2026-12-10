"""CI-ITEM-ACEITA-NENHUM-NO-PARECER (v049 E1.1205): o `forge-check pr` (que a catraca do CI de cada PR para a develop roda, `--modo
pareceres`) cobra o bloco `## Achados` do parecer da branch no estrito, como o `forge-check docs --base`: a linha "- Nenhum." reprova.
Sem a branch de trabalho (a promoção), o parecer mais recente do pedido segue no modo de hoje. Sem rede."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_aq5_parecer_novo import PARECER, Base  # noqa: E402
from test_selo_e_entrega import fc  # noqa: E402

FORA_DO_FORMATO = "docs/reviews/x.md: achados: linha do bloco ## Achados fora do formato"


class NenhumNoParecerDaBranch(Base):
    def review(self, achados):
        codigo = self.codigo_e_pareceres()
        self.gravar("docs/reviews/x.md", PARECER.format(tipo="review", commit=codigo, extra="revisor: forge:tech-lead\n") + achados)
        self.git("add", "docs/reviews/x.md")
        self.commit("docs(review): parecer")

    def linhas(self, branch):
        return [l for l in fc.cmd_pr(self.proj, "x", None, "develop", branch) if l.startswith(FORA_DO_FORMATO)]

    def test_nenhum_no_parecer_da_branch_reprova(self):
        self.review("- Nenhum.\n")
        self.assertEqual(len(self.linhas("melhoria/x")), 1)

    def test_bloco_vazio_ou_com_achado_no_formato_passa(self):
        self.review("- A1 (recomendado) bin/app:1 · nome curto\n")
        self.assertEqual(self.linhas("melhoria/x"), [])

    def test_sem_branch_de_trabalho_segue_o_modo_de_hoje(self):
        self.review("- Nenhum.\n")
        self.assertEqual(self.linhas("develop"), [])  # a promoção lê o mais recente do pedido, legado inclusive


if __name__ == "__main__":
    import unittest
    unittest.main()
