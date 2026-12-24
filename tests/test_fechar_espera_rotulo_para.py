"""FECHAR-ESPERA-ROTULO-SEM-PARADA-E-RC3-FALSO, primeiro comportamento (v049 E1.669): o forge-fechar --esperar-rotulo e o --promover
(passo P6) não ficam presos na espera do rótulo do dono, que só parava com kill (o segundo plano do agente morre no fim do turno, e o kill
de outra chamada do sandbox não acha o processo). Quando a catraca pede o rótulo e nada dela roda, o script para com a linha
`esperando rótulo <head>` e o código 6, sem mesclar; a próxima chamada, com o mesmo head, retoma (PR reusado) e mescla.

Reaproveita o ambiente de `test_fechar.Fechar` (repositório temporário, `gh`, `git` e `forge-check` falsos) e o da promoção de
`test_fechar_lote.Promover`, sem herdar os testes deles.
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)
import test_fechar_lote as lote  # noqa: E402

FALTA = "catraca (conferência verde, falta rótulo)"
VERDES = ("bateria\tpass\t1m\turl", "bateria (python 3.14)\tpass\t1m\turl", "catraca (conferência)\tpass\t5s\turl")
RUNS_VERDES = ("bateria\t11\tcompleted\tsuccess", "bateria (python 3.14)\t12\tcompleted\tsuccess",
               "catraca (conferência)\t13\tcompleted\tsuccess")
ESPERA = ("--espera", "6")  # sem o conserto, a espera dura o prazo todo e para com 1
UMA_LEITURA = "a parada vem na primeira leitura dos checks: outra leitura quer dizer que o --espera correu"  # contagem, não relógio


class EsperarRotulo(unittest.TestCase):
    setUp, tearDown, git, fechar, chamadas = base.Fechar.setUp, base.Fechar.tearDown, base.Fechar.git, base.Fechar.fechar, base.Fechar.chamadas

    def checks(self, *linhas):
        (self.estado / "checks").write_text("".join(f"{l}\n" for l in (*VERDES, *linhas)))

    def merges(self):
        return [c for c in self.chamadas() if c.startswith("gh pr merge")]

    def leituras(self):
        return len([c for c in self.chamadas() if c.startswith("gh pr checks ")])

    def esperar(self):
        return self.fechar("p1", "--ref", "melhoria/x", "--esperar-rotulo", *ESPERA, FORGE_FECHAR_INTERVALO="1")

    def test_catraca_parada_no_rotulo_sai_6_e_a_proxima_chamada_retoma_e_mescla(self):
        sha = self.git("rev-parse", "melhoria/x")
        self.checks(f"{FALTA}\tpass\t5s\turl")
        r = self.esperar()
        self.assertEqual(r.returncode, 6, r.stderr + r.stdout)
        self.assertIn(f"esperando rótulo {sha}", r.stdout.splitlines())
        self.assertEqual(self.leituras(), 1, UMA_LEITURA)
        self.assertEqual(self.merges(), [])
        # o dono aplica o rótulo; a catraca do evento dele passa; o mesmo comando retoma com o PR aberto
        (self.estado / "rotulos").write_text("afrouxa-regra\n")
        self.checks("catraca\tpass\t5s\turl")
        r = self.esperar()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.merges(), [f"gh pr merge melhoria/x --merge --match-head-commit {sha}"])
        self.assertEqual(len([c for c in self.chamadas() if c.startswith("gh pr create")]), 1, "a retomada reusa o PR")

    def test_com_o_rotulo_ja_no_pr_nao_sai_6_e_espera_a_catraca_do_rotulo(self):
        # o rótulo lido e a catraca ainda parada: a execução do evento dele não apareceu; segue a espera de sempre
        (self.estado / "rotulos").write_text("afrouxa-regra\n")
        self.checks(f"{FALTA}\tpass\t5s\turl")
        r = self.esperar()
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertNotIn("esperando rótulo", r.stdout)
        self.assertEqual(self.merges(), [])

    def test_com_a_conferencia_da_catraca_rodando_nao_sai_6(self):
        self.checks(f"{FALTA}\tpass\t5s\turl", "catraca (conferência)\tpending\t0\turl")
        r = self.esperar()
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertNotIn("esperando rótulo", r.stdout)


class PromoverEsperaRotulo(unittest.TestCase):
    tearDown, git, fechar, chamadas = lote.Ambiente.tearDown, lote.Ambiente.git, lote.Ambiente.fechar, lote.Ambiente.chamadas
    merges, promover, ramo = lote.Ambiente.merges, lote.Promover.promover, lote.Promover.ramo

    def setUp(self):
        lote.Ambiente.setUp(self)
        self.marca_da_versao()

    def marca_da_versao(self):
        """O corpo de `lote.Promover.setUp` sem o `super()`: a marca 0.9.0 na develop, um item depois dela e a base final homolog."""
        (self.proj / ".claude-plugin" / "plugin.json").write_text('{\n  "name": "forge",\n  "version": "0.9.0"\n}\n')
        self.git("commit", "-q", "-am", "chore(release): 0.9.0")
        self.marca = self.git("rev-parse", "HEAD")
        (self.proj / "depois").write_text("item depois da marca\n")
        self.git("add", "depois")
        self.git("commit", "-q", "-m", "feat: item depois da marca")
        self.git("push", "-q", "origin", "develop")
        (self.estado / "base_final").write_text("homolog")

    def runs(self, *linhas):
        (self.estado / "check_runs").write_text("".join(f"{l}\n" for l in (*RUNS_VERDES, *linhas)))

    def leituras(self):
        return len([c for c in self.chamadas() if c.startswith("gh api ") and f"/commits/{self.marca}/check-runs?" in c])

    def promover_com_espera(self):
        return self.promover(*ESPERA, FORGE_FECHAR_INTERVALO="1")

    def test_p6_com_a_catraca_parada_no_rotulo_sai_6_sem_mesclar_e_retoma(self):
        self.runs(f"{FALTA}\t14\tcompleted\tsuccess")
        r = self.promover_com_espera()
        self.assertEqual(r.returncode, 6, r.stderr + r.stdout)
        self.assertIn(f"esperando rótulo {self.marca}", r.stdout.splitlines())
        self.assertIn("parou no passo P6", r.stderr)
        self.assertEqual(self.leituras(), 1, UMA_LEITURA)
        self.assertEqual(self.merges(), [])
        self.assertEqual(self.ramo(), self.marca, "o ramo da promoção fica para a retomada")
        # o dono aplica o rótulo; a catraca do evento dele passa; o mesmo comando retoma o PR aberto
        (self.estado / "aberto").write_text("7 homolog")
        self.runs(f"{FALTA}\t14\tcompleted\tsuccess", "catraca\t15\tcompleted\tsuccess")
        r = self.promover_com_espera()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("PR #7 já aberto; retomo.", r.stdout)
        self.assertEqual(len(self.merges()), 1)

    def test_p6_com_a_conferencia_da_catraca_rodando_nao_sai_6(self):
        self.runs(f"{FALTA}\t14\tcompleted\tsuccess", "catraca (conferência)\t16\tin_progress\t-")
        r = self.promover_com_espera()
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertNotIn("esperando rótulo", r.stdout)
        self.assertEqual(self.merges(), [])

    def test_p6_com_a_catraca_ausente_sem_o_pedido_do_rotulo_nao_sai_6(self):
        self.runs()
        r = self.promover_com_espera()
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertNotIn("esperando rótulo", r.stdout)
        self.assertIn("catraca", r.stderr)


if __name__ == "__main__":
    unittest.main()
