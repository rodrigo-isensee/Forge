"""PR-DE-REGRA-NA-HORA-DA-DECISAO (v048 E14.999, ordem do dono de 28/11 07:48, item 9): a decisão do dono que muda regra
vira PR na hora em que é gravada, sem esperar nova rodada de pedido (R-DECISAO, "Decisão só vale gravada")."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from apoio_regra_id import ler  # noqa: E402

REGRA = "docs/regras/R-DECISAO.md"


def linha(rel, comeco):
    return next((l for l in ler(rel).splitlines() if l.startswith(comeco)), "")


class RegraNaHoraDaDecisao(unittest.TestCase):
    def test_decisao_que_muda_regra_vira_pr_na_hora_em_que_e_gravada(self):
        texto = linha(REGRA, "- **Decisão só vale gravada:**")
        self.assertIn("vai ao pedido ou ao quadro no mesmo turno; a que muda regra vira PR na hora;", texto)


if __name__ == "__main__":
    unittest.main()
