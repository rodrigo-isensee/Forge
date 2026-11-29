"""bin/forge-vigiar-ci (O6-VIGIA-CI-POR-PR, PR-2): espera os checks do head do PR terminarem e avisa o resultado."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FERRAMENTA = RAIZ / "bin" / "forge-vigiar-ci"
# gh falso: a n-ésima chamada devolve resp/<n>.json (a última se repete); com resp/rc, sai com esse código depois.
GH_FALSO = """#!/bin/sh
printf '%s\\n' "$*" >> "$GH_DIR/log"
n=$(( $(cat "$GH_DIR/n" 2>/dev/null || echo 0) + 1 )); echo "$n" > "$GH_DIR/n"
[ -f "$GH_DIR/$n.json" ] || n=$(ls "$GH_DIR" | grep -c '^[0-9]*\\.json$')
cat "$GH_DIR/$n.json"
exit "$(cat "$GH_DIR/rc" 2>/dev/null || echo 0)"
"""


def run(nome, status="COMPLETED", conclusao="SUCCESS"):
    return {"__typename": "CheckRun", "name": nome, "status": status, "conclusion": conclusao}


def pr(*checks, estado="OPEN"):
    return {"state": estado, "statusCheckRollup": list(checks)}


class VigiarCi(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        falsos = Path(t.name) / "falsos"
        falsos.mkdir()
        (falsos / "gh").write_text(GH_FALSO, encoding="utf-8")
        (falsos / "gh").chmod(0o755)
        self.resp = Path(t.name) / "resp"
        self.resp.mkdir()
        self.env = {"PATH": f"{falsos}:/usr/bin:/bin", "HOME": t.name, "LANG": "C.UTF-8", "GH_DIR": str(self.resp)}

    def respostas(self, *prs):
        for i, p in enumerate(prs, 1):
            (self.resp / f"{i}.json").write_text(json.dumps(p), encoding="utf-8")

    def vigiar(self, alvo="123"):
        return subprocess.run([sys.executable, "-I", str(FERRAMENTA), alvo, "--intervalo", "0"], env=self.env,
                              capture_output=True, text=True, timeout=60)

    def chamadas(self):
        return (self.resp / "log").read_text(encoding="utf-8").splitlines()

    def test_pendente_e_depois_verde_sai_com_0(self):
        pendente = pr(run("testes", "IN_PROGRESS", ""), run("catraca"))
        self.respostas(pendente, pendente, pr(run("testes"), run("catraca")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertEqual(self.chamadas(), ["pr view 123 --json state,statusCheckRollup"] * 3)

    def test_um_vermelho_sai_com_1_e_o_nome(self):
        self.respostas(pr(run("testes", conclusao="FAILURE"), run("catraca"), {"context": "lint", "state": "ERROR"}))
        r = self.vigiar("melhoria/x")
        self.assertEqual((r.returncode, r.stdout), (1, "fim=vermelho: lint, testes\n"), r.stderr)

    def test_a_espera_nao_falha_por_tempo(self):
        pendente = pr(run("testes", "QUEUED", ""))
        self.respostas(*[pendente] * 40, pr(run("testes")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)
        self.assertEqual(len(self.chamadas()), 41)

    def test_agregador_que_espera_parecer_nao_segura_a_espera(self):
        self.respostas(pr(run("testes"), run("bateria (espera parecer)"), run("bateria", "IN_PROGRESS", ""),
                          {"context": "pareceres", "state": "PENDING"}), pr(run("testes", conclusao="FAILURE")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)

    def test_pr_fora_de_open_encerra(self):
        for estado, rc in (("MERGED", 0), ("CLOSED", 1)):
            with self.subTest(estado=estado):
                (self.resp / "n").unlink(missing_ok=True)
                self.respostas(pr(run("testes", "IN_PROGRESS", ""), estado=estado), pr(run("testes")))
                r = self.vigiar()
                self.assertEqual((r.returncode, r.stdout), (rc, f"fim={estado}\n"), r.stderr)

    def test_gh_que_falha_ou_resposta_ilegivel_sai_com_2(self):
        self.respostas(pr(run("testes")))  # o gh que falha com JSON legível na saída ainda é erro
        (self.resp / "rc").write_text("1", encoding="utf-8")
        self.assertEqual(self.vigiar().returncode, 2)
        (self.resp / "rc").unlink()
        for ilegivel in ("nao e json", "[1]"):
            with self.subTest(ilegivel=ilegivel):
                (self.resp / "n").unlink(missing_ok=True)
                (self.resp / "1.json").write_text(ilegivel, encoding="utf-8")
                r = self.vigiar()
                self.assertEqual((r.returncode, r.stdout), (2, "fim=erro: o gh não leu o PR 123\n"), r.stderr)

    def test_sem_gh_no_path_sai_com_2(self):
        r = subprocess.run([sys.executable, "-I", str(FERRAMENTA), "123"], env={**self.env, "PATH": "/nao-existe"},
                           capture_output=True, text=True, timeout=60)
        self.assertEqual((r.returncode, r.stdout), (2, "fim=erro: o gh não leu o PR 123\n"), r.stderr)

    def test_item_do_rollup_que_nao_e_objeto_fica_de_fora(self):
        self.respostas(pr("lixo", run("testes")))
        r = self.vigiar()
        self.assertEqual((r.returncode, r.stdout), (0, "fim=verde\n"), r.stderr)

    def test_alvo_invalido_nao_chama_o_gh(self):
        r = self.vigiar("x;rm")
        self.assertEqual(r.returncode, 2)
        self.assertFalse((self.resp / "log").exists())


if __name__ == "__main__":
    unittest.main()
