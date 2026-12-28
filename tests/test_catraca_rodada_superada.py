"""CATRACA-RODADA-SUPERADA-VERMELHA (v049 E1.4144): a rodada superada não fica vermelha e nunca emite o `catraca` exigido."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

YML = (Path(__file__).resolve().parent.parent / ".github" / "workflows" / "catraca.yml").read_text(encoding="utf-8")
PASSO = YML[YML.index("Rodada mais nova no mesmo head decide"):YML.index("\n  catraca:")]
ESPERA = " (conferência verde, falta rótulo)"


def rodada(mais_novas, ultimo, espera=""):
    """Roda o `run` do passo com `gh` falso: (rc, nome do agregador, com o sufixo só se a conferência sai verde)."""
    run = "\n".join(l[10:] for l in PASSO.split("        run: |\n", 1)[1].splitlines())
    with tempfile.TemporaryDirectory() as d:
        gh, saida = Path(d, "gh"), Path(d, "saida")
        gh.write_text(f'#!/bin/sh\ncase "$*" in *check-runs*) {ultimo};; *) echo {mais_novas};; esac\n')
        gh.chmod(0o755)
        saida.touch()
        env = {"PATH": f"{d}:{os.environ['PATH']}", "GITHUB_OUTPUT": str(saida), "HEAD_SHA": "a" * 40, "RUN_ID": "1"}
        rc = subprocess.run(["bash", "-e", "-c", run], env=env, capture_output=True, timeout=30).returncode
        superada = dict(l.split("=", 1) for l in saida.read_text(encoding="utf-8").splitlines()).get("superada", "")
    return rc, "catraca" + ((superada or espera) if rc == 0 else "")


class RodadaSuperada(unittest.TestCase):
    def test_sem_verde_no_head_sai_com_nome_proprio_e_nunca_como_catraca(self):
        for ultimo in ("nenhum", "failure", "cancelled", "timed_out", "action_required", "stale"):
            for espera in ("", ESPERA):  # nenhum `catraca`: o exigido segue faltando (ou no vermelho anterior) e barrando
                with self.subTest(ultimo=ultimo, espera=espera):
                    self.assertEqual(rodada(1, f"echo {ultimo}", espera), (0, "catraca (rodada superada)"))

    def test_verde_em_andamento_ou_api_fora_segue_vermelha(self):
        for ultimo in ("echo success", "echo skipped", "echo neutral", "echo null", "echo in_progress", "echo", "exit 1"):
            with self.subTest(ultimo=ultimo):
                self.assertEqual(rodada(2, ultimo), (1, "catraca"))

    def test_rodada_que_vale_segue_igual_e_nem_le_o_check(self):
        self.assertEqual(rodada(0, "exit 1"), (0, "catraca"))
        self.assertEqual(rodada(0, "exit 1", ESPERA), (0, "catraca" + ESPERA))

    def test_a_saida_do_job_e_o_nome_do_agregador_levam_o_sufixo(self):
        self.assertRegex(PASSO, r"(?m)^        id: rodada$")
        self.assertIn("      espera: ${{ steps.rodada.outputs.superada || steps.regras.outputs.espera }}\n", YML)
        self.assertIn("    name: catraca${{ (needs.conferencia.result == 'success') && needs.conferencia.outputs.espera || '' }}\n", YML)


if __name__ == "__main__":
    unittest.main()
