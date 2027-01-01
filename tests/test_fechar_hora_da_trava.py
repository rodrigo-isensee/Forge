"""SIMPLIFICA-MUTANTES P3 (v052 E900.1488): a trava por PR do `bin/forge-fechar` com pid ou hora de zero à esquerda é ilegível.

O bash lê `09` como octal inválido (a conta da idade quebra) e `0100` como 64 (a trava viva parecia vencida e era liberada). O script nunca
grava número assim: é trava editada à mão, e a rodada para com 4, diz o arquivo e não mexe nele.
Reaproveita o ambiente de `test_fechar_trava_pr.TravaPorPr` (repositório e pasta de trava temporários, `gh` falso) sem herdar os testes dele.
"""
import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar_trava_pr as base  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)

COBRE = ("bin/forge-fechar",)


class HoraDaTrava(unittest.TestCase):
    setUp, tearDown = base.TravaPorPr.setUp, base.TravaPorPr.tearDown
    git, fechar, chamadas = base.TravaPorPr.git, base.TravaPorPr.fechar, base.TravaPorPr.chamadas
    trava, gravar_trava = base.TravaPorPr.trava, base.TravaPorPr.gravar_trava
    assert_parou_sem_passo, assert_fechou = base.TravaPorPr.assert_parou_sem_passo, base.TravaPorPr.assert_fechou

    def assert_ilegivel(self, pid, hora):
        """`pid:[1]` é outro espaço de pids: a trava prende pela hora, sem depender de processo nenhum desta máquina."""
        trava = self.gravar_trava(f"rodando {pid} x pid:[1] {hora} melhoria/x")
        antes = trava.read_text()
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assert_parou_sem_passo(r, "a trava está ilegível")
        self.assertIn(f"confira e apague-a: rm {trava}", r.stderr)
        self.assertEqual(trava.read_text(), antes, "a trava em dúvida foi mexida")

    def test_hora_com_zero_a_esquerda_e_ilegivel(self):
        for hora in ("09", "0100", f"0{int(time.time())}", "0"):
            with self.subTest(hora=hora):
                self.registro.write_text("")
                self.assert_ilegivel("1", hora)

    def test_pid_com_zero_a_esquerda_e_ilegivel(self):
        # a hora é de trava vencida: sem a recusa do pid, a rodada a liberaria e juntaria
        for pid in ("01", "09", "0"):
            with self.subTest(pid=pid):
                self.registro.write_text("")
                self.assert_ilegivel(pid, int(time.time()) - 21601)

    def test_trava_normal_segue_valendo(self):
        """Pid e hora com zero no meio e no fim são legíveis: a recente prende, a vencida é liberada."""
        self.gravar_trava(f"rodando 100 x pid:[1] {int(time.time()) - 60} melhoria/x")
        self.assert_parou_sem_passo(self.fechar("p1", "--ref", "melhoria/x"), "outra sessão (pid 100 de outro espaço de pids")
        self.gravar_trava("rodando 100 x pid:[1] 1000000000 melhoria/x")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assert_fechou(r)
        self.assertIn("passou de 21600s", r.stdout)


if __name__ == "__main__":
    unittest.main()
