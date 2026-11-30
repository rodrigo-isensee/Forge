"""PARECERES-ESPERA-AMARELA (v048 E14.620, B1 do parecer de desenho E14.651): o espera.yml grava o status `pending` (amarelo) com o nome
da espera enquanto o agregador renomeado sai verde, e `success` quando a espera acaba. O script do job roda de verdade com um `gh`
falso no PATH; a fixação de 9 itens prende o que o job, o único com `statuses: write`, pode gravar (o ci.yml e o catraca.yml, que
rodam o código do PR, seguem sem nenhuma escrita)."""
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

WF = Path(__file__).resolve().parent.parent / ".github" / "workflows"
ESPERA = (WF / "espera.yml").read_text(encoding="utf-8")
CI = (WF / "ci.yml").read_text(encoding="utf-8")
CATRACA = (WF / "catraca.yml").read_text(encoding="utf-8")
SHA = "a" * 40
BATERIA = "bateria (espera parecer)"
CATRACA_ESPERA = "catraca (espera rótulo)"
# o gh falso anota cada chamada; os jobs e o status vêm já filtrados (o filtro jq é do gh e a chamada guarda o texto dele)
GH = ('#!/bin/sh\necho "$*" >> "$FALSO_LOG"\ncase "$*" in\n'
      '  *"-f state="*) exit 0 ;;\n'
      '  *"/jobs"*) [ "$FALHA" = jobs ] && exit 1; printf "%s" "$JOBS" ;;\n'
      '  *"/statuses"*) [ "$FALHA" = status ] && exit 1; echo "$ATUAL" ;;\n  *) exit 1 ;;\nesac\n')


def sem_comentarios(texto):
    return re.sub(r"(?m)^\s*#.*$", "", texto)


def script():
    corpo = ESPERA.split("        run: |\n", 1)[1]
    return "\n".join(l[10:] for l in corpo.splitlines() if l.startswith("          ") or not l.strip()) + "\n"


class EsperaRoda(unittest.TestCase):
    def roda(self, fluxo, conclusao, jobs, atual="nenhum", falha=""):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            (pasta / "gh").write_text(GH, encoding="utf-8")
            (pasta / "gh").chmod(0o755)
            log = pasta / "chamadas"
            env = {"PATH": f"{pasta}:/usr/bin:/bin", "REPO": "o/r", "RUN_ID": "77", "HEAD_SHA": SHA, "FLUXO": fluxo,
                   "CONCLUSAO": conclusao, "JOBS": "\n".join(jobs), "ATUAL": atual, "FALHA": falha, "FALSO_LOG": str(log)}
            r = subprocess.run(["bash", "--noprofile", "--norc", "-c", script()], env=env, capture_output=True, text=True, timeout=30)
            chamadas = log.read_text(encoding="utf-8").splitlines() if log.exists() else []
            return r.returncode, [c for c in chamadas if "-f state=" in c], chamadas

    def test_espera_grava_pending_com_o_nome_da_espera_em_qualquer_estado_antigo(self):
        for fluxo, contexto, exato in (("CI", BATERIA, "bateria"), ("Catraca", CATRACA_ESPERA, "catraca")):
            for atual in ("nenhum", "pending", "success"):
                with self.subTest(fluxo=fluxo, atual=atual):
                    rc, posts, _ = self.roda(fluxo, "success", ["lint", contexto], atual)
                    self.assertEqual((rc, len(posts)), (0, 1), posts)
                    self.assertIn("state=pending", posts[0])
                    self.assertIn(f"context={contexto}", posts[0])
                    self.assertNotIn(f"context={exato} -f", posts[0])
                    self.assertIn("statuses/" + SHA, posts[0])

    def test_fim_da_espera_so_vira_success_sobre_o_pending_antigo_com_o_agregador_exato_verde(self):
        for fluxo, contexto, exato in (("CI", BATERIA, "bateria"), ("Catraca", CATRACA_ESPERA, "catraca")):
            with self.subTest(fluxo=fluxo):
                rc, posts, _ = self.roda(fluxo, "success", ["lint", exato], "pending")
                self.assertEqual((rc, len(posts)), (0, 1))
                self.assertIn("state=success", posts[0])
                self.assertIn(f"context={contexto}", posts[0])
                for atual in ("nenhum", "success", "failure"):  # sem pending antigo: nada a gravar
                    self.assertEqual(self.roda(fluxo, "success", ["lint", exato], atual)[:2], (0, []))
                # o agregador exato não passou neste run (outro job qualquer): o pending antigo não se apaga
                self.assertEqual(self.roda(fluxo, "success", ["lint", exato + " (python 3.14)"], "pending")[:2], (0, []))

    def test_run_que_nao_terminou_verde_ou_fluxo_desconhecido_nao_mexe_no_sinal(self):
        for conclusao in ("failure", "cancelled", "skipped", "timed_out", ""):
            with self.subTest(conclusao=conclusao):
                self.assertEqual(self.roda("CI", conclusao, [BATERIA, "bateria"], "pending"), (0, [], []))
        self.assertEqual(self.roda("Release", "success", [BATERIA, "bateria"], "pending"), (0, [], []))

    def test_api_que_nao_le_jobs_ou_status_e_vermelho_e_nao_grava(self):
        for falha in ("jobs", "status"):
            with self.subTest(falha=falha):
                rc, posts, _ = self.roda("CI", "success", [BATERIA], "pending", falha=falha)
                self.assertEqual((rc, posts), (1, []))

    def test_a_consulta_dos_jobs_so_conta_os_verdes_deste_run(self):
        _, _, chamadas = self.roda("CI", "success", [BATERIA])
        consulta = next(c for c in chamadas if "/jobs" in c)
        self.assertIn("repos/o/r/actions/runs/77/jobs", consulta)
        self.assertIn('select(.conclusion == "success")', consulta)


