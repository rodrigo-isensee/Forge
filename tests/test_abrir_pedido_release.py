"""E1.1140 (RELEASE-ABRE-PEDIDO-PELA-FERRAMENTA, fatia 1): scripts/abrir-pedido-release.py grava o pedido
release-X.Y.Z.md com o corte do pedido da release anterior, sem sobrescrever. A pasta de pedidos é fixture no TMPDIR."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SCRIPT = RAIZ / "scripts" / "abrir-pedido-release.py"
ANTERIOR = "---\nid: release-0.49.4\n---\n# Pedido release-0.49.4\n\n- **Depende de:** v049\n\n## Histórico\n"
ETAPAS = ("E2.1 (tech-lead)", "E2.2 (qa-engineer)", "E2.3 (devops-engineer)", "E2.4 (security-engineer)",
          "E2.5 (agile-coach)", "E3.1 (tech-lead)")


def rodar(*args):
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LANG": "C.UTF-8"}  # ambiente limpo (AR-4)
    return subprocess.run([sys.executable, "-I", str(SCRIPT), *args], capture_output=True, text=True, env=env,
                          timeout=30)


class AbrirPedidoRelease(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.base = Path(self._tmp.name)
        self.pedidos = self.base / "pedidos"
        self.pedidos.mkdir()
        (self.pedidos / "release-0.49.4.md").write_text(ANTERIOR, encoding="utf-8")

    def conteudo(self):
        return sorted(p.name for p in self.pedidos.iterdir())

    def test_ataque_1_cria_o_pedido_com_o_corte_da_release_anterior(self):
        r = rodar("--versao", "0.49.5", "--pedidos", str(self.pedidos))
        self.assertEqual(r.returncode, 0, r.stderr)
        texto = (self.pedidos / "release-0.49.5.md").read_text(encoding="utf-8")
        self.assertTrue(texto.startswith("---\nid: release-0.49.5\n---\n"), texto[:60])
        self.assertIn("\n- **Depende de:** v049\n", texto)
        linhas = texto.splitlines()
        for etapa in ETAPAS:
            self.assertEqual(sum(1 for l in linhas if l.startswith(f"- {etapa}: ")), 1, etapa)
        self.assertIn("docs/reviews/release-0.49.5.md", texto)
        self.assertIn("pedido aberto pela ferramenta", texto.split("## Histórico", 1)[1])
        self.assertNotIn("0.49.4", texto)

    def test_ataque_2_segunda_rodada_sai_1_e_nao_toca_o_pedido(self):
        self.assertEqual(rodar("--versao", "0.49.5", "--pedidos", str(self.pedidos)).returncode, 0)
        alvo = self.pedidos / "release-0.49.5.md"
        with alvo.open("a", encoding="utf-8") as f:
            f.write("- 2026-12-09 10:00: Jarvis: linha acrescentada depois\n")
        antes = alvo.read_bytes()
        r = rodar("--versao", "0.49.5", "--pedidos", str(self.pedidos), "--depende-de", "outro")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("já existe", r.stderr)
        self.assertEqual(alvo.read_bytes(), antes)

    def test_ataque_3_versao_fora_da_forma_sai_2_sem_gravar(self):
        antes = self.conteudo()
        for versao in ("0.49", "v0.49.5", "0.49.5/../x", "", "0.49.5\n", "0.49.5.1"):
            with self.subTest(versao=versao):
                r = rodar("--versao", versao, "--pedidos", str(self.pedidos))
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn("forma X.Y.Z", r.stderr)
                self.assertEqual(self.conteudo(), antes)
        self.assertEqual(sorted(p.name for p in self.base.iterdir()), ["pedidos"])

    def test_ataque_4_pasta_link_ou_inexistente_sai_2_sem_gravar(self):
        link = self.base / "link"
        link.symlink_to(self.pedidos, target_is_directory=True)
        for pasta in (link, self.base / "nao-existe"):
            with self.subTest(pasta=pasta.name):
                r = rodar("--versao", "0.49.5", "--pedidos", str(pasta))
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn("--pedidos", r.stderr)
        self.assertEqual(self.conteudo(), ["release-0.49.4.md"])
        self.assertFalse((self.base / "nao-existe").exists())

    def test_ataque_5_sem_origem_pede_depende_de(self):
        (self.pedidos / "release-0.49.4.md").unlink()
        (self.pedidos / "v049.md").write_text("- **Depende de:** v048\n", encoding="utf-8")  # só release-*.md conta
        r = rodar("--versao", "0.49.5", "--pedidos", str(self.pedidos))
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("informe --depende-de", r.stderr)
        self.assertEqual(self.conteudo(), ["v049.md"])
        r = rodar("--versao", "0.49.5", "--pedidos", str(self.pedidos), "--depende-de", "v049")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("\n- **Depende de:** v049\n", (self.pedidos / "release-0.49.5.md").read_text(encoding="utf-8"))

    def test_release_anterior_sem_depende_de_conta_como_sem_origem(self):
        (self.pedidos / "release-0.49.4.md").write_text("---\nid: release-0.49.4\n---\n", encoding="utf-8")
        r = rodar("--versao", "0.49.5", "--pedidos", str(self.pedidos))
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("informe --depende-de", r.stderr)

    def test_origem_e_a_maior_versao_pela_ordem_numerica(self):
        (self.pedidos / "release-0.49.10.md").write_text("- **Depende de:** v0410\n", encoding="utf-8")
        (self.pedidos / "release-0.49.9.md").write_text("- **Depende de:** v049\n", encoding="utf-8")
        (self.pedidos / "release-9.9.9.md.bak").write_text("- **Depende de:** errado\n", encoding="utf-8")  # nome inteiro
        r = rodar("--versao", "0.49.11", "--pedidos", str(self.pedidos))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("\n- **Depende de:** v0410\n", (self.pedidos / "release-0.49.11.md").read_text(encoding="utf-8"))

    def test_depende_de_fora_da_forma_sai_2_sem_gravar(self):
        for dep in ("v049\n## Etapas", "../v049", ""):
            with self.subTest(dep=dep):
                r = rodar("--versao", "0.49.5", "--pedidos", str(self.pedidos), "--depende-de", dep)
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn("--depende-de", r.stderr)
        self.assertEqual(self.conteudo(), ["release-0.49.4.md"])


if __name__ == "__main__":
    unittest.main()
