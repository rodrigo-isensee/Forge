"""PARECERES-RECALCULA (v049 E1.2258, cartão VEL-PARECERES-RECALCULA): o parecer é publicado como status de commit
(`parecer-review|qa|seguranca|devops`), que não dispara o CI; o job `bateria (pareceres)` ficava em "falta parecer" até um rerun à mão
(#1438). O pareceres.yml dispara pelo evento `status` e reexecuta só esse job (e o agregador que depende dele) no último run de CI de PR do
head, uma vez por status de parecer verde. O script do job roda de verdade com um `gh` falso no PATH."""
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

ARQ = Path(__file__).resolve().parent.parent / ".github" / "workflows" / "pareceres.yml"
SHA = "a" * 40  # o commit do status (o Revisar-sha), ancestral do head do PR
HEAD = "b" * 40  # o head do PR, o único sha com run de CI
# o gh falso anota cada chamada; o PR, o run e o job vêm já filtrados (o filtro jq é do gh, e a chamada guarda o texto dele). O run só
# existe para o head do PR, pelo valor exato de head_sha: buscar pelo sha ancestral do status não acha nada (A1 do PR 1501).
GH = ('#!/bin/sh\necho "$*" >> "$FALSO_LOG"\ncase "$*" in\n'
      '  *"-X POST"*) exit 0 ;;\n'
      '  *"repos/o/r/commits/$SHA/pulls "*) [ "$FALHA" = pulls ] && exit 1; printf "%s\\n" "$HEAD_PR" ;;\n'
      '  *"/workflows/ci.yml/runs -f head_sha=$HEAD -f "*) [ "$FALHA" = runs ] && exit 1; printf "%s\\n" "$RUN" ;;\n'
      '  *"/workflows/ci.yml/runs"*) [ "$FALHA" = runs ] && exit 1; echo ;;\n'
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
    def roda(self, contexto="parecer-review", estado="success", run="77 completed", job="555", falha="", head_pr=HEAD):
        """Devolve (rc, POSTs, todas as chamadas); a saída padrão fica em self.saida."""
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            (pasta / "gh").write_text(GH, encoding="utf-8")
            (pasta / "gh").chmod(0o755)
            log = pasta / "chamadas"
            env = {"PATH": f"{pasta}:/usr/bin:/bin", "REPO": "o/r", "SHA": SHA, "CONTEXTO": contexto, "ESTADO": estado,
                   "HEAD": HEAD, "HEAD_PR": head_pr, "RUN": run, "JOB": job, "FALHA": falha, "FALSO_LOG": str(log), "TMPDIR": tmp, "FILTRO_JOB": filtro_job()}
            r = subprocess.run(["bash", "--noprofile", "--norc", "-c", script()], env=env, capture_output=True, text=True, timeout=30)
            self.saida = r.stdout
            chamadas = log.read_text(encoding="utf-8").splitlines() if log.exists() else []
            return r.returncode, [c for c in chamadas if "-X POST" in c], chamadas

    def test_parecer_verde_reexecuta_so_o_job_de_pareceres_do_ultimo_run_do_head(self):
        for contexto in ("parecer-review", "parecer-qa", "parecer-seguranca", "parecer-devops"):
            with self.subTest(contexto):
                rc, posts, chamadas = self.roda(contexto=contexto)
                self.assertEqual(rc, 0)
                self.assertEqual(posts, ["api -X POST repos/o/r/actions/jobs/555/rerun"])
                self.assertIn(f"repos/o/r/commits/{SHA}/pulls", chamadas[0])
                self.assertIn(f"head_sha={HEAD} ", chamadas[1])
                self.assertIn("event=pull_request", chamadas[1])

    def test_status_no_commit_ancestral_reexecuta_o_run_do_head_do_pr(self):
        """A1 do PR 1501: o parecer vai no Revisar-sha, ancestral do head; o run do sha do status é o velho (ou nenhum)."""
        rc, posts, chamadas = self.roda()
        self.assertEqual((rc, posts), (0, ["api -X POST repos/o/r/actions/jobs/555/rerun"]))
        self.assertFalse([c for c in chamadas if f"head_sha={SHA}" in c])

    def test_sem_pr_aberto_com_o_commit_nao_busca_run_nem_posta(self):
        rc, posts, chamadas = self.roda(head_pr="")
        self.assertEqual((rc, posts), (0, []))
        self.assertEqual(len(chamadas), 1)

    def test_run_em_andamento_deixa_aviso_no_log(self):
        rc, posts, _ = self.roda(run="77 in_progress")
        self.assertEqual((rc, posts), (0, []))
        self.assertIn("::warning::", self.saida)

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
        for rotulo, args in (("pulls", {"falha": "pulls"}), ("runs", {"falha": "runs"}), ("jobs", {"falha": "jobs"}), ("id", {"job": "5; rm -rf /"}),
                             ("id vazio de digito", {"job": "abc"})):
            with self.subTest(rotulo):
                rc, posts, _ = self.roda(**args)
                self.assertNotEqual(rc, 0)
                self.assertEqual(posts, [])


def filtro_pr():
    """O filtro do PR (`--jq '...'` da chamada de commits/<sha>/pulls), com as guardas de estado e de fork."""
    m = re.search(r"--jq '(map\(select\(\.state[^']*)'", yml())
    assert m, "o filtro do PR não foi achado no pareceres.yml"
    return m.group(1)


def pr(sha, estado="open", cabeca="o/r", base="o/r"):
    return {"state": estado, "head": {"sha": sha, "repo": {"full_name": cabeca} if cabeca else None},
            "base": {"repo": {"full_name": base}}}


class FiltroDoPrComJq(unittest.TestCase):
    """O filtro do PR roda com o `jq` real sobre JSON no formato de commits/<sha>/pulls (mesmo molde de test_pareceres_recalcula_jq)."""

    def setUp(self):
        self.assertIsNotNone(shutil.which("jq"), "jq ausente: o ubuntu do CI traz; instale-o para rodar este teste")

    def jq(self, corpo):
        r = subprocess.run(["jq", "-r", filtro_pr()], input=json.dumps(corpo), capture_output=True, text=True, timeout=30,
                           env={"PATH": "/usr/bin:/bin", "REPO": "o/r"})
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def test_pr_aberto_do_proprio_repositorio_devolve_o_head(self):
        self.assertEqual(self.jq([pr(HEAD)]), HEAD)
        self.assertEqual(self.jq([pr("c" * 40, estado="closed"), pr(HEAD)]), HEAD)

    def test_pr_fechado_de_fork_de_outra_base_ou_lista_vazia_nao_devolve_nada(self):
        for rotulo, corpo in (("fechado", [pr(HEAD, estado="closed")]), ("fork", [pr(HEAD, cabeca="outro/r")]),
                              ("fork apagado", [pr(HEAD, cabeca=None)]), ("outra base", [pr(HEAD, base="outro/r")]),
                              ("nome parecido", [pr(HEAD, cabeca="o/r2")]), ("lista vazia", [])):
            with self.subTest(rotulo):
                self.assertEqual(self.jq(corpo), "")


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