class FixacaoDoWorkflowDeEspera(unittest.TestCase):
    """Os 9 itens do parecer de desenho (docs/security/v048-espera-amarela.md): o que o job com token de escrita pode gravar."""

    def setUp(self):
        self.yml = sem_comentarios(ESPERA)
        self.run = script()

    def test_1_uma_so_escrita_statuses_write_so_no_job_e_o_nivel_do_workflow_so_le(self):
        self.assertEqual(len(re.findall(r"(?m)^\s+[a-z-]+: write\b", self.yml)), 1)
        topo, job = self.yml.split("\njobs:\n", 1)
        self.assertIn("\npermissions:\n  contents: read\n", topo)
        self.assertNotIn("write", topo)
        self.assertIn("\n    permissions:\n      actions: read", job)
        self.assertRegex(job, r"(?m)^      statuses: write\b")
        self.assertEqual(len(re.findall(r"(?m)^  [a-z-]+:\n", job)), 1)  # um job só

    def test_2_sem_checkout_artefato_nem_outra_acao(self):
        self.assertNotRegex(self.yml, r"(?m)^\s*(- )?uses:")
        self.assertNotIn("checkout", self.yml)
        self.assertNotIn("artifact", self.yml)
        self.assertNotIn("pull_request_target", self.yml)

    def test_3_nenhuma_expressao_dentro_do_run_a_entrada_so_por_env(self):
        self.assertNotIn("${{", self.run)
        env = self.yml.split("        env:\n", 1)[1].split("        run: |", 1)[0]
        for linha in env.splitlines():
            self.assertRegex(linha, r"^          [A-Z_]+: \$\{\{ [a-z_.]+ \}\}$")

    def test_4_o_contexto_gravado_so_e_um_dos_dois_literais_e_nunca_o_exato(self):
        self.assertEqual(re.findall(r'CONTEXTO="([^"]*)"', self.run), [BATERIA, CATRACA_ESPERA])
        self.assertEqual(self.run.count("-f context="), 1)
        self.assertIn('-f context="$CONTEXTO"', self.run)
        self.assertEqual(self.run.count("CONTEXTO="), 2)

    def test_5_o_estado_gravado_so_e_pending_ou_success(self):
        self.assertEqual(sorted(re.findall(r"\bnovo=(\w+)", self.run)), ["pending", "success"])
        self.assertEqual(self.run.count("-f state="), 1)
        self.assertIn('-f state="$novo"', self.run)

    def test_6_o_sha_alvo_e_so_o_head_do_evento(self):
        self.assertIn("          HEAD_SHA: ${{ github.event.workflow_run.head_sha }}\n", self.yml)
        self.assertEqual(re.findall(r"statuses/(\S+?)\"", self.run), ["$HEAD_SHA"])
        self.assertEqual(self.run.count("-f state="), 1)  # um POST só

    def test_7_so_pr_do_proprio_repositorio(self):
        self.assertIn("    if: github.event.workflow_run.event == 'pull_request' && "
                      "github.event.workflow_run.head_repository.full_name == github.repository\n", self.yml)
        self.assertIn("    workflows: [CI, Catraca]\n    types: [completed]\n", self.yml)

    def test_8_sem_continue_on_error_e_com_timeout(self):
        self.assertNotIn("continue-on-error", self.yml)
        self.assertEqual(re.findall(r"timeout-minutes: (\d+)", self.yml), ["5"])

    def test_9_ci_e_catraca_seguem_sem_nenhuma_escrita_e_os_nomes_batem_com_o_gatilho(self):
        for nome, texto in (("ci.yml", CI), ("catraca.yml", CATRACA)):
            self.assertNotIn("write", sem_comentarios(texto).replace("writes", ""), nome)
            self.assertNotIn("espera-amarela", texto, nome)
        self.assertTrue(CI.startswith("name: CI\n"))
        self.assertTrue(CATRACA.startswith("name: Catraca\n"))


if __name__ == "__main__":
    unittest.main()
