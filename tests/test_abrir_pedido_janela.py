"""E1.1158 (RELEASE-ABRE-PEDIDO-PELA-FERRAMENTA, fatia 4): a linha E2.5 do pedido aberto por
scripts/abrir-pedido-release.py traz a janela da retro dos erros, lida por forge_erros.anterior e forge_erros.retro
(bin/forge_erros.py). A raiz de controle (pasta acima de docs/pedidos) é fixture no TMPDIR."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SCRIPT = RAIZ / "scripts" / "abrir-pedido-release.py"
ANTERIOR = "---\nid: release-0.49.4\n---\n# Pedido release-0.49.4\n\n- **Depende de:** v049\n\n## Histórico\n"
AUTOR = "Autor: forge:agile-coach\n"


def rodar(*args):
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LANG": "C.UTF-8"}  # ambiente limpo (AR-4)
    return subprocess.run([sys.executable, "-I", str(SCRIPT), *args], capture_output=True, text=True, env=env,
                          timeout=30)


class JanelaDaRetro(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        base = Path(self._tmp.name)
        self.pedidos = base / "docs" / "pedidos"
        self.pedidos.mkdir(parents=True)
        (self.pedidos / "release-0.49.4.md").write_text(ANTERIOR, encoding="utf-8")
        self.retros = base / "docs" / "retrospectivas"
        self.retros.mkdir()

    def linha_e25(self):
        r = rodar("--versao", "0.49.5", "--pedidos", str(self.pedidos))
        self.assertEqual(r.returncode, 0, r.stderr)
        texto = (self.pedidos / "release-0.49.5.md").read_text(encoding="utf-8")
        linhas = [l for l in texto.splitlines() if l.startswith("- E2.5 (agile-coach): ")]
        self.assertEqual(len(linhas), 1, texto)
        return linhas[0]

    def test_ataque_1_janela_comeca_no_fim_da_retro_anterior(self):
        (self.retros / "erros-0.49.4.md").write_text(AUTOR + "Janela: 2026-12-08 09:20 a 2026-12-08 22:30\n",
                                                     encoding="utf-8")
        linha = self.linha_e25()
        self.assertIn("desde 2026-12-08 22:30 (fim de docs/retrospectivas/erros-0.49.4.md)", linha)
        self.assertNotIn("09:20", linha)

    def test_ataque_2_retro_anterior_ilegivel_abre_com_janela_nao_lida(self):
        (self.retros / "erros-0.49.4.md").write_text(AUTOR + "sem a linha da janela\n", encoding="utf-8")
        linha = self.linha_e25()
        self.assertIn("janela não lida: docs/retrospectivas/erros-0.49.4.md: a 2ª linha não é `Janela:", linha)
        self.assertNotIn("desde ", linha)

    def test_ataque_3_sem_retro_anterior_pede_o_inicio(self):
        (self.retros / "erros-0.49.5.md").write_text(AUTOR + "Janela: 2026-12-08 09:20 a 2026-12-08 22:30\n",
                                                     encoding="utf-8")  # a da própria versão não é anterior
        self.assertIn("sem retro anterior: informe o início", self.linha_e25())

    def test_ataque_4_fim_no_futuro_vira_janela_nao_lida(self):
        (self.retros / "erros-0.49.4.md").write_text(AUTOR + "Janela: 2026-12-08 09:20 a 2999-12-08 22:30\n",
                                                     encoding="utf-8")
        linha = self.linha_e25()
        self.assertIn("janela não lida: ", linha)
        self.assertNotIn("2999", linha.split("janela não lida: ", 1)[0])
        self.assertNotIn("desde ", linha)


if __name__ == "__main__":
    unittest.main()
