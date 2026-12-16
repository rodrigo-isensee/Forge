"""PARECERES-RECALCULA (v049 E1.2273, QA): os dois filtros do jq do pareceres.yml rodam com o `jq` real sobre JSON no formato da API.
O `gh` falso de test_pareceres_recalcula.py ignora o `--jq`, então a guarda de fork (run de outro repositório) e o FILTRO_JOB (quando o
job de pareceres é reexecutado) não rodavam em teste algum (A1 e A2 da segurança, A4 do devops). Aqui cada filtro é extraído do próprio
arquivo e alimentado com JSON; quem mudar o filtro sem manter o comportamento derruba um caso."""
import json
import os
import re
import shutil
import subprocess
import unittest
from pathlib import Path

ARQ = Path(__file__).resolve().parent.parent / ".github" / "workflows" / "pareceres.yml"
REPO = "o/r"
AGREGADOR_ESPERA = "bateria (suíte verde, falta parecer)"


def yml():
    return ARQ.read_text(encoding="utf-8")


def filtro_run():
    """O filtro do run (`--jq '...'` da chamada de ci.yml/runs), com a guarda de fork."""
    m = re.search(r"--jq '(\.workflow_runs\[0\][^']*)'", yml())
    assert m, "o filtro do run não foi achado no pareceres.yml"
    return m.group(1)


def filtro_job():
    return re.search(r"(?m)^          FILTRO_JOB: >-\n\s+(.*)\n", yml()).group(1)


def jq(filtro, entrada):
    r = subprocess.run(["jq", "-r", filtro], input=json.dumps(entrada), capture_output=True, text=True, timeout=30,
                       env={"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "REPO": REPO})
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


def run(id_=77, status="completed", repo=REPO):
    return {"id": id_, "status": status, "head_repository": {"full_name": repo}}


def job(id_, nome, conclusao):
    return {"id": id_, "name": nome, "conclusion": conclusao, "status": "completed" if conclusao else "in_progress"}


class FiltrosDoJq(unittest.TestCase):
    def setUp(self):
        # teste que não rodou não aprova: sem `jq`, falha em vez de pular
        self.assertIsNotNone(shutil.which("jq"), "jq ausente: o ubuntu do CI traz; instale-o para rodar este teste")

    def test_run_do_proprio_repositorio_sai_com_id_e_status(self):
        self.assertEqual(jq(filtro_run(), {"workflow_runs": [run()]}), "77 completed")

    def test_run_de_fork_ausente_ou_lista_vazia_nao_sai_nada(self):
        for rotulo, corpo in (("fork", {"workflow_runs": [run(repo="outro/r")]}), ("lista vazia", {"workflow_runs": []}),
                              ("head_repository nulo (fork apagado)", {"workflow_runs": [{"id": 1, "status": "completed", "head_repository": None}]}),
                              ("repo de nome parecido", {"workflow_runs": [run(repo="o/r2")]})):
            with self.subTest(rotulo):
                self.assertEqual(jq(filtro_run(), corpo), "")

    def test_job_de_pareceres_vermelho_ou_agregador_em_espera_devolve_o_id(self):
        for rotulo, jobs in (
            ("pareceres vermelho", [job(1, "bateria (pareceres)", "failure"), job(2, "bateria", "failure")]),
            ("agregador em falta parecer verde", [job(1, "bateria (pareceres)", "success"), job(2, AGREGADOR_ESPERA, "success")]),
            ("ordem trocada", [job(2, AGREGADOR_ESPERA, "success"), job(9, "outro", "success"), job(1, "bateria (pareceres)", "success")]),
        ):
            with self.subTest(rotulo):
                self.assertEqual(jq(filtro_job(), {"jobs": jobs}), "1")

    def test_job_verde_pendente_ausente_ou_agregador_nao_verde_nao_devolve_nada(self):
        for rotulo, jobs in (
            ("tudo verde", [job(1, "bateria (pareceres)", "success"), job(2, "bateria", "success")]),
            ("job de pareceres ausente", [job(2, AGREGADOR_ESPERA, "success")]),
            ("lista vazia", []),
            ("pareceres pulado e sem agregador de espera", [job(1, "bateria (pareceres)", "skipped"), job(2, "bateria", "success")]),
            ("agregador de espera vermelho", [job(1, "bateria (pareceres)", "success"), job(2, AGREGADOR_ESPERA, "failure")]),
            ("nome parecido", [job(1, "bateria (pareceres) x", "failure")]),
        ):
            with self.subTest(rotulo):
                self.assertEqual(jq(filtro_job(), {"jobs": jobs}), "")


if __name__ == "__main__":
    unittest.main()
