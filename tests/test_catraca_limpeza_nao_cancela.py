"""LIMPEZA-CANCELA-CATRACA (v048 E14.1395): nenhuma limpeza nem concorrência cancela a rodada da catraca (#1136: rodadas
46901991952, 46908451160 e 46908902205 canceladas pela concorrência da própria Catraca; a Obsoletas só cancela o ci.yml)."""
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
WF = RAIZ / ".github" / "workflows"
CATRACA = (WF / "catraca.yml").read_text(encoding="utf-8")
OBSOLETAS = (WF / "obsoletas.yml").read_text(encoding="utf-8")


class LimpezaNaoCancelaCatraca(unittest.TestCase):
    def test_concorrencia_da_catraca_nao_cancela_em_andamento(self):
        m = re.search(r"(?m)^concurrency:\n  group: .+\n  cancel-in-progress: (.+)\n", CATRACA)
        self.assertIsNotNone(m, "catraca.yml sem bloco concurrency")
        self.assertEqual(m.group(1).strip(), "false", "a concorrência cancela a rodada da catraca em andamento")

    def test_nenhum_passo_cancela_run_da_catraca(self):
        self.assertNotIn("gh run cancel", CATRACA)
        self.assertNotIn("catraca.yml", OBSOLETAS)
        for alvo in re.findall(r"actions/workflows/([\w.-]+)/runs", OBSOLETAS):
            self.assertEqual(alvo, "ci.yml", f"a Obsoletas lista runs de {alvo}, não só do ci.yml")

    def test_ha_um_unico_workflow_que_cancela_e_so_o_ci(self):
        for f in WF.glob("*.yml"):
            txt = f.read_text(encoding="utf-8")
            if "gh run cancel" in txt:
                self.assertEqual(f.name, "obsoletas.yml", f"{f.name} cancela runs")

    def test_agregador_segue_reprovando_cancelado_manual(self):
        self.assertRegex(CATRACA, r"(?m)^    if: always\(\)\s*$")
        self.assertIn('[ "$CONFERENCIA" = success ]', CATRACA)

    def test_causa_registrada_no_comentario(self):
        for run in ("46901991952", "46908451160", "46908902205"):
            self.assertIn(run, CATRACA)

    def test_conferencia_sai_vermelha_com_rodada_mais_nova_no_mesmo_head(self):
        """E14.1401: o verde velho não vale enquanto a rodada nova não criou o job catraca."""
        i = CATRACA.index("Rodada mais nova no mesmo head decide")
        passo = CATRACA[i:CATRACA.index("\n  catraca:", i)]
        self.assertIn("actions/workflows/catraca.yml/runs?head_sha=", passo)
        self.assertIn(".id > $RUN_ID", passo)
        self.assertIn("RUN_ID: ${{ github.run_id }}", passo)
        self.assertIn('[ "$mais_novas" = 0 ] ||', passo)
        self.assertIn("esta não decide\"; exit 1; }", passo)
        self.assertNotIn("continue-on-error", passo)
        self.assertNotIn("if:", passo, "o passo roda sempre que os anteriores passaram")

    def test_rodada_mais_nova_so_conta_a_do_mesmo_pr(self):
        """A2: evento, ramo e repositório de origem também filtram (run de outro PR no mesmo sha não reprova este)."""
        i = CATRACA.index("Rodada mais nova no mesmo head decide")
        passo = CATRACA[i:CATRACA.index("\n  catraca:", i)]
        self.assertIn('.event == \\"pull_request\\"', passo)
        self.assertIn(".head_branch == env.HEAD_REF", passo)
        self.assertIn(".head_repository.full_name == env.HEAD_REPO", passo)
        self.assertIn("HEAD_REF: ${{ github.event.pull_request.head.ref }}", passo)
        self.assertIn("HEAD_REPO: ${{ github.event.pull_request.head.repo.full_name }}", passo)

    def test_passo_da_rodada_nova_e_o_ultimo_da_conferencia(self):
        conf = CATRACA[CATRACA.index("  conferencia:"):CATRACA.index("\n  catraca:")]
        nomes = re.findall(r"(?m)^      - (?:name|uses): (.+)$", conf)
        self.assertTrue(nomes[-1].startswith("Rodada mais nova"), nomes)


if __name__ == "__main__":
    unittest.main()
