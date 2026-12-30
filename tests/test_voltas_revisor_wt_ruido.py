"""VOLTAS-REVISOR-WT-RUIDO (v048 E14.1512): o `forge-check pr` junta numa linha só os `parecer conferido <sha40>` do `## Histórico`
que o git não lê (o 1.º sha e a contagem), no lugar de uma linha por sha que escondia as que importam. Segue violação, como antes."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_revisor_wt import ComParecer  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

FALSOS = ("1" * 40, "2" * 40, "3" * 40)
ILEGIVEL = "o git não lê o commit nem o pai dele"


class IlegiveisNumaLinha(ComParecer):
    def ilegiveis(self):
        rc, saida = self.check("pr", "x", "--ref", "melhoria/x")
        return rc, [linha for linha in saida.splitlines() if ILEGIVEL in linha]

    def test_varios_shas_ilegiveis_dao_uma_linha_com_a_contagem(self):
        self.historico(*FALSOS, FALSOS[0])  # o sha repetido no Histórico conta uma vez
        rc, linhas = self.ilegiveis()
        self.assertEqual(linhas, [f"docs/pedidos: parecer conferido {FALSOS[0][:7]} e mais 2: {ILEGIVEL}; rode git fetch origin {FALSOS[0]} (VOLTAS-REVISOR-WT)"])
        self.assertNotEqual(rc, 0)  # agrupar não afrouxa: a branch de trabalho segue reprovada

    def test_um_sha_ilegivel_segue_sem_contagem(self):
        self.historico(FALSOS[1])
        _, linhas = self.ilegiveis()
        self.assertEqual(linhas, [f"docs/pedidos: parecer conferido {FALSOS[1][:7]}: {ILEGIVEL}; rode git fetch origin {FALSOS[1]} (VOLTAS-REVISOR-WT)"])


if __name__ == "__main__":
    unittest.main()
