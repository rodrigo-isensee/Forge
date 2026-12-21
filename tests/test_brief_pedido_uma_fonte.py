"""BRIEF-PEDIDO-UMA-FONTE (v049 E1.3034): o cabeçalho `Pedido:` do brief gerado sai do `id:` do arquivo do pedido, a mesma fonte
do `comece por`, das `decisões:` e do `forge-fechar`; com o argumento diferente do `id:`, vale o `id:`. Sem rede: o preparo é o do
`BriefComum` (pareceres, estado da branch, PR e Base-sha falsos)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_forge_copia import BriefComum  # noqa: E402


class PedidoDeUmaFonte(BriefComum, unittest.TestCase):
    def cabecalho(self, saida):
        return [linha for linha in saida.splitlines() if linha.startswith("Pedido:")]

    def test_id_diferente_do_argumento_vale_o_id(self):
        saida, rc, erros = self.gerar(id_="v999")  # o arquivo é p.md e o argumento é "p"
        self.assertEqual(rc, 0, erros)
        self.assertEqual(self.cabecalho(saida), ["Pedido: v999"])
        self.assertIn("- comece por `forge-check proximo v999 --etapa E1.1`", saida)  # a mesma fonte do resto do brief

    def test_id_igual_ao_argumento_segue_igual(self):
        saida, rc, erros = self.gerar(id_="p")
        self.assertEqual(rc, 0, erros)
        self.assertEqual(self.cabecalho(saida), ["Pedido: p"])

    def test_id_fora_da_forma_sai_preencher_e_nao_o_argumento(self):
        saida, rc, erros = self.gerar(id_="p`rm")
        self.assertEqual(rc, 0, erros)
        self.assertEqual(self.cabecalho(saida), [f"Pedido: {self.fc.PREENCHER}"])


if __name__ == "__main__":
    unittest.main()
