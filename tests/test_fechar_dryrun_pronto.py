"""FECHAR-DRYRUN-ESPERA-PRONTO (v049 E1.3222): o plano do `--dry-run` e o cabeçalho do `bin/forge-fechar` dizem que, no passo 6, o
rascunho vira pronto, a catraca roda de novo e a espera dela conta do pronto; com a do estado de merge, o total pode chegar a 3x `--espera`
(A1/A2 do review). Com `--disparo` o rascunho para no passo 6 sem virar pronto (RB3), e o plano diz isso (A3). Só texto: a rodada real
imprime o passo 6 como antes.

Reaproveita o ambiente de `test_fechar.Fechar` (repositório temporário, `gh` e `forge-check` falsos) sem herdar os testes dele.
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)

FRASES = ("o PR em rascunho vira pronto (gh pr ready)", "a catraca roda de novo", "a espera dela conta do pronto")


class FecharDryRunPronto(unittest.TestCase):
    setUp, tearDown, git, fechar = base.Fechar.setUp, base.Fechar.tearDown, base.Fechar.git, base.Fechar.fechar

    def test_dry_run_diz_pronto_catraca_de_novo_e_espera_do_pronto(self):
        r = self.fechar("p1", "--ref", "melhoria/x", "--espera", "90", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        depois_do_6 = r.stdout.split("\n[6] ", 1)[1].split("\n[7] ", 1)[0]
        for frase in FRASES:
            self.assertIn(frase, depois_do_6)
        self.assertIn("até 90s a mais; o estado de merge, mais até 90s (com rascunho, o total pode chegar a 3x --espera, 270s)", depois_do_6)
        self.assertNotIn("2x --espera", r.stdout)

    def test_dry_run_com_disparo_diz_que_o_rascunho_para(self):
        r = self.fechar("p1", "--ref", "melhoria/x", "--espera", "90", "--disparo", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        depois_do_6 = r.stdout.split("\n[6] ", 1)[1].split("\n[7] ", 1)[0]
        self.assertIn("--disparo: o PR em rascunho para no passo 6 sem virar pronto (RB3); nada é mesclado", depois_do_6)
        for frase in FRASES:
            self.assertNotIn(frase, depois_do_6)

    def test_rodada_real_imprime_o_passo_6_como_antes(self):
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("\n[6] merge (--merge) em develop\n", r.stdout)
        for frase in FRASES:
            self.assertNotIn(frase, r.stdout)

    def test_cabecalho_diz_o_mesmo(self):
        cabecalho = " ".join(base.SCRIPT.read_text(encoding="utf-8").splitlines()[:20])
        self.assertIn("no (6) o PR em rascunho vira pronto, # a catraca roda de novo e a espera dela conta do pronto", cabecalho)
        self.assertIn("e a do estado de merge, até mais um (com rascunho, o total pode chegar # a 3x --espera; FECHAR-DRYRUN-ESPERA-PRONTO;", cabecalho)
        self.assertNotIn("2x --espera", cabecalho)


if __name__ == "__main__":
    unittest.main()
