"""PARECERES-ESPERA-AMARELA (v048 E14.620, B2 do parecer de desenho E14.651): o espera.yml, disparado por pull_request do próprio
repositório, espera por polling o run de CI ou de Catraca do mesmo head e grava o status `pending` (amarelo) com o nome da espera
enquanto o agregador renomeado sai verde, e `success` quando a espera acaba. O script do job roda de verdade com um `gh` e um `sleep`
falsos no PATH; a fixação de 9 itens prende o que o job, o único com `statuses: write`, pode gravar (o ci.yml e o catraca.yml, que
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
      '  *"/statuses"*) [ "$FALHA" = status ] && exit 1; echo "$ATUAL" ;;\n'
      '  *"actions/runs?"*) [ "$FALHA" = runs ] && exit 1; if [ -f "$FALSO_LOG.dormiu" ]; then printf "77 completed failure"; else printf "%s" "$RUNS"; fi ;;\n  *) exit 1 ;;\nesac\n')
SLEEP = '#!/bin/sh\necho dormiu >> "$FALSO_LOG"\ntouch "$FALSO_LOG.dormiu"\n'


def sem_comentarios(texto):
    return re.sub(r"(?m)^\s*#.*$", "", texto)


def script():
    corpo = ESPERA.split("        run: |\n", 1)[1]
    return "\n".join(l[10:] for l in corpo.splitlines() if l.startswith("          ") or not l.strip()) + "\n"


class EsperaRoda(unittest.TestCase):
    def roda(self, fluxo, run, jobs, atual="nenhum", falha="", teto="0", extra=None):
        """`run` é a linha que o jq do gh devolve ("id status conclusao"; vazia = nenhum run ainda); o teto é 0: no máximo uma volta."""
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            for nome, corpo in (("gh", GH), ("sleep", SLEEP)):
                (pasta / nome).write_text(corpo, encoding="utf-8")
                (pasta / nome).chmod(0o755)
            log = pasta / "chamadas"
            env = {"PATH": f"{pasta}:/usr/bin:/bin", "REPO": "o/r", "HEAD_SHA": SHA, "FLUXO": fluxo, "RUNS": run, "TETO": teto,
                   "JOBS": "\n".join(jobs), "ATUAL": atual, "FALHA": falha, "FALSO_LOG": str(log), **(extra or {})}
            r = subprocess.run(["bash", "--noprofile", "--norc", "-c", script()], env=env, capture_output=True, text=True, timeout=30)
            chamadas = log.read_text(encoding="utf-8").splitlines() if log.exists() else []
            return r.returncode, [c for c in chamadas if "-f state=" in c], chamadas

    def test_espera_grava_pending_assim_que_o_job_de_espera_passa_mesmo_com_o_run_em_andamento(self):
        for fluxo, contexto, exato in (("CI", BATERIA, "bateria"), ("Catraca", CATRACA_ESPERA, "catraca")):
            for atual in ("nenhum", "pending", "success"):
                for run in ("77 in_progress -", "77 completed success"):
                    with self.subTest(fluxo=fluxo, atual=atual, run=run):
                        rc, posts, _ = self.roda(fluxo, run, ["lint", contexto], atual)
                        self.assertEqual((rc, len(posts)), (0, 1), posts)
                        self.assertIn("state=pending", posts[0])
                        self.assertIn(f"context={contexto}", posts[0])
                        self.assertNotIn(f"context={exato} -f", posts[0])
                        self.assertIn("statuses/" + SHA, posts[0])

    def test_fim_da_espera_so_vira_success_sobre_o_pending_antigo_com_o_agregador_exato_verde(self):
        for fluxo, contexto, exato in (("CI", BATERIA, "bateria"), ("Catraca", CATRACA_ESPERA, "catraca")):
            with self.subTest(fluxo=fluxo):
                rc, posts, _ = self.roda(fluxo, "77 completed success", ["lint", exato], "pending")
                self.assertEqual((rc, len(posts)), (0, 1))
                self.assertIn("state=success", posts[0])
                self.assertIn(f"context={contexto}", posts[0])
                for atual in ("nenhum", "success", "failure"):  # sem pending antigo: nada a gravar
                    self.assertEqual(self.roda(fluxo, "77 completed success", ["lint", exato], atual)[:2], (0, []))
                # o agregador exato não passou neste run (outro job qualquer): o pending antigo não se apaga
                self.assertEqual(self.roda(fluxo, "77 completed success", ["lint", exato + " (python 3.14)"], "pending")[:2], (0, []))

    def test_run_que_terminou_sem_ser_verde_ou_fluxo_desconhecido_nao_mexe_no_sinal(self):
        for conclusao in ("failure", "cancelled", "skipped", "timed_out", "-"):
            with self.subTest(conclusao=conclusao):
                rc, posts, _ = self.roda("CI", f"77 completed {conclusao}", ["bateria"], "pending")
                self.assertEqual((rc, posts), (0, []))
        self.assertEqual(self.roda("Release", "77 completed success", [BATERIA, "bateria"], "pending"), (0, [], []))

    def test_run_ainda_sem_espera_ou_inexistente_espera_por_polling_e_no_teto_nao_grava(self):
        for run in ("", "77 queued -", "77 in_progress -"):
            with self.subTest(run=run):
                rc, posts, chamadas = self.roda("CI", run, ["lint"], "pending")
                self.assertEqual((rc, posts), (0, []))
                self.assertNotIn("dormiu", chamadas)  # teto 0: sai antes de dormir
        # com teto folgado o laço dorme e volta a perguntar (o gh falso devolve o run terminado depois do primeiro sono)
        rc, posts, chamadas = self.roda("CI", "77 in_progress -", ["lint"], "pending", teto="1000")
        self.assertEqual((rc, posts), (0, []))
        self.assertIn("dormiu", chamadas)
        self.assertEqual(sum("actions/runs?" in c for c in chamadas), 2)

    def test_api_que_nao_le_runs_jobs_ou_status_e_vermelho_e_nao_grava(self):
        for falha, run in (("runs", "77 completed success"), ("jobs", "77 completed success"), ("status", "77 completed success")):
            with self.subTest(falha=falha):
                rc, posts, _ = self.roda("CI", run, ["lint"], "pending", falha=falha)
                self.assertEqual((rc, posts), (1, []))

    def test_a_consulta_pega_os_runs_de_pr_do_head_e_os_jobs_so_contam_os_verdes_deste_run(self):
        _, _, chamadas = self.roda("CI", "77 completed success", [BATERIA])
        runs = next(c for c in chamadas if "actions/runs?" in c)
        self.assertIn(f"head_sha={SHA}", runs)
        self.assertIn("event=pull_request", runs)
        consulta = next(c for c in chamadas if "/jobs" in c)
        self.assertIn("repos/o/r/actions/runs/77/jobs", consulta)
        self.assertIn('select(.conclusion == "success")', consulta)

    def test_rotulo_e_edicao_so_esperam_o_run_de_catraca_nascido_do_evento_e_o_ci_nao_espera(self):
        for acao in ("labeled", "unlabeled", "edited"):
            extra = {"ACAO": acao, "ATUALIZADO": "2026-11-29T10:00:00Z"}
            with self.subTest(acao=acao):
                rc, posts, chamadas = self.roda("CI", "77 completed success", ["bateria"], "pending", extra=extra)
                self.assertEqual((rc, posts, chamadas), (0, [], []))
                rc, posts, chamadas = self.roda("Catraca", "77 completed success", ["lint", "catraca"], "pending", extra=extra)
                self.assertEqual((rc, len(posts)), (0, 1))
                self.assertIn("state=success", posts[0])
                runs = next(c for c in chamadas if "actions/runs?" in c)
                self.assertIn("created_at >= (env.DESDE", runs)
        # fora desses eventos o CI segue esperando e nenhum run e descartado pela data
        rc, posts, chamadas = self.roda("CI", "77 completed success", [BATERIA], extra={"ACAO": "synchronize", "ATUALIZADO": "2026-11-29T10:00:00Z"})
        self.assertEqual((rc, len(posts)), (0, 1))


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
        self.assertIn("          HEAD_SHA: ${{ github.event.pull_request.head.sha }}\n", self.yml)
        self.assertEqual(re.findall(r"statuses/(\S+?)\"", self.run), ["$HEAD_SHA"])
        self.assertEqual(self.run.count("-f state="), 1)  # um POST só

    def test_7_so_pr_do_proprio_repositorio_e_de_gente(self):
        self.assertIn("    if: github.event.pull_request.head.repo.full_name == github.repository && "
                      "github.actor != 'dependabot[bot]'\n", self.yml)
        self.assertRegex(self.yml, r"(?m)^on:\n  pull_request:\n    types: \[opened, synchronize, reopened, labeled, unlabeled, edited\]\n")
        self.assertNotRegex(self.yml, r"workflow_run\b")
        self.assertEqual(re.findall(r"(?m)^        fluxo: (.*)$", self.yml), ["[CI, Catraca]"])

    def test_7b_o_grupo_de_concorrencia_separa_rotulo_e_edicao_do_head(self):
        grupo = re.search(r"(?m)^concurrency:\n  group: (.*)\n  cancel-in-progress: true\n", self.yml)
        self.assertIsNotNone(grupo)
        self.assertIn("github.event.pull_request.number", grupo.group(1))
        self.assertIn("""contains(fromJSON('["labeled","unlabeled","edited"]'), github.event.action) && 'rotulo' || 'head'""",
                      grupo.group(1))

    def test_8_sem_continue_on_error_e_com_timeout(self):
        self.assertNotIn("continue-on-error", self.yml)
        self.assertEqual(re.findall(r"timeout-minutes: (\d+)", self.yml), ["45"])

    def test_9_ci_e_catraca_seguem_sem_nenhuma_escrita_e_os_nomes_batem_com_o_gatilho(self):
        for nome, texto in (("ci.yml", CI), ("catraca.yml", CATRACA)):
            self.assertNotIn("write", sem_comentarios(texto).replace("writes", ""), nome)
            self.assertNotIn("espera-amarela", texto, nome)
        self.assertTrue(CI.startswith("name: CI\n"))
        self.assertTrue(CATRACA.startswith("name: Catraca\n"))


if __name__ == "__main__":
    unittest.main()
