"""ENTREGA-SEM-DECLARADO, PR-1 (v049 E1.1290, X1): a forma antiga do `forge-check entrega` (sem `--brief`) acha sozinha o brief selado da
branch e da etapa e confere o escopo contra o `## Entregar` dele, como a forma nova. Hoje ela imprime `escopo: confira` com rc 0 para o
arquivo fora do declarado. O PR-1 (E1.1742) tirou as marcas `expectedFailure` e trouxe o X5 (Base e Base-sha do brief achado iguais aos
passados) e o gatilho só na etapa `codigo`."""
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

    def brief(self, arquivos, etapa="codigo", selo=True, base_sha=None, base="develop"):
        self.n += 1
        pasta = self.pedido.parent.parent / "briefs"
        pasta.mkdir(parents=True, exist_ok=True)
        arq = pasta / f"p1-dev-{self.n}.md"
        arq.write_text(f"Agente destino: forge:dev\nPedido: docs/pedidos/p1.md\nEtapa: {etapa}\n"
                       f"Branch: melhoria/x   Base: {base}   Base-sha: {base_sha or self.base}\n\n## Objetivo\nx\n\n## Entregar\n- arquivos: {arquivos}\n",
                       encoding="utf-8")
        if selo:
            selar(self.pedido, arq)
        return arq

    def entregar_codigo(self, *arquivos, etapa="codigo", pedido=None, extra=()):
        for nome in arquivos:
            self.commitar({nome: "x = 1\n"}, f"muda {nome}")
        head = self.head()
        for nome, texto in (("m.log", f"head={head}\nM1 · morreu\nrc=0\n"), ("p.log", f"head={head}\nRan 1 test\nOK\nrc=0\n")):
            (self.tmp / nome).write_text(texto, encoding="utf-8")
        return self.check("entrega", pedido or self.pedido, "--branch", "melhoria/x", "--base", "develop", "--base-sha", self.base,
                          "--etapa", etapa, "--mutantes", self.tmp / "m.log", "--pronto", self.tmp / "p.log", *extra)

    def test_x1_arquivo_fora_do_declarado_reprova_sem_brief(self):
        rc, saida = self.entregar_codigo("tests/test_x.py", "hooks/guarda.py")
        self.assertEqual(rc, 1, saida)
        self.assertIn(FORA, saida)
        self.assertIn("brief: ", saida)  # a linha do brief achado pela branch e a etapa

    def test_x1_controle_so_o_declarado_passa_ok(self):
        rc, saida = self.entregar_codigo("tests/test_x.py")
        self.assertEqual(rc, 0, saida)
        self.assertIn(OK_TESTE, saida)
        self.assertNotIn("escopo: confira", saida)

    def test_x1_volta_herda_o_declarado_dos_briefs_selados_da_branch(self):
        self.brief("hooks/")  # o brief mais recente, selado, da mesma branch e etapa
        rc, saida = self.entregar_codigo("tests/test_x.py", "hooks/guarda.py")
        self.assertEqual(rc, 0, saida)
        self.assertIn(OK_GUARDA, saida)
        self.assertNotIn(FORA, saida)

    def test_volta_herda_arquivo_que_so_o_brief_anterior_declara(self):
        """A volta: `lib/a.py`, declarado só no brief anterior da branch (não é teste, que o head já realinha), segue `ok`."""
        self.brief("lib/a.py")
        self.brief("hooks/")
        rc, saida = self.entregar_codigo("lib/a.py", "hooks/guarda.py")
        self.assertEqual(rc, 0, saida)
        self.assertIn("escopo: ok (declarado no brief: lib/a.py)", saida)
        self.assertIn("(selado, anterior da mesma branch: escopo unido)", saida)

    def test_brief_de_outra_etapa_nao_declara(self):
        self.brief("hooks/", etapa="qa")
        rc, saida = self.entregar_codigo("tests/test_x.py", "hooks/guarda.py")
        self.assertEqual(rc, 1, saida)
        self.assertIn(FORA, saida)

    def test_brief_editado_depois_do_selo_nao_declara(self):
        arq = self.brief("hooks/")
        arq.write_text(arq.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        rc, saida = self.entregar_codigo("tests/test_x.py", "hooks/guarda.py")
        self.assertEqual(rc, 1, saida)
        self.assertIn(FORA, saida)

    def test_x5_brief_com_outra_base_e_o_mesmo_base_sha_nao_declara(self):
        """X5 (review A2): a metade `Base:` da guarda; o brief com `Base: homolog` e o mesmo Base-sha não declara."""
        self.brief("hooks/", base="homolog")
        rc, saida = self.entregar_codigo("tests/test_x.py", "hooks/guarda.py")
        self.assertEqual(rc, 0, saida)
        self.assertIn("Base ou Base-sha diferente dos passados: não declara (X5)", saida)
        self.assertNotIn("declarado no brief", saida)

    def test_x5_anterior_com_outro_base_sha_nao_entra_na_uniao(self):
        """X5 (review A1, sonda S1): p1-dev-1 de outra encarnação (Base-sha 000…0, `hooks/`) não une o escopo ao p1-dev-2 da entrega."""
        self.gravar_pedido()
        self.n = 0
        self.brief("hooks/", base_sha="0" * 40)
        self.brief("tests/test_x.py")
        rc, saida = self.entregar_codigo("hooks/guarda.py")
        self.assertEqual(rc, 1, saida)
        self.assertIn(FORA, saida)
        self.assertNotIn("anterior da mesma branch", saida)

    def test_x5_anterior_com_outra_base_nao_entra_na_uniao(self):
        """X5 (review A2 na união): o anterior com `Base: homolog` e o mesmo Base-sha também não une o escopo."""
        self.brief("hooks/", base="homolog")
        self.brief("tests/test_x.py")
        rc, saida = self.entregar_codigo("hooks/guarda.py")
        self.assertEqual(rc, 1, saida)
        self.assertIn(FORA, saida)

    def test_x5_brief_com_outro_base_sha_nao_declara(self):
        """X5: o brief selado mais recente da branch com Base-sha diferente do passado (branch recriada) não declara; o escopo fica confira."""
        self.brief("hooks/", base_sha="0" * 40)
        rc, saida = self.entregar_codigo("tests/test_x.py", "hooks/guarda.py")
        self.assertEqual(rc, 0, saida)
        self.assertIn("Base ou Base-sha diferente dos passados: não declara (X5)", saida)
        self.assertIn('escopo: confira "hooks/guarda.py"', saida)
        self.assertNotIn("declarado no brief", saida)

    def test_etapa_de_portao_segue_confira(self):
        """O gatilho é só a etapa `codigo` (decisão técnica do E1.1742): na `review`, o brief selado de codigo não declara."""
        rc, saida = self.entregar_codigo("tests/test_x.py", "hooks/guarda.py", etapa="review")
        self.assertEqual(rc, 0, saida)
        self.assertIn('escopo: confira "hooks/guarda.py"', saida)
        self.assertNotIn("declarado no brief", saida)

    def test_forma_com_brief_fica_como_hoje(self):
        """Com `--brief`, o PR-1 não muda nada: o escopo segue `confira` (a união de briefs é do PR-2)."""
        rc, saida = self.entregar_codigo("tests/test_x.py", "hooks/guarda.py", extra=("--brief", self.brief("hooks/")))
        self.assertIn('escopo: confira "hooks/guarda.py"', saida)
        self.assertNotIn("declarado no brief", saida)

    def test_sem_brief_selado_fica_como_hoje(self):
        """Sem brief selado da branch (o Histórico sem o selo), a forma antiga segue `confira` com rc 0."""
        self.gravar_pedido()
        rc, saida = self.entregar_codigo("tests/test_x.py", "hooks/guarda.py")
        self.assertEqual(rc, 0, saida)
        self.assertIn('escopo: confira "hooks/guarda.py"', saida)
        self.assertNotIn("brief: ", saida)

    def test_pedido_ilegivel_sai_rc_2(self):
        """O pedido que não existe não quebra a busca do brief: o `linhas_de_entrega` o reprova com rc 2, sem traceback."""
        rc, saida = self.entregar_codigo("tests/test_x.py", pedido=self.pedido.parent / "nao-existe.md")
        self.assertEqual(rc, 2, saida)
        self.assertIn("não consegui ler o pedido", saida)


if __name__ == "__main__":
    unittest.main()
