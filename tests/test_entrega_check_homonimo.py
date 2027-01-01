"""R1076 (v052 E900.1680): na conferência da entrega, só o check do workflow da fábrica sai da conta; o homônimo de outro workflow,
ou de workflow não lido, conta, e vermelho ou pendente segura a entrega."""
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "tests"))  # tests/ no caminho também no modo `tests.<módulo>`
import catraca  # noqa: E402

fc = catraca.forge_check()
HEAD = "a" * 40
VERDES = [{"name": par.split("/", 1)[1].replace(" (*)", " (tests/mutantes/x.json)"), "bucket": "pass", "workflow": "CI"}
          for par in fc.JOBS_DO_AGREGADOR]
DA_FABRICA = {"bateria (pareceres)": "CI", "bateria": "CI", "catraca": "Catraca", "bateria (espera parecer)": "",
              "catraca (espera rótulo)": ""}


def gh_falso(checks):
    def gh_json(raiz, *args):
        if args[:3] == ("pr", "view", "melhoria/x"):
            return {"number": 9, "headRefOid": HEAD, "baseRefName": "develop", "title": "fix(entrega): x"}, ""
        return (checks, "") if args[:3] == ("pr", "checks", "9") else (None, "chamada inesperada")
    return gh_json


class CheckHomonimo(unittest.TestCase):
    def ler(self, funcao, checks):
        with mock.patch.object(fc, "gh_json", gh_falso(checks)), \
                mock.patch.object(fc, "checks_exigidos", lambda raiz, destino: (["CI/bateria", "Catraca/catraca"], None)):
            return funcao()

    def prova(self, *extra):
        linhas = self.ler(lambda: fc.prova_do_ci(Path("."), "melhoria/x", HEAD), VERDES + list(extra))
        self.assertEqual(len(linhas), 1)
        return linhas[0]

    def test_o_check_da_fabrica_segue_fora_da_conta(self):
        for nome, workflow in DA_FABRICA.items():
            for bucket in ("fail", "pending"):
                with self.subTest(nome=nome, bucket=bucket):
                    texto, reprova = self.prova({"name": nome, "bucket": bucket, "workflow": workflow})
                    self.assertFalse(reprova, texto)
                    self.assertIn(f"({len(VERDES)} checks, ", texto)

    def test_homonimo_de_outro_workflow_segura_a_entrega(self):
        for nome, workflow in DA_FABRICA.items():
            for outro in {"Outro", "CI", "Catraca", "", workflow + " "} - {workflow}:
                for bucket in ("fail", "pending"):
                    with self.subTest(nome=nome, workflow=outro, bucket=bucket):
                        texto, reprova = self.prova({"name": nome, "bucket": bucket, "workflow": outro})
                        self.assertTrue(reprova, texto)
                        self.assertIn(f"{outro}/{nome} ({bucket})", texto)

    def test_homonimo_de_workflow_nao_lido_segura_a_entrega(self):
        for nome in DA_FABRICA:
            for lido in ({}, {"workflow": None}, {"workflow": ["CI"]}):
                with self.subTest(nome=nome, lido=lido):
                    self.assertTrue(self.prova({"name": nome, "bucket": "fail", **lido})[1])

    def test_homonimo_verde_ou_pulado_nao_segura(self):
        for bucket in ("pass", "skipping"):
            with self.subTest(bucket=bucket):
                texto, reprova = self.prova({"name": "bateria", "bucket": bucket, "workflow": "Outro"})
                self.assertFalse(reprova, texto)
                self.assertIn(f"({len(VERDES) + 1} checks, ", texto)

    def test_o_merge_segue_contando_o_check_da_fabrica(self):
        """Sem `fora` (o `checks_do_head` e o `ci_verde_no_head`), o par da fábrica não sai da conta."""
        for nome, workflow in DA_FABRICA.items():
            with self.subTest(nome=nome):
                checks = VERDES + [{"name": nome, "bucket": "fail", "workflow": workflow}]
                _, ruins = self.ler(lambda: fc.checks_ruins(Path("."), {"number": 9, "baseRefName": "develop"}), checks)
                self.assertIn(f"{workflow}/{nome} (fail)", ruins)

    def test_cada_nome_tem_um_par_e_o_workflow_existe(self):
        pares = [par.split("/", 1) for par in fc.PARES_FORA_DA_ENTREGA]
        self.assertEqual(sorted(nome for _, nome in pares), sorted(fc.FORA_DA_ENTREGA))
        nomes = {re.search(r"(?m)^name: (.+)$", arq.read_text(encoding="utf-8")).group(1)
                 for arq in (RAIZ / ".github" / "workflows").glob("*.yml")}
        self.assertLessEqual({workflow for workflow, _ in pares if workflow}, nomes)


if __name__ == "__main__":
    unittest.main()
