"""H10-ENTREGA-GRANDE-EM-PARTES, a ligação (v049 E1.2242): `forge-check voltas --tempo` imprime a linha `voltas: <MAE> entrega:` com os
campos de `horas_da_entrega`, pelo `ctx` REAL do `ctx_das_voltas` (não o falso de tests/test_voltas_entrega.py). Histórico em pasta
temporária, ambiente limpo e Python isolado (-I)."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

FORGE_CHECK = str(Path(__file__).resolve().parent.parent / "bin" / "forge-check")
CABECALHO = "| Data/hora | Cartão | De | Para | Motivo |\n|---|---|---|---|---|\n"
CAMPOS = "partes parede esforco autor conferencia review qa integracao dono ultima".split()


def linha(hhmm, cartao, de, para, motivo="ok"):
    return f"| 2026-12-14T{hhmm}:00-03:00 | {cartao} | {de} | {para} | {motivo} |\n"


def andou(cartao, inicio, fim, para="Pronto"):
    return linha(inicio, cartao, "Pronto para fazer", "Em andamento") + linha(fim, cartao, "Em andamento", para)


ENT = linha("10:00", "ENT", "Pronto para fazer", "Em andamento", "corte em partes") + andou("ENT-P1", "10:00", "10:40") \
    + andou("ENT-P2", "10:05", "10:55")


class LigacaoDaEntrega(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-entrega-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def rodar(self, historico, *args):
        (self.tmp / "docs" / "kanban").mkdir(parents=True, exist_ok=True)
        (self.tmp / "docs" / "kanban" / "historico.md").write_text(CABECALHO + historico, encoding="utf-8")
        env = {"PATH": os.environ.get("PATH", ""), "HOME": str(self.tmp / "home")}
        r = subprocess.run([sys.executable, "-I", FORGE_CHECK, "--raiz", str(self.tmp), "voltas", *args],
                           capture_output=True, text=True, env=env, cwd=self.tmp)
        self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.splitlines()

    def entregas(self, historico, *args):
        return [l for l in self.rodar(historico, *args) if " entrega: " in l]

    def test_1_tempo_liga_a_linha_da_entrega_com_o_ctx_real(self):
        self.assertEqual(self.entregas(ENT, "--pedido", "ENT", "--tempo"), [
            "voltas: ENT entrega: partes=2 parede=55 esforco=90 autor=90 conferencia=0 review=0 qa=0 integracao=0 dono=0 ultima=ENT-P2"])

    def test_1_sem_tempo_nada_novo(self):
        self.assertEqual(self.entregas(ENT, "--pedido", "ENT"), [])
        self.assertEqual(self.entregas(ENT), [])

    def test_4_pedido_sem_parte_nao_ganha_linha(self):
        historico = andou("ENT", "10:00", "10:30") + andou("ENT-EXTRA", "10:00", "10:20") + andou("ENTX-P1", "10:00", "10:20") \
            + andou("ENT-PX", "10:00", "10:20")
        com_tempo = self.rodar(historico, "--pedido", "ENT", "--tempo")
        self.assertEqual([l for l in com_tempo if " tempo: " not in l], self.rodar(historico, "--pedido", "ENT"))  # nenhuma linha a mais

    def test_5_duas_maes_uma_linha_cada_em_ordem_e_a_aberta_nao_vira_zero(self):
        """Sem `--pedido`, a lista segue a regra de hoje (a mãe sem volta entra pelo relógio, isto é, chegou à develop)."""
        historico = ENT + linha("11:00", "ENT", "Em andamento", "Pronto") + andou("BETA", "09:00", "11:00") \
            + andou("BETA-P1", "09:00", "09:30") + linha("09:10", "BETA-P2", "Pronto para fazer", "Em andamento")
        saida = self.entregas(historico, "--tempo")
        self.assertEqual(len(saida), 2, saida)
        self.assertEqual(saida[0], "voltas: BETA entrega: " + " ".join(f"{c}=nao-medido:parte-aberta:BETA-P2" for c in CAMPOS))
        self.assertTrue(saida[1].startswith("voltas: ENT entrega: partes=2 parede=55 "), saida)

    def test_2_forma_nao_ascii_derruba_e_sai_escapada_sem_controle(self):
        for chave, impressa in (("ENT-P١", "ent-p\\u0661"), ("ENT-P1​", "ent-p1\\u200b"), ("ENT‑P2", "ent\\u2011p2")):
            with self.subTest(chave=ascii(chave)):
                saida = self.entregas(ENT + andou(chave, "10:10", "10:50"), "--pedido", "ENT", "--tempo")
                self.assertEqual(saida, ["voltas: ENT entrega: " + " ".join(f"{c}=nao-medido:parte-fora-do-padrao:{impressa}" for c in CAMPOS)])
                self.assertTrue(saida[0].isascii(), saida)

    def test_3_uma_linha_de_entrega_por_mae(self):
        saida = self.rodar(ENT + andou("ENT-P١", "10:10", "10:50"), "--pedido", "ENT", "--tempo")
        self.assertEqual(sum(" entrega: " in l for l in saida), 1, saida)
        self.assertEqual(sum(" tempo: " in l for l in saida), 1, saida)


if __name__ == "__main__":
    unittest.main()
