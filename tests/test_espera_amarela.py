"""PARECERES-ESPERA-AMARELA (v048 E14.620) e ESPERA-NAO-SEGURA-MAQUINA (v048 E14.1151): o espera.yml dispara pelo evento de conclusão
(workflow_run completed) do run de CI ou de Catraca, lê os jobs desse run uma vez e grava o status `pending` (amarelo) com o nome da
espera enquanto o agregador renomeado sai verde, e `success` quando a espera acaba. Nenhum job fica em laço de espera: não há
`while`, `sleep` nem consulta à lista de runs, e o job termina numa passada. O script do job roda de verdade com um `gh` e um `sleep`
falsos no PATH; a fixação de 9 itens prende o que o job, o único com `statuses: write`, pode gravar (o ci.yml e o catraca.yml, que
rodam o código do PR, seguem sem nenhuma escrita)."""
import json
import re
import shutil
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
BATERIA_JOB = "bateria (suíte verde, falta parecer)"  # o job agregador em espera (E1.83): nome próprio, nunca o do status
CATRACA_JOB = "catraca (conferência verde, falta rótulo)"
# o gh falso anota cada chamada; os jobs e o status vêm já filtrados (a chamada guarda o texto do filtro, que roda em FiltrosComJqReal)
GH = ('#!/bin/sh\necho "$*" >> "$FALSO_LOG"\ncase "$*" in\n'
      '  *"-f state="*) exit 0 ;;\n'
      '  *"/jobs"*) [ "$FALHA" = jobs ] && exit 1; n=$(grep -c /jobs "$FALSO_LOG")\n'
      '    case "$FALHA" in jobs404) n=0 ;; jobs404x2) [ "$n" -gt 2 ] && n=9 ;; *) n=9 ;; esac\n'
      '    [ "$n" -lt 9 ] && { echo "gh: Not Found (HTTP 404)" >&2; exit 1; }; printf "%s" "$JOBS" ;;\n'
      '  *"/statuses"*) [ "$FALHA" = status ] && exit 1; echo "$ATUAL" ;;\n  *) exit 1 ;;\nesac\n')
# o gh de FiltrosComJqReal: JOBS e ATUAL são o JSON cru da API, e o `--jq` da chamada roda no jq de verdade, com o ambiente do script
GH_JQ = ('#!/bin/sh\necho "$*" >> "$FALSO_LOG"\ncase "$*" in\n  *"-f state="*) exit 0 ;;\n'
         '  *"/jobs"*) corpo=$JOBS ;;\n  *"/statuses"*) corpo=$ATUAL ;;\n  *) exit 1 ;;\nesac\n'
         '[ "$3" = --jq ] || exit 1\nprintf "%s" "$corpo" | jq -r "$4"\n')
SLEEP = '#!/bin/sh\necho dormiu >> "$FALSO_LOG"\n'


def sem_comentarios(texto):
    return re.sub(r"(?m)^\s*#.*$", "", texto)


def script():
    corpo = ESPERA.split("        run: |\n", 1)[1]
    return "\n".join(l[10:] for l in corpo.splitlines() if l.startswith("          ") or not l.strip()) + "\n"


