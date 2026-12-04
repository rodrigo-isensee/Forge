"""F5-TAMANHO-PELA-FERRAMENTA (v048 E14.1512): o `brief gerar --volta` mede a cada volta as linhas de código do item (H1) e, acima do
teto, avisa no stderr com o corte sugerido, antes do PR. Só avisa: a volta segue gerada (quem barra é a abertura e a catraca)."""
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_volta_por_delta as volta  # noqa: E402 (o módulo: os testes de lá não rodam de novo)
from test_forge import ambiente_limpo, git  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

TAMANHO = "brief gerar: aviso: tamanho: "


class TamanhoNaVolta(volta.Repositorio):
    """A volta 1 do `BriefDeVolta` (parecer reprovado sobre a entrega conferida), com o código do item medido."""

    def setUp(self):
        super().setUp()
        dv = volta.BriefDeVolta
        self.pedido = self.pedido.with_name("pedido-sintetico.md")
        self.pedido.write_text(dv.PEDIDO_FIXTURE.read_text(encoding="utf-8"), encoding="utf-8")
        (self.repo / ".git" / "info" / "exclude").write_text("docs/briefs/\n", encoding="utf-8")
        git("update-ref", "refs/remotes/origin/develop", self.base, cwd=self.repo)
        self.rel_anterior = "docs/briefs/pedido-sintetico-dev-exemplo-1.md"
        anterior = self.repo / self.rel_anterior
        anterior.parent.mkdir(parents=True)
        anterior.write_bytes(dv.ANTERIOR.read_bytes())
        self.revisao = dv.REVIEW

    def entrega_e_parecer(self, codigo):
        c1 = self.commitar(codigo, "entrega")
        self.commitar({"docs/reviews/p1.md": self.revisao.format(c=c1[:7], p="reprovado", corpo=volta.BriefDeVolta.ACHADOS)}, "parecer")
        volta.selar(self.pedido, self.repo / self.rel_anterior)
        volta.conferida(self.pedido, c1)

    def gerar(self):
        r = subprocess.run([sys.executable, volta.FORGE_CHECK, "--raiz", str(self.repo), "brief", "gerar", "--pedido", str(self.pedido),
                            "--destino", "forge:dev-exemplo", "--volta", self.rel_anterior, "--ref", "melhoria/x"],
                           env=dict(ambiente_limpo(), HOME=str(self.home)), capture_output=True, text=True)
        return r.returncode, r.stdout, r.stderr

    def test_item_acima_do_teto_avisa_na_volta_com_o_corte(self):
        self.entrega_e_parecer({"bin/grande": "linha\n" * 200, "src/app.txt": "v2\n"})
        rc, saida, erro = self.gerar()
        self.assertEqual(rc, 0, erro)
        self.assertIn(f"{TAMANHO}200 linhas de código, acima do teto de 150", erro)
        self.assertIn(f"{TAMANHO}corte sugerido: ", erro)
        self.assertIn("## Entregar (volta 1)", saida)  # só avisa: a volta segue gerada

    def test_item_dentro_do_teto_nao_avisa(self):
        self.entrega_e_parecer({"bin/pequeno": "linha\n" * 150})
        rc, _, erro = self.gerar()
        self.assertEqual(rc, 0, erro)
        self.assertNotIn(TAMANHO, erro)

    def test_diff_que_o_git_nao_le_avisa_nao_conferido(self):
        """O Base-sha que não resolve (o `PREENCHER` sem base real) não derruba o gerador: sai o aviso de não conferido."""
        fc = volta.carregar_forge_check()
        self.assertEqual(fc.tamanho_na_volta(str(self.repo), "0" * 40, "HEAD"),
                         ["tamanho: não conferido: o git não leu o diff --numstat (H1)"])


if __name__ == "__main__":
    unittest.main()
