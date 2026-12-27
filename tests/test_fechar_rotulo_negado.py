"""FECHAR-ROTULO-LE-NEGACAO (v049 E1.4059): o passo 5 não lê caixa desmarcada nem item que nega o rótulo como pedido de afrouxa-regra.

Na dúvida para, e a catraca que pede o rótulo segue barrando o merge no passo 4. Reaproveita o ambiente de `test_fechar.Fechar`
(repositório temporário, `gh` e `forge-check` falsos) sem herdar os testes dele.
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)

ROTULO = "- [x] Rótulo `afrouxa-regra`"
PEDIDO = f"{ROTULO} pedido ao dono"


class FecharRotuloNegado(unittest.TestCase):
    setUp = base.Fechar.setUp
    tearDown = base.Fechar.tearDown
    git = base.Fechar.git
    fechar = base.Fechar.fechar
    chamadas = base.Fechar.chamadas

    def rodar(self, corpo, titulo="feat: x"):
        (self.estado / "texto").write_text(f"{titulo}\n{corpo}\n", encoding="utf-8")
        return self.fechar("p1", "--ref", "melhoria/x")

    def mesclou(self):
        return any("pr merge" in c for c in self.chamadas())

    def segue(self, corpo):
        r = self.rodar(corpo)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertTrue(self.mesclou(), r.stderr + r.stdout)

    def para(self, corpo, passo="parou no passo 5", titulo="feat: x"):
        r = self.rodar(corpo, titulo)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn(passo, r.stderr)
        self.assertFalse(self.mesclou())

    def test_nao_se_aplica_segue(self):
        self.segue(f"{ROTULO}: não se aplica")

    def test_nao_se_aplica_com_motivo_segue(self):
        self.segue(f"{ROTULO}: não se aplica (põe de volta a conferência de 16 mutantes)")

    def test_pedido_ao_dono_nao_se_aplica_segue(self):
        self.segue(f"{PEDIDO} (não se aplica: aperta um controle)")

    def test_nao_se_aplica_com_crlf_segue(self):
        self.segue(f"{PEDIDO} (não se aplica)\r")

    def test_caixa_desmarcada_segue(self):
        self.segue("- [ ] Rótulo `afrouxa-regra` pedido ao dono\n- [ ] Rótulo `afrouxa-regra`: necessário")

    def test_a_catraca_que_pede_o_rotulo_barra_o_item_que_nega(self):
        for catraca in ("catraca\tfail", "catraca (conferência verde, falta rótulo)\tpass"):
            with self.subTest(catraca=catraca):
                (self.estado / "checks").write_text(
                    f"bateria\tpass\t1m\turl\nbateria (python 3.14)\tpass\t1m\turl\n{catraca}\t5s\turl\n", encoding="utf-8")
                self.para(f"{ROTULO}: não se aplica", passo="parou no passo 4")

    def test_na_duvida_para(self):
        for item in (
            f"{PEDIDO} (não afrouxa: o rótulo vem pelo arquivo protegido)",  # nega o afrouxamento, não o rótulo
            f"{ROTULO} necessário, sem afrouxar",
            f"{ROTULO}: não se aplica mais a dispensa",  # a negação é de outra coisa
            f"{ROTULO}: não se aplica, mas a catraca o pede",
            f"{ROTULO}: não se aplica (a catraca o exige pelo arquivo protegido)",
            f"{ROTULO}: aplicado; a dispensa não se aplica",
            "- [x] Não se aplica: neutralidade. Rótulo `afrouxa-regra` pedido ao dono",
        ):
            with self.subTest(item=item):
                self.para(item)

    def test_outro_item_marcado_que_pede_vence_o_que_nega(self):
        self.para(f"{ROTULO}: não se aplica\n{PEDIDO}")

    def test_titulo_que_cita_o_rotulo_vence_o_item_que_nega(self):
        self.para(f"{ROTULO}: não se aplica", titulo="feat: x [afrouxa-regra: R-QA]")


if __name__ == "__main__":
    unittest.main()
