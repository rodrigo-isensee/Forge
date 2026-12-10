"""ENTREGA-SEM-DECLARADO, PR-3 (v049 E1.1294, X2): a forma antiga do `forge-check entrega` com `--brief` usa o declarado UNIDO dos briefs
selados, e não só imprime o `brief: ... sha256`. Hoje o `--brief` só confere o cabeçalho e o escopo sai `escopo: confira` com rc 0 para o
arquivo fora do declarado. Os testes do caso estão vermelhos até o PR-3 (`expectedFailure`); o PR-3 tira a marca. Fixture copiada do módulo
da branch melhoria/v049-entrega-declarado-selado (não importada)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_volta_por_delta import Repositorio, selar  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

FORA = 'escopo: fora do declarado no brief "hooks/guarda.py"'
OK_GUARDA = "escopo: ok (declarado no brief: hooks/"
OK_TESTE = "escopo: ok (declarado no brief: tests/test_x.py)"


class UniaoDeBriefs(Repositorio):
    """Repositório git temporário, sem rede, com o pedido num diretório temporário (o `Repositorio`); o brief mora na raiz do pedido,
    selado no Histórico. O brief do setUp (`self.unico`) declara só `tests/test_x.py`."""

    def setUp(self):
        super().setUp()
        self.n = 0
        self.gravar_pedido()
        self.unico = self.brief("tests/test_x.py")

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

    def entregar_com(self, briefs, *arquivos):
        for nome in arquivos:
            if (self.repo / nome).exists():  # a segunda ordem do mesmo caso reusa o head, sem commit vazio
                continue
            self.commitar({nome: "x = 1\n"}, f"muda {nome}")
        head = self.head()
        for nome, texto in (("m.log", f"head={head}\nM1 · morreu\nrc=0\n"), ("p.log", f"head={head}\nRan 1 test\nOK\nrc=0\n")):
            (self.tmp / nome).write_text(texto, encoding="utf-8")
        extra = [x for b in briefs for x in ("--brief", b)]
        return self.check("entrega", self.pedido, "--branch", "melhoria/x", "--base", "develop", "--base-sha", self.base,
                          "--etapa", "codigo", "--mutantes", self.tmp / "m.log", "--pronto", self.tmp / "p.log", *extra)

    @unittest.expectedFailure  # vermelho: na develop e8136320, rc 0 com `escopo: confira "hooks/guarda.py"` (o --brief só imprime o sha)
    def test_x2_um_brief_selado_reprova_o_arquivo_fora(self):
        rc, saida = self.entregar_com([self.unico], "tests/test_x.py", "hooks/guarda.py")
        self.assertEqual(rc, 1, saida)
        self.assertIn(FORA, saida)
        self.assertIn("brief: ", saida)

    @unittest.expectedFailure  # vermelho: sem o declarado unido, o arquivo do outro brief sai `confira`, nunca `ok (declarado no brief)`
    def test_x2_uniao_de_dois_briefs_selados_declara_o_arquivo_de_qualquer_um(self):
        outro = self.brief("hooks/")
        for ordem in ((self.unico, outro), (outro, self.unico)):  # a ordem não muda o veredito
            with self.subTest(ordem=[a.name for a in ordem]):
                rc, saida = self.entregar_com(ordem, "tests/test_x.py", "hooks/guarda.py")
                self.assertEqual(rc, 0, saida)
                self.assertIn(OK_GUARDA, saida)
                self.assertIn(OK_TESTE, saida)
                self.assertNotIn(FORA, saida)

    @unittest.expectedFailure  # vermelho: o controle (só o declarado) sai `confira` (rc 0), nunca `ok (declarado no brief)`
    def test_x2_controle_so_o_declarado_passa_ok(self):
        rc, saida = self.entregar_com([self.unico], "tests/test_x.py")
        self.assertEqual(rc, 0, saida)
        self.assertIn(OK_TESTE, saida)
        self.assertNotIn("escopo: confira", saida)

    @unittest.expectedFailure  # vermelho: hoje rc 0 `confira`; no PR-3 (depois do PR-2) o forjado reprova e não alarga o declarado
    def test_x2_brief_forjado_nao_alarga_o_declarado(self):
        forjado = self.brief("tests/test_x.py hooks/", selo=False)
        rc, saida = self.entregar_com([self.unico, forjado], "tests/test_x.py", "hooks/guarda.py")
        self.assertEqual(rc, 1, saida)
        self.assertNotIn("escopo: ok (declarado no brief: hooks/", saida)


if __name__ == "__main__":
    unittest.main()
