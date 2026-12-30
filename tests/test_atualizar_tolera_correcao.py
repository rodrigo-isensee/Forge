"""E14.1226 (ATUALIZAR-RECUSA-BRIEF-VERSAO-MAIS-NOVA): no projeto, a cópia do forge-check uma versão de correção abaixo da marcada
no cache `.forge/run/versao-nova` (mesmo X.Y, Z um abaixo) segue com aviso; duas correções abaixo ou menor diferente seguem
recusadas, com o aviso que diz a tolerância antes de atualizar (falha fechada). Nunca a rede, nunca o repositório real."""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apoio_versao_defasada as ap  # noqa: E402
from apoio_copia_forge_check import copiar_forge_check  # noqa: E402

TOLERA = "uma versão de correção atrás de"
SO_UMA = "só uma versão de correção abaixo da marcada passa com aviso"
BLOQUEIAM = (["pr", "p"], ["brief", "gerar", "--pedido", "p"],
             ["entrega", "p", "--branch", "b", "--base", "develop", "--base-sha", "a" * 40, "--etapa", "codigo"])


class ToleraUmaCorrecao(ap.Base):
    def setUp(self):
        super().setUp()
        self.proj = self.tmp / "proj"
        (self.proj / ".forge/run").mkdir(parents=True)
        (self.proj / ".forge/versao").write_text("0.20.3\n", encoding="utf-8")
        self.plugin = self.tmp / "plugin"
        (self.plugin / "bin").mkdir(parents=True)
        (self.plugin / ".claude-plugin").mkdir()
        (self.plugin / ".claude-plugin/plugin.json").write_text(json.dumps({"name": "forge", "version": "0.20.3"}), encoding="utf-8")
        copiar_forge_check(self.plugin / "bin")

    def marcar(self, ultima):
        cache = {"data": ap.HOJE, "defasado": True, "atual": "0.20.3", "ultima": ultima}
        (self.proj / ".forge/run/versao-nova").write_text(json.dumps(cache), encoding="utf-8")

    def check(self, *args):
        return subprocess.run([sys.executable, "-I", str(self.plugin / "bin" / "forge-check"), *args, "--raiz", str(self.proj)],
                              env=self.env, capture_output=True, text=True, timeout=60)

    def test_igual_segue_sem_aviso(self):
        self.marcar("0.20.3")
        for args in BLOQUEIAM:
            with self.subTest(args):
                r = self.check(*args)
                self.assertNotIn(ap.FRASE, r.stdout + r.stderr)
                self.assertNotIn(TOLERA, r.stderr)

    def test_uma_correcao_abaixo_segue_com_aviso(self):
        self.marcar("0.20.4")
        for args in BLOQUEIAM:
            with self.subTest(args):
                r = self.check(*args)
                self.assertNotIn(ap.FRASE, r.stdout, r.stdout + r.stderr)
                self.assertIn(f"forge-check: aviso: forge-check 0.20.3 {TOLERA} 0.20.4", r.stderr)
                self.assertIn("`forge atualizar`", r.stderr)

    def test_duas_correcoes_abaixo_recusa_com_a_tolerancia_dita(self):
        self.marcar("0.20.5")
        for args in BLOQUEIAM:
            with self.subTest(args):
                r = self.check(*args)
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn(f"forge-check 0.20.3 {ap.FRASE} `forge atualizar`", r.stdout)
                self.assertIn(SO_UMA, r.stdout)
                self.assertNotIn(TOLERA, r.stderr)

    def test_menor_diferente_recusa(self):
        for ultima in ("0.21.0", "0.21.3", "0.21.4", "1.20.4"):
            with self.subTest(ultima):
                self.marcar(ultima)
                r = self.check("brief", "gerar", "--pedido", "p")
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn(ap.FRASE, r.stdout)
                self.assertNotIn(TOLERA, r.stderr)


if __name__ == "__main__":
    import unittest
    unittest.main()
