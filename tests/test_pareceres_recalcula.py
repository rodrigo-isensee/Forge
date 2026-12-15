"""PARECERES-RECALCULA (v049 E1.2258, cartão VEL-PARECERES-RECALCULA): o parecer é publicado como status de commit
(`parecer-review|qa|seguranca|devops`), que não dispara o CI; o job `bateria (pareceres)` ficava em "falta parecer" até um rerun à mão
(#1438). O pareceres.yml dispara pelo evento `status` e reexecuta só esse job (e o agregador que depende dele) no último run de CI de PR do
head, uma vez por status de parecer verde. O script do job roda de verdade com um `gh` falso no PATH."""
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

ARQ = Path(__file__).resolve().parent.parent / ".github" / "workflows" / "pareceres.yml"
SHA = "b" * 40
# o gh falso anota cada chamada; o run e o job vêm já filtrados (o filtro jq é do gh, e a chamada guarda o texto dele)
GH = ('#!/bin/sh\necho "$*" >> "$FALSO_LOG"\ncase "$*" in\n'
      '  *"-X POST"*) exit 0 ;;\n'
      '  *"/workflows/ci.yml/runs"*) [ "$FALHA" = runs ] && exit 1; printf "%s\\n" "$RUN" ;;\n'
      '  *"/jobs?"*) [ "$FALHA" = jobs ] && exit 1; printf "%s\\n" "$JOB" ;;\n'
      '  *) exit 1 ;;\nesac\n')


def yml():
    return ARQ.read_text(encoding="utf-8")


def sem_comentarios(texto):
    return re.sub(r"(?m)^\s*#.*$", "", texto)


def filtro_job():
    """O filtro do jq vive em env: (FILTRO_JOB); o teste o entrega ao script como o Actions faria."""
    return re.search(r"(?m)^          FILTRO_JOB: >-\n\s+(.*)\n", yml()).group(1)


def script():
    corpo = yml().split("        run: |\n", 1)[1]
    return "\n".join(l[10:] for l in corpo.splitlines() if l.startswith("          ") or not l.strip()) + "\n"


class PareceresRecalculaRoda(unittest.TestCase):
    def roda(self, contexto="parecer-review", estado="success", run="77 completed", job="555", falha=""):
        """Devolve (rc, POSTs, todas as chamadas)."""
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            (pasta / "gh").write_text(GH, encoding="utf-8")
            (pasta / "gh").chmod(0o755)
            log = pasta / "chamadas"
            env = {"PATH": f"{pasta}:/usr/bin:/bin", "REPO": "o/r", "SHA": SHA, "CONTEXTO": contexto, "ESTADO": estado,
                   "RUN": run, "JOB": job, "FALHA": falha, "FALSO_LOG": str(log), "TMPDIR": tmp, "FILTRO_JOB": filtro_job()}
            r = subprocess.run(["bash", "--noprofile", "--norc", "-c", script()], env=env, capture_output=True, text=True, timeout=30)
            chamadas = log.read_text(encoding="utf-8").splitlines() if log.exists() else []
            return r.returncode, [c for c in chamadas if "-X POST" in c], chamadas

    def test_parecer_verde_reexecuta_so_o_job_de_pareceres_do_ultimo_run_do_head(self):
        for contexto in ("parecer-review", "parecer-qa", "parecer-seguranca", "parecer-devops"):
            with self.subTest(contexto):
                rc, posts, chamadas = self.roda(contexto=contexto)
                self.assertEqual(rc, 0)
                self.assertEqual(posts, ["api -X POST repos/o/r/actions/jobs/555/rerun"])
                self.assertIn(f"head_sha={SHA}", chamadas[0])
                self.assertIn("event=pull_request", chamadas[0])

    def test_status_que_nao_e_parecer_ou_nao_e_verde_nao_chama_nem_a_api(self):
        for contexto, estado in (("bateria (espera parecer)", "success"), ("catraca", "success"), ("parecer-outro", "success"),
                                 ("parecer-review-x", "success"), ("parecer-review", "pending"), ("parecer-review", "failure"),
                                 ("parecer-review", "error")):
            with self.subTest(contexto=contexto, estado=estado):
                rc, posts, chamadas = self.roda(contexto=contexto, estado=estado)
                self.assertEqual((rc, posts, chamadas), (0, [], []))

    def test_sem_run_run_em_andamento_ou_sem_job_a_reexecutar_nao_posta(self):
        for rotulo, args in (("sem run", {"run": ""}), ("run em andamento", {"run": "77 in_progress"}),
                             ("run na fila", {"run": "77 queued"}), ("pareceres verde e agregador pronto", {"job": ""})):
            with self.subTest(rotulo):
                rc, posts, _ = self.roda(**args)
                self.assertEqual((rc, posts), (0, []))

    def test_falha_da_api_ou_id_fora_da_forma_sai_vermelho_sem_postar(self):
        for rotulo, args in (("runs", {"falha": "runs"}), ("jobs", {"falha": "jobs"}), ("id", {"job": "5; rm -rf /"}),
                             ("id vazio de digito", {"job": "abc"})):
            with self.subTest(rotulo):
                rc, posts, _ = self.roda(**args)
                self.assertNotEqual(rc, 0)
                self.assertEqual(posts, [])


class PareceresRecalculaEstatico(unittest.TestCase):
    def setUp(self):
        self.y = yml()
        self.s = sem_comentarios(self.y)

    def test_gatilho_e_so_o_evento_status(self):
        self.assertRegex(self.s, r"(?m)^on:\n  status:\n")
        self.assertEqual(re.findall(r"(?m)^  ([a-z_]+):", self.s.split("concurrency:")[0].split("on:")[1]), ["status"])

    def test_permissao_minima_sem_checkout_nem_pulo_de_check(self):
        self.assertEqual(self.s.count("actions: write"), 1)
        self.assertNotRegex(self.s, r"(?m)^\s+(contents|statuses|pull-requests|checks|issues): write")
        self.assertIn("timeout-minutes:", self.s)
        self.assertNotIn("checkout", self.s)
        self.assertNotIn("continue-on-error", self.s)
        self.assertNotIn("${{", script())  # entrada não confiável só por env
        self.assertNotIn("pull_request_target", self.s)

    def test_so_repositorio_proprio_e_um_job_por_head_sem_cancelar(self):
        self.assertIn("github.event.repository.full_name == github.repository", self.s)
        grupo = re.search(r"(?m)^concurrency:\n  group: (.*)\n  cancel-in-progress: false\n", self.s)
        self.assertIsNotNone(grupo)
        self.assertIn("github.event.sha", grupo.group(1))

    def test_o_ci_continua_sem_escrita_e_so_o_job_de_pareceres_e_reexecutado(self):
        self.assertEqual(sem_comentarios(self.y).count("-X POST"), 1)
        self.assertEqual(sem_comentarios(self.y).count('select(.name == "bateria (pareceres)")'), 1)
        self.assertEqual(script().count("/rerun"), 1)


if __name__ == "__main__":
    unittest.main()
