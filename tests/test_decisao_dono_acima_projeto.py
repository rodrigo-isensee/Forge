"""DECISAO-DONO-ACIMA-DA-REGRA-PROJETO (v048 E14.917, ordem do dono de 30/11 19:46, item 4): a decisão explícita do dono
vale mais que regra do projeto, gravada no pedido como exceção com data, e nunca mais que regra com ID, R-SEGURANCA ou R-MAIN."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from apoio_regra_id import ler  # noqa: E402

REGRA = "docs/regras/R-DECISAO.md"


def linha(rel, comeco):
    return next((l for l in ler(rel).splitlines() if l.startswith(comeco)), "")


class DecisaoDonoAcimaDaRegraDoProjeto(unittest.TestCase):
    def test_a_decisao_do_dono_vence_a_regra_do_projeto_como_excecao_com_data(self):
        texto = linha(REGRA, "- **Dono acima do projeto:**")
        self.assertIn("decisão explícita do dono vale mais que regra do projeto (`praticas.md`, ADR)", texto)
        self.assertIn("gravada no pedido como exceção com data", texto)

    def test_nunca_acima_das_regras_com_id_da_seguranca_nem_da_main(self):
        self.assertIn("; nunca mais que regra com ID, `R-SEGURANCA` ou `R-MAIN`.", linha(REGRA, "- **Dono acima do projeto:**"))


if __name__ == "__main__":
    unittest.main()
