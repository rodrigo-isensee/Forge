"""M2-MOVER-VARIOS e MOVIMENTO-ID-REPETIDO (v048 E14.1233): `forge-check movimento` aceita vários cartões numa chamada, confere todos
antes de gravar (falha fechada: nada gravado) e recusa o ID que aparece em mais de uma seção do KANBAN.md, sem fundir as linhas."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FERRAMENTA = RAIZ / "bin" / "forge-check"
CAB = "| ID | Cartão | Pedido | Responsável | Entrou | Na coluna desde | Obs. |\n|---|---|---|---|---|---|---|\n"


class MovimentoVarios(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.raiz = Path(self._tmp.name)
        self.quadro = self.raiz / "KANBAN.md"
        self.quadro.write_text("# Q\n\n## Em andamento\n" + CAB + "| K-1 | um | p1 | forge:qa | 2026-11-01 | 2026-11-01 | — |\n"
                               "| K-2 | dois | p1 | forge:qa | 2026-11-02 | 2026-11-02 | — |\n\n## Code review\n" + CAB +
                               "| K-3 | três | p2 | forge:qa | 2026-11-03 | 2026-11-03 | — |\n\n## Bloqueado\n\n## Pronto\n", encoding="utf-8")
        self.arq = self.raiz / "docs" / "kanban" / "historico.md"

    def mover(self, *args):  # ambiente limpo e Python isolado (AR-4, AR-5)
        env = {"PATH": "/usr/bin:/bin", "HOME": str(self.raiz / "home"), "LANG": "C.UTF-8"}
        r = subprocess.run([sys.executable, "-I", str(FERRAMENTA), "--raiz", str(self.raiz), "movimento", *args],
                           capture_output=True, text=True, env=env)
        return r.returncode, r.stdout + r.stderr

    def recusa(self, *args, trecho):
        antes = self.quadro.read_bytes()
        rc, saida = self.mover(*args)
        self.assertEqual(rc, 1, saida)
        self.assertIn(trecho, saida)
        self.assertIn("nada gravado", saida)
        self.assertEqual(self.quadro.read_bytes(), antes)  # nada movido
        self.assertFalse(self.arq.exists())  # nada gravado no histórico
        return saida

    def test_varios_cartoes_numa_chamada_movem_todos(self):
        rc, saida = self.mover("K-1", "K-2", "--de", "Em andamento", "--para", "Code review", "--motivo", "lote")
        self.assertEqual(rc, 0, saida)
        historico = self.arq.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(historico), 4)
        self.assertRegex(historico[2], r"\| K-1 \| Em andamento \| Code review \| lote \|$")
        self.assertRegex(historico[3], r"\| K-2 \| Em andamento \| Code review \| lote \|$")
        em_andamento, revisao = self.quadro.read_text(encoding="utf-8").split("## Code review")
        self.assertNotIn("| K-", em_andamento)
        self.assertEqual([revisao.count(f"| {c} |") for c in ("K-1", "K-2", "K-3")], [1, 1, 1])

    def test_um_cartao_inexistente_entre_varios_falha_fechada(self):
        saida = self.recusa("K-1", "K-9", "--de", "Em andamento", "--para", "Pronto", trecho='cartão "K-9" fora do KANBAN.md')
        self.assertNotIn("K-1 |", saida)

    def test_varios_cartoes_novos_com_de_traco_nascem(self):  # `--de —` é o cartão novo: não precisa estar no quadro
        rc, saida = self.mover("N-1", "N-2", "--de", "—", "--para", "Pronto")
        self.assertEqual(rc, 0, saida)
        self.assertEqual(self.quadro.read_text(encoding="utf-8").split("## Pronto")[1].count("| N-"), 2)

    def test_um_cartao_inexistente_sozinho_segue_como_antes(self):  # o caminho de um cartão só não muda
        rc, saida = self.mover("K-9", "--de", "Em andamento", "--para", "Pronto")
        self.assertEqual(rc, 0, saida)

    def test_id_em_duas_secoes_recusa_sem_fundir(self):  # MOVIMENTO-ID-REPETIDO: o aviso vem antes, e nada se perde
        self.quadro.write_text(self.quadro.read_text(encoding="utf-8").replace("| K-3 | três |", "| K-1 | três |"), encoding="utf-8")
        saida = self.recusa("K-1", "--de", "Code review", "--para", "Pronto", trecho='cartão "K-1": ID em 2 seções do KANBAN.md')
        self.assertIn('"Em andamento", "Code review"', saida)

    def test_id_repetido_em_um_dos_varios_recusa_todos(self):
        self.quadro.write_text(self.quadro.read_text(encoding="utf-8").replace("| K-3 | três |", "| k-2 | três |"), encoding="utf-8")
        self.recusa("K-1", "K-2", "--de", "Em andamento", "--para", "Pronto", trecho='cartão "K-2": ID em 2 seções')

    def test_cartao_repetido_na_chamada_recusa(self):
        self.recusa("K-1", "k-1", "--de", "Em andamento", "--para", "Pronto", trecho="cartão repetido na chamada")

    def test_titulo_com_varios_cartoes_recusa(self):
        self.recusa("K-1", "K-2", "--de", "Em andamento", "--para", "Pronto", "--titulo", "t", trecho="--titulo vale para um cartão só")

    def test_bloqueado_sem_entrada_em_um_dos_varios_recusa_todos(self):  # K170 conferido para cada cartão antes de gravar
        self.arq.parent.mkdir(parents=True)
        cab = "| Data/hora | Cartão | De | Para | Motivo |\n|---|---|---|---|---|\n"
        self.arq.write_text(cab + "| 2026-10-20T09:00:00+00:00 | K-1 | Em andamento | Bloqueado | — |\n", encoding="utf-8")
        antes = self.arq.read_bytes()
        rc, saida = self.mover("K-1", "K-2", "--de", "Bloqueado", "--para", "Pronto")
        self.assertEqual(rc, 2, saida)
        self.assertIn('forge-check movimento "K-2"', saida)
        self.assertEqual(self.arq.read_bytes(), antes)

    def test_cartao_vazio_entre_varios_recusa(self):
        rc, saida = self.mover("K-1", " ", "--de", "Em andamento", "--para", "Pronto")
        self.assertEqual(rc, 1, saida)
        self.assertIn("não podem ser vazios", saida)
        self.assertFalse(self.arq.exists())


if __name__ == "__main__":
    unittest.main()
