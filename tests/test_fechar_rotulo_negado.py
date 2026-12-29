"""FECHAR-ROTULO-LE-NEGACAO (v049 E1.4059 e E1.4077): o passo 5 não lê caixa desmarcada nem a negação exata do modelo como pedido de
afrouxa-regra. Qualquer outro texto no item para, e a catraca que pede o rótulo segue barrando o merge no passo 4.

Reaproveita o ambiente de `test_fechar.Fechar` (repositório temporário, `gh` e `forge-check` falsos) sem herdar os testes dele. As formas
do item rodam a função `item_pede_rotulo` do script, sem o fechamento em volta, em dois locales; as sondas do review vão até o merge.
"""
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)
from trocar_texto import trocar  # noqa: E402

ROTULO = "- [x] Rótulo `afrouxa-regra`"
PEDIDO = f"{ROTULO} pedido ao dono"
NEGA = f"{ROTULO}: não se aplica"
MODELO = Path(__file__).resolve().parents[1] / ".github" / "pull_request_template.md"
CHAMA = '\nif item_pede_rotulo "$1"; then echo pede; else echo segue; fi'
SONDAS = (  # S1 a S3 do review de 922e78a
    f"{NEGA}; precisa do rótulo do dono",
    f"{NEGA}, contudo o dono deve aplicar",
    f"{NEGA} (motivo longo,\n  mas o dono deve aplicar o rótulo)",
)


class ItemPedeRotulo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fonte = base.SCRIPT.read_text(encoding="utf-8")
        cls.funcao = re.search(r"^item_pede_rotulo\(\) \{\n.*?^\}\n", fonte, re.M | re.S).group(0)

    def confere(self, esperado, *corpos):
        for corpo in corpos:
            for locale in ("C", "C.UTF-8"):
                with self.subTest(corpo=corpo, locale=locale):
                    r = subprocess.run(["bash", "-c", "set -euo pipefail\n" + self.funcao + CHAMA, "_", f"feat: x\n{corpo}"],
                                       env={"PATH": os.environ["PATH"], "LC_ALL": locale}, capture_output=True, encoding="utf-8",
                                       timeout=60)
                    self.assertEqual((r.stdout, r.stderr), (f"{esperado}\n", ""))

    def test_negacao_exata_nao_pede(self):
        self.confere("segue", NEGA, f"{NEGA}.", f"{PEDIDO}: não se aplica", trocar(NEGA, "- [x]", "* [X]"), trocar(NEGA, "- [x]", "1. [x]"))

    def test_o_que_vem_depois_do_item_nao_conta(self):
        self.confere("segue", f"{NEGA}\n- [ ] outro item", f"{NEGA}\n{NEGA}", f"{NEGA}\n\nO motivo, em outro parágrafo: o dono sabe.")

    def test_negacao_exata_com_crlf_nao_pede(self):
        self.confere("segue", f"{NEGA}\r\n\r\nOutro parágrafo.\r")

    def test_texto_do_modelo_marcado_so_nao_pede_com_a_negacao(self):
        # lido do arquivo: se o modelo mudar, a forma aceita no script tem de mudar junto
        linha, = [l for l in MODELO.read_text(encoding="utf-8").splitlines() if "Rótulo `afrouxa-regra`" in l]
        marcada = trocar(linha, "- [ ]", "- [x]")
        negada = f"{marcada}: não se aplica"
        self.confere("pede", marcada)
        self.confere("segue", linha, negada, trocar(negada, "a mudança", "a leva"))  # "a leva": o corpo do lote, do próprio forge-fechar

    def test_outro_texto_depois_da_negacao_pede(self):
        self.confere("pede", *(NEGA + fim for fim in (
            "; precisa do rótulo", ", contudo o dono deve aplicar", ", porém afrouxa", ", PORÉM afrouxa", ", pore\u0301m afrouxa",
            ". O dono ainda vai aplicar", " - o dono ainda vai aplicar", " mais a dispensa", " (motivo)", " (requer o rótulo)",
            ". <!-- aplique o rótulo -->", "; rótulo `afrouxa-regra` pedido ao dono", "..", "\u200b")))

    def test_outra_redacao_pede(self):
        self.confere("pede", PEDIDO, f"{PEDIDO} (não se aplica)", f"{ROTULO} necessário: não se aplica", f"{ROTULO}: aplicado; não se aplica",
                     "- [x] Não se aplica: neutralidade. Rótulo `afrouxa-regra` pedido ao dono")

    def test_negacao_fora_do_comeco_do_item_pede(self):
        self.confere("pede", f"- [x] afrouxa-regra aplicar {NEGA}")

    def test_continuacao_colada_pede(self):
        self.confere("pede", *(f"{NEGA}\n{linha}" for linha in (
            "mas o dono deve aplicar", "<!-- aplique -->", "2. mas o dono deve aplicar", "-")))
        self.confere("pede", f"## Checklist\n\n{NEGA}\nmas o dono deve aplicar")

    def test_continuacao_recuada_pede(self):
        self.confere("pede", *(NEGA + resto for resto in (
            "\n  mas o dono deve aplicar", "\n\n  mas o dono deve aplicar", "\n \n\tmas o dono deve aplicar", "\n  - o dono deve aplicar")))

    def test_falha_da_leitura_pede(self):
        self.funcao = "awk() { return 2; }\n" + self.funcao
        self.confere("pede", NEGA)

    def test_outro_item_marcado_que_pede_vence_o_que_nega(self):
        self.confere("pede", f"{NEGA}\n{PEDIDO}", f"{PEDIDO}\n{NEGA}")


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
        return r.stderr

    def test_nao_se_aplica_segue(self):
        self.segue(NEGA)

    def test_caixa_desmarcada_segue(self):
        self.segue("- [ ] Rótulo `afrouxa-regra` pedido ao dono\n- [ ] Rótulo `afrouxa-regra`: necessário")

    def test_sondas_do_review_param_sem_merge(self):
        for corpo in SONDAS:
            with self.subTest(corpo=corpo):
                self.para(corpo)

    def test_a_parada_pelo_item_diz_como_seguir_quando_nao_se_aplica(self):
        erro = self.para(PEDIDO)
        self.assertIn(f'desmarque a caixa ou deixe o item só com "{NEGA}"', erro)
        self.assertIn("rode de novo com --esperar-rotulo", erro)

    def test_a_catraca_que_pede_o_rotulo_barra_o_item_que_nega(self):
        for catraca in ("catraca\tfail", "catraca (conferência verde, falta rótulo)\tpass"):
            with self.subTest(catraca=catraca):
                (self.estado / "checks").write_text(
                    f"bateria\tpass\t1m\turl\nbateria (python 3.14)\tpass\t1m\turl\n{catraca}\t5s\turl\n", encoding="utf-8")
                self.para(NEGA, passo="parou no passo 4")

    def test_titulo_que_cita_o_rotulo_vence_o_item_que_nega(self):
        self.assertNotIn("desmarque a caixa", self.para(NEGA, titulo="feat: x [afrouxa-regra: R-QA]"))


if __name__ == "__main__":
    unittest.main()