class EsperaRoda(unittest.TestCase):
    def roda(self, fluxo, conclusao, jobs, atual="nenhum", falha="", gh=GH):
        """`conclusao` é a do run que disparou o evento; os `jobs` são os verdes dele; devolve (rc, POSTs, todas as chamadas)."""
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            for nome, corpo in (("gh", gh), ("sleep", SLEEP)):
                (pasta / nome).write_text(corpo, encoding="utf-8")
                (pasta / nome).chmod(0o755)
            log = pasta / "chamadas"
            env = {"PATH": f"{pasta}:/usr/bin:/bin", "REPO": "o/r", "HEAD_SHA": SHA, "FLUXO": fluxo, "RUN_ID": "77",
                   "CONCLUSAO": conclusao, "JOBS": "\n".join(jobs), "ATUAL": atual, "FALHA": falha, "FALSO_LOG": str(log), "TMPDIR": tmp}
            r = subprocess.run(["bash", "--noprofile", "--norc", "-c", script()], env=env, capture_output=True, text=True, timeout=30)
            chamadas = log.read_text(encoding="utf-8").splitlines() if log.exists() else []
            return r.returncode, [c for c in chamadas if "-f state=" in c], chamadas

    def test_job_de_espera_verde_grava_pending_seja_qual_for_a_conclusao_do_run(self):
        for fluxo, contexto, exato, job in (("CI", BATERIA, "bateria", BATERIA_JOB), ("Catraca", CATRACA_ESPERA, "catraca", CATRACA_JOB)):
            for atual in ("nenhum", "pending", "success"):
                for conclusao in ("success", "failure"):
                    with self.subTest(fluxo=fluxo, atual=atual, conclusao=conclusao):
                        rc, posts, _ = self.roda(fluxo, conclusao, ["lint", job], atual)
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

    def test_run_que_terminou_sem_ser_verde_ou_fluxo_desconhecido_nao_mexe_no_sinal(self):
        for conclusao in ("failure", "cancelled", "skipped", "timed_out", ""):
            with self.subTest(conclusao=conclusao):
                rc, posts, _ = self.roda("CI", conclusao, ["bateria"], "pending")
                self.assertEqual((rc, posts), (0, []))
        self.assertEqual(self.roda("Release", "success", [BATERIA_JOB, "bateria"], "pending"), (0, [], []))

    def test_api_que_nao_le_jobs_ou_status_e_vermelho_e_nao_grava(self):
        for falha in ("jobs", "status"):
            with self.subTest(falha=falha):
                rc, posts, _ = self.roda("CI", "success", ["bateria"], "pending", falha=falha)
                self.assertEqual((rc, posts), (1, []))

    def test_404_transitorio_na_leitura_dos_jobs_vira_nova_tentativa_e_nao_vermelho(self):
        """ESPERA-404-NA-ABERTURA (v049 E1.171): dois 404 e depois a leitura certa gravam o pending, com 2 pausas de 5 s."""
        rc, posts, chamadas = self.roda("CI", "success", [BATERIA_JOB], falha="jobs404x2")
        self.assertEqual((rc, len(posts), chamadas.count("dormiu"), len([c for c in chamadas if "/jobs" in c])), (0, 1, 2, 3))
        self.assertIn("state=pending", posts[0])

    def test_404_que_persiste_e_vermelho_depois_de_3_leituras_e_nunca_grava(self):
        """O 404 permanente (run apagado, token sem leitura) não vira verde nem amarelo falso: 3 leituras, 2 pausas, rc 1, sem POST."""
        for atual in ("nenhum", "pending"):
            with self.subTest(atual=atual):
                rc, posts, chamadas = self.roda("CI", "success", ["bateria"], atual, falha="jobs404")
                self.assertEqual((rc, posts, chamadas.count("dormiu"), len([c for c in chamadas if "/jobs" in c])), (1, [], 2, 3))

    def test_erro_que_nao_e_404_nao_tem_nova_tentativa(self):
        rc, posts, chamadas = self.roda("CI", "success", ["bateria"], "pending", falha="jobs")
        self.assertEqual((rc, posts, chamadas.count("dormiu"), len(chamadas)), (1, [], 0, 1))

    def test_a_consulta_e_so_dos_jobs_verdes_do_run_que_disparou_o_evento(self):
        _, _, chamadas = self.roda("CI", "success", [BATERIA_JOB])
        consulta = next(c for c in chamadas if "/jobs" in c)
        self.assertIn("repos/o/r/actions/runs/77/jobs", consulta)
        self.assertIn('select(.conclusion == "success")', consulta)

    def test_nenhum_job_fica_em_laco_de_espera(self):
        """E14.1151: o script não dorme nem consulta a lista de runs, em nenhum caminho, e o YAML não tem laço."""
        casos = (("CI", "success", [BATERIA_JOB], "nenhum"), ("CI", "success", ["bateria"], "pending"), ("Catraca", "failure", [], "pending"),
                 ("CI", "success", ["lint"], "pending"))
        for fluxo, conclusao, jobs, atual in casos:
            with self.subTest(fluxo=fluxo, jobs=jobs):
                _, _, chamadas = self.roda(fluxo, conclusao, jobs, atual)
                self.assertNotIn("dormiu", chamadas)
                self.assertFalse([c for c in chamadas if "actions/runs?" in c], chamadas)
        run, yml = script(), sem_comentarios(ESPERA)
        for laco in (r"\bwhile\b", r"\buntil\b", r"\bSECONDS\b", r"\bTETO\b", r"\bINTERVALO\b"):
            self.assertNotRegex(run, laco)
        # ESPERA-404-NA-ABERTURA: a única repetição é a nova tentativa do 404, 3 voltas e 5 s (um laço de espera de verdade não cabe aqui)
        self.assertEqual(re.findall(r"\bfor\b[^\n]*", run), ["for t in 1 2 3; do"])
        self.assertEqual(re.findall(r"\bsleep\b[^\n]*", run), ["sleep 5"])
        self.assertNotIn("actions/runs?", run)
        self.assertNotRegex(yml, r"(?m)^\s+(matrix|strategy):")
        self.assertEqual(self.roda("CI", "success", [BATERIA_JOB])[2].count("dormiu"), 0)
        self.assertLessEqual(int(re.findall(r"timeout-minutes: (\d+)", yml)[0]), 5)  # um passe curto, não os 45 min da espera


