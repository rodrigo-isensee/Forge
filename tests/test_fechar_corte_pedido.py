"""v049 E1.1157 (RELEASE-ABRE-PEDIDO-PELA-FERRAMENTA, fatia 2): ao abrir o PR da marca da versão V, e ao achar a marca já no origin, o
`forge-fechar --corte` roda scripts/abrir-pedido-release.py --versao V --pedidos <quadro>/docs/pedidos e diz se o pedido release-V foi
aberto ou já existia; no --dry-run só imprime o que rodaria; a falha do script é só aviso e nunca desfaz a marca.

Reaproveita o ambiente de `test_fechar_corte.Corte` (repositório temporário, remoto bare, `gh` e `git` falsos); o script do pedido é o de
verdade, ao lado do forge-fechar (scripts/ irmão de bin/).
"""
import shutil
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402
import test_fechar_corte as corte  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)

MARCA = corte.MARCA
ANTERIOR = "# Pedido release-0.9.0\n\n- **Depende de:** release-0.8.9\n"


class CortePedido(unittest.TestCase):
    tearDown = base.Fechar.tearDown
    git = base.Fechar.git
    fechar = base.Fechar.fechar
    chamadas = base.Fechar.chamadas
    preparar_corte = corte.Corte.setUp
    fragmentos = corte.Corte.fragmentos
    versao = corte.Corte.versao
    gh = corte.Corte.gh
    no_origin = corte.Corte.no_origin

    def setUp(self):
        self.preparar_corte()
        self.quadro = self.tmp / "quadro"
        self.pedidos = self.quadro / "docs" / "pedidos"
        self.pedidos.mkdir(parents=True)
        (self.pedidos / "release-0.9.0.md").write_text(ANTERIOR, encoding="utf-8")
        self.novo = self.pedidos / "release-0.9.1.md"

    def test_no_teto_abre_o_pedido_da_versao(self):  # ataque 1: antes da correção o corte não criava o pedido
        self.fragmentos(2)
        r = self.fechar("--corte", "--quadro", str(self.quadro))
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("PR da marca em rascunho: https://github.com/o/r/pull/77", r.stdout)
        self.assertIn(f"pedido release-0.9.1 aberto: {self.novo}", r.stdout)
        self.assertIn("- **Depende de:** release-0.8.9", self.novo.read_text(encoding="utf-8"))

    def test_dry_run_so_diz_que_rodaria(self):  # ataque 2
        self.fragmentos(2)
        r = self.fechar("--corte", "--dry-run", "--quadro", str(self.quadro))
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertRegex(r.stdout, r"rodaria: python3 -I \S+/scripts/abrir-pedido-release\.py --versao 0\.9\.1 --pedidos ")
        self.assertFalse(self.novo.exists())
        self.assertEqual(self.no_origin(MARCA), "")

    def test_pedido_ja_existente_fica_igual(self):  # ataque 3
        self.fragmentos(2)
        dono = "# Pedido release-0.9.1, do dono\n\n- **Depende de:** release-0.9.0\n"
        self.novo.write_text(dono, encoding="utf-8")
        r = self.fechar("--corte", "--quadro", str(self.quadro))
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn(f"pedido release-0.9.1 já existia: {self.novo}", r.stdout)
        self.assertNotIn("aviso: pedido", r.stderr)
        self.assertEqual(self.novo.read_text(encoding="utf-8"), dono)

    def test_script_que_falha_so_avisa(self):  # ataque 4: pasta de pedidos inexistente (o script sai com 2)
        self.quadro = self.tmp / "sem-pedidos"  # tem o KANBAN.md, que o V4 conta, e não tem docs/pedidos
        self.fragmentos(2)
        r = self.fechar("--corte", "--quadro", str(self.quadro))
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("PR da marca em rascunho: https://github.com/o/r/pull/77", r.stdout)
        self.assertIn("aviso: pedido release-0.9.1 não aberto (abrir-pedido-release.py saiu com 2)", r.stderr)
        self.assertNotEqual(self.no_origin(MARCA), "")

    def test_script_ausente_so_avisa(self):  # ataque 4: forge-fechar copiado sem o scripts/ ao lado
        fab = self.tmp / "fab" / "bin"
        shutil.copytree(base.SCRIPT.parent, fab)  # o bin/ inteiro (contador, changelog e o forge-check que mede a marca), sem o scripts/
        self.fragmentos(2)
        base.SCRIPT, antes = fab / "forge-fechar", base.SCRIPT
        try:
            r = self.fechar("--corte", "--quadro", str(self.quadro))
        finally:
            base.SCRIPT = antes
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("PR da marca em rascunho: https://github.com/o/r/pull/77", r.stdout)
        self.assertIn("aviso: pedido release-0.9.1 não aberto", r.stderr)
        self.assertNotEqual(self.no_origin(MARCA), "")
        self.assertFalse(self.novo.exists())

    def test_marca_ja_no_origin_abre_o_pedido_que_falta(self):  # ataque 5
        self.fragmentos(2)
        self.git("push", "-q", "origin", f"develop:{MARCA}")
        r = self.fechar("--corte", "--quadro", str(self.quadro))
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn(f"corte: {MARCA} já existe no origin", r.stdout)
        self.assertIn(f"pedido release-0.9.1 aberto: {self.novo}", r.stdout)
        self.assertEqual(self.gh("gh pr create"), [])


if __name__ == "__main__":
    unittest.main()
