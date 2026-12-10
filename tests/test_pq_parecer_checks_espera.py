"""PQ-PARECER-CHECKS-DE-ESPERA (v049 E1.1119): o PQ de CI do brief de parecer (review e QA, com PR) não pede `gh pr checks <n>`
com rc=0, que nunca fecha (`bateria (pareceres)`, `bateria` e `catraca` esperam o parecer e o rótulo por construção): pede os checks
concluídos e verdes fora deles, o mesmo texto do `PQ_DO_CI`, e check pendente ou vermelho segue sem aprovar. Sem rede: o `gh` é o
dublê do tests/test_pre_envio_brief.py."""
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_pre_envio_brief as base  # noqa: E402  (o módulo, não as classes: os testes dele não rodariam de novo aqui)

fc = base.fc

SEM_PR = ({}, None)
SEM_GH = (None, "sem gh")


class PQParecerChecksEspera(unittest.TestCase):
    setUp, gerar = base.Gerar.setUp, base.Gerar.gerar  # o mesmo pedido e o mesmo gh falso, sem herdar os testes do `Gerar`

    def linha_do_ci(self, etapa, pr=base.LeOCiNoBrief.COM_PR):
        linhas = [l for l in self.gerar(etapa, "E1.4", destino="forge:revisor-exemplo", pr=pr).splitlines() if "`gh pr checks 7`" in l]
        self.assertEqual(len(linhas), 1, etapa)
        return linhas[0]

    def test_1_a_linha_do_ci_nao_espera_rc_0(self):
        for etapa in fc.PORTOES_QUE_LEEM_O_CI:
            with self.subTest(etapa=etapa):
                linha = self.linha_do_ci(etapa)
                self.assertNotIn("espera: rc=0", linha)
                self.assertIn("espera: concluídos e verdes", linha)

    def test_2_cita_as_exclusoes_da_constante(self):
        linha = self.linha_do_ci("qa")
        for check in fc.CHECKS_FORA_DA_LINHA_DO_CI:
            self.assertIn(f"`{check}`", linha)
        self.assertIn(fc.FORA_DA_LINHA_DO_CI, linha)
        with mock.patch.object(fc, "FORA_DA_LINHA_DO_CI", "fora `outro-check`"):  # trocar a constante troca a linha
            trocada = self.linha_do_ci("qa")
        self.assertIn("concluídos e verdes fora `outro-check`", trocada)
        self.assertNotIn("`bateria (pareceres)`", trocada)

    def test_3_check_pendente_ou_vermelho_nao_aprova(self):
        linha = self.linha_do_ci("review")
        self.assertIn("aprova só com o CI do head todo verde", linha)
        self.assertIn("check pendente ou vermelho não aprova", linha)

    def test_4_review_e_qa_iguais_e_sem_pr_ou_sem_gh_como_antes(self):
        self.assertEqual(self.linha_do_ci("review"), self.linha_do_ci("qa"))
        for etapa in fc.PORTOES_QUE_LEEM_O_CI:
            with self.subTest(etapa=etapa):
                self.assertIn(fc.SEM_PR_NO_PORTAO, self.gerar(etapa, "E1.4", destino="forge:revisor-exemplo", pr=SEM_PR))
                self.assertIn("aprova só com o CI do head todo verde, e2e incluso (`gh pr checks <n>`), quando houver PR; sem PR, a "
                              "suíte fica para o CI do PR", self.gerar(etapa, "E1.4", destino="forge:revisor-exemplo", pr=SEM_GH))
        seguranca = self.gerar("seguranca", "E1.4", destino="forge:revisor-exemplo", pr=SEM_PR)
        self.assertIn("sem PR para a branch: a suíte inteira fica para o CI do PR; o parecer cita o PQ do autor e não afirma CI verde",
                      seguranca)


if __name__ == "__main__":
    unittest.main()