class FiltrosComJqReal(unittest.TestCase):
    """E900.584: os dois filtros do espera.yml rodam com o `jq` real sobre JSON no formato da API."""
    FLUXOS = (("CI", BATERIA, "bateria", BATERIA_JOB), ("Catraca", CATRACA_ESPERA, "catraca", CATRACA_JOB))

    def setUp(self):
        # teste que não rodou não aprova: sem `jq`, falha em vez de pular
        self.assertIsNotNone(shutil.which("jq", path="/usr/bin:/bin"), "jq ausente: o ubuntu do CI traz; instale-o para rodar este teste")

    def estados(self, fluxo, jobs, sinais=()):
        """Os estados gravados; `jobs` são pares (nome, conclusão) e `sinais`, pares (contexto, estado) do mais novo ao mais antigo."""
        corpo = json.dumps({"jobs": [{"name": n, "conclusion": c} for n, c in jobs]})
        atual = json.dumps([{"context": c, "state": e} for c, e in sinais])
        rc, posts, _ = EsperaRoda.roda(self, fluxo, "success", [corpo], atual, gh=GH_JQ)
        self.assertEqual(rc, 0)
        return [re.search(r"-f state=(\w+)", p).group(1) for p in posts]

    def test_so_o_job_verde_conta(self):
        for fluxo, contexto, exato, espera in self.FLUXOS:
            with self.subTest(fluxo=fluxo):
                self.assertEqual(self.estados(fluxo, [("lint", "success"), (espera, "success")]), ["pending"])
                for conclusao in ("failure", "cancelled", "skipped", None):
                    self.assertEqual(self.estados(fluxo, [(espera, conclusao), (exato, conclusao)], [(contexto, "pending")]), [])

    def test_so_o_sinal_mais_novo_do_proprio_contexto_conta(self):
        for fluxo, contexto, exato, _ in self.FLUXOS:
            verde = [(exato, "success")]
            with self.subTest(fluxo=fluxo):
                self.assertEqual(self.estados(fluxo, verde, [("outro", "success"), (contexto, "pending"), (contexto, "success")]), ["success"])
                for sinais in ([], [("outro", "pending")], [(contexto, "success"), (contexto, "pending")]):
                    self.assertEqual(self.estados(fluxo, verde, sinais), [], sinais)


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

    def test_6_o_sha_alvo_e_so_o_head_do_run_que_disparou_o_evento(self):
        self.assertIn("          HEAD_SHA: ${{ github.event.workflow_run.head_sha }}\n", self.yml)
        self.assertEqual(re.findall(r"statuses/(\S+?)\"", self.run), ["$HEAD_SHA"])
        self.assertEqual(self.run.count("-f state="), 1)  # um POST só

    def test_7_so_workflow_run_de_ci_ou_catraca_de_pr_do_proprio_repositorio_e_de_gente(self):
        self.assertIn("    if: github.event.workflow_run.event == 'pull_request' && "
                      "github.event.workflow_run.head_repository.full_name == github.repository && "
                      "github.actor != 'dependabot[bot]'\n", self.yml)
        self.assertRegex(self.yml, r"(?m)^on:\n  workflow_run:  # zizmor: ignore\[dangerous-triggers\] [^\n]*\n    workflows: \[CI, Catraca\]\n    types: \[completed\]\n")
        self.assertNotRegex(self.yml, r"(?m)^\s+pull_request:")  # sem disparo junto com o PR: o job só nasce com o run concluído

    def test_7b_o_grupo_de_concorrencia_e_por_head_e_fluxo_e_nao_cancela(self):
        grupo = re.search(r"(?m)^concurrency:\n  group: (.*)\n  cancel-in-progress: false\n", self.yml)
        self.assertIsNotNone(grupo)
        self.assertIn("github.event.workflow_run.head_sha", grupo.group(1))
        self.assertIn("github.event.workflow_run.name", grupo.group(1))

    def test_7c_o_gatilho_endurecido_traz_a_supressao_do_zizmor_so_nessa_linha_e_com_justificativa(self):
        """O zizmor reprova workflow_run (dangerous-triggers); a supressão é por linha, só no gatilho, e o job não tem checkout."""
        supressoes = re.findall(r"(?m)^.*zizmor: ignore.*$", ESPERA)
        self.assertEqual(len(supressoes), 1, supressoes)
        self.assertRegex(supressoes[0], r"^  workflow_run:  # zizmor: ignore\[dangerous-triggers\] \S+")
        self.assertNotRegex(self.yml, r"(?m)^\s+(-\s+)?uses:")
        self.assertIn("actions: read", self.yml)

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
