"""ENTREGA-SEM-DECLARADO, PR-1 (v049 E1.1290, X1): a forma antiga do `forge-check entrega` (sem `--brief`) acha sozinha o brief selado da
branch e da etapa e confere o escopo contra o `## Entregar` dele, como a forma nova. Hoje ela imprime `escopo: confira` com rc 0 para o
arquivo fora do declarado. Os testes do caso estão vermelhos até o PR-1 (`expectedFailure`); o PR-1 tira a marca."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_volta_por_delta import Repositorio, selar  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

FORA = 'escopo: fora do declarado no brief "hooks/guarda.py"'
OK_GUARDA = "escopo: ok (declarado no brief: hooks/"
OK_TESTE = "escopo: ok (declarado no brief: tests/test_x.py)"


class DeclaradoSelado(Repositorio):
    """Repositório git temporário, sem rede, com o pedido num diretório temporário (o `Repositorio`); o brief mora na raiz do pedido,
    selado no Histórico. O brief do setUp declara só `tests/test_x.py`."""

    def setUp(self):
        super().setUp()
        self.n = 0
        self.gravar_pedido()
        self.brief("tests/test_x.py")

    def brief(self, arquivos, etapa="codigo", selo=True):
        self.n += 1
        pasta = self.pedido.parent.parent / "briefs"
        pasta.mkdir(parents=True, exist_ok=True)
        arq = pasta / f"p1-dev-{self.n}.md"
        arq.write_text(f"Agente destino: forge:dev\nPedido: docs/pedidos/p1.md\nEtapa: {etapa}\n"
                       f"Branch: melhoria/x   Base: develop   Base-sha: {self.base}\n\n## Objetivo\nx\n\n## Entregar\n- arquivos: {arquivos}\n",
                       encoding="utf-8")
        if selo:
            selar(self.pedido, arq)
        return arq

    def entregar_codigo(self, *arquivos):
        for nome in arquivos:
            self.commitar({nome: "x = 1\n"}, f"muda {nome}")
        head = self.head()
        for nome, texto in (("m.log", f"head={head}\nM1 · morreu\nrc=0\n"), ("p.log", f"head={head}\nRan 1 test\nOK\nrc=0\n")):
            (self.tmp / nome).write_text(texto, encoding="utf-8")
        return self.check("entrega", self.pedido, "--branch", "melhoria/x", "--base", "develop", "--base-sha", self.base,
                          "--etapa", "codigo", "--mutantes", self.tmp / "m.log", "--pronto", self.tmp / "p.log")

    @unittest.expectedFailure  # vermelho: na develop e8136320, rc 0 com `escopo: confira "hooks/guarda.py"` (guarda fora do Entregar)
    def test_x1_arquivo_fora_do_declarado_reprova_sem_brief(self):
        rc, saida = self.entregar_codigo("tests/test_x.py", "hooks/guarda.py")
        self.assertEqual(rc, 1, saida)
        self.assertIn(FORA, saida)
        self.assertIn("brief: ", saida)  # a linha do brief achado pela branch e a etapa

    @unittest.expectedFailure  # vermelho: o controle sai `confira` (rc 0), nunca `ok (declarado no brief)`, na develop e8136320
    def test_x1_controle_so_o_declarado_passa_ok(self):
        rc, saida = self.entregar_codigo("tests/test_x.py")
        self.assertEqual(rc, 0, saida)
        self.assertIn(OK_TESTE, saida)
        self.assertNotIn("escopo: confira", saida)

    @unittest.expectedFailure  # vermelho: a forma antiga não une os briefs selados de codigo da branch (escopo das voltas)
    def test_x1_volta_herda_o_declarado_dos_briefs_selados_da_branch(self):
        self.brief("hooks/")  # o brief mais recente, selado, da mesma branch e etapa
        rc, saida = self.entregar_codigo("tests/test_x.py", "hooks/guarda.py")
        self.assertEqual(rc, 0, saida)
        self.assertIn(OK_GUARDA, saida)
        self.assertNotIn(FORA, saida)

    @unittest.expectedFailure  # vermelho: o brief de outra etapa não declara; o de codigo do setUp reprova a guarda (hoje rc 0)
    def test_brief_de_outra_etapa_nao_declara(self):
        self.brief("hooks/", etapa="qa")
        rc, saida = self.entregar_codigo("tests/test_x.py", "hooks/guarda.py")
        self.assertEqual(rc, 1, saida)
        self.assertIn(FORA, saida)

    @unittest.expectedFailure  # vermelho: o brief editado depois do selo não declara; o selado do setUp reprova a guarda (hoje rc 0)
    def test_brief_editado_depois_do_selo_nao_declara(self):
        arq = self.brief("hooks/")
        arq.write_text(arq.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        rc, saida = self.entregar_codigo("tests/test_x.py", "hooks/guarda.py")
        self.assertEqual(rc, 1, saida)
        self.assertIn(FORA, saida)


if __name__ == "__main__":
    unittest.main()
