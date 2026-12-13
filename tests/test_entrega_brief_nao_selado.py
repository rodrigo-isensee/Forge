"""ENTREGA-SEM-DECLARADO, PR-2 (v049 E1.1293, X3): o `--brief` do `forge-check entrega` cujo selo (`brief selado <caminho> <sha256>`) não
está no `## Histórico` do pedido reprova (`escopo: brief não selado`) e não conta na união; o brief de outra entrega segue reprovando
(`união de briefs de entregas diferentes`). O PR-2 (E1.1775) os deixou verdes.
Fixture copiada de tests/test_entrega_declarado_selado.py (branch melhoria/v049-entrega-declarado-selado), sem importá-la."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_volta_por_delta import Repositorio, selar  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

NAO_SELADO = "escopo: brief não selado docs/briefs/"
OUTRA_ENTREGA = "escopo: união de briefs de entregas diferentes docs/briefs/"


class BriefNaoSelado(Repositorio):
    """Repositório git temporário, sem rede, com o pedido em diretório temporário (o `Repositorio`); os briefs moram em `docs/briefs/`
    da raiz do pedido. O do setUp (`legitimo`) é selado e declara só `tests/test_x.py`."""

    def setUp(self):
        super().setUp()
        self.n = 0
        self.gravar_pedido()
        self.legitimo = self.brief("tests/test_x.py")

    def brief(self, arquivos, branch="melhoria/x", selo=True):
        self.n += 1
        pasta = self.pedido.parent.parent / "briefs"
        pasta.mkdir(parents=True, exist_ok=True)
        arq = pasta / f"p1-dev-{self.n}.md"
        arq.write_text(f"Agente destino: forge:dev\nPedido: docs/pedidos/p1.md\nEtapa: codigo\n"
                       f"Branch: {branch}   Base: develop   Base-sha: {self.base}\n\n## Objetivo\nx\n\n## Entregar\n- arquivos: {arquivos}\n",
                       encoding="utf-8")
        if selo:
            selar(self.pedido, arq)
        return arq

    def entregar(self, *briefs):
        """Entrega de código (só tests/test_x.py mudado) conferida com cada `--brief`; os logs de mutação e pronto são válidos."""
        self.commitar({"tests/test_x.py": "x = 1\n"}, "muda tests/test_x.py")
        head = self.head()
        for nome, texto in (("m.log", f"head={head}\nM1 · morreu\nrc=0\n"), ("p.log", f"head={head}\nRan 1 test\nOK\nrc=0\n")):
            (self.tmp / nome).write_text(texto, encoding="utf-8")
        args = []
        for b in briefs:
            args += ["--brief", f"docs/briefs/{b.name}"]
        return self.check("entrega", self.pedido, "--branch", "melhoria/x", "--base", "develop", "--base-sha", self.base,
                          "--etapa", "codigo", "--mutantes", self.tmp / "m.log", "--pronto", self.tmp / "p.log", *args)

    def test_x3_brief_forjado_sem_selo_reprova(self):
        forjado = self.brief("tests/test_x.py hooks/", selo=False)
        rc, saida = self.entregar(forjado)
        self.assertEqual(rc, 1, saida)
        self.assertIn(NAO_SELADO + forjado.name, saida)

    def test_x3_forjado_ao_lado_do_selado_reprova_e_nao_entra_na_uniao(self):
        forjado = self.brief("tests/test_x.py hooks/", selo=False)
        rc, saida = self.entregar(self.legitimo, forjado)
        self.assertEqual(rc, 1, saida)
        self.assertIn(NAO_SELADO + forjado.name, saida)
        self.assertNotIn("união de 2 briefs", saida)

    def test_x3_brief_selado_e_depois_editado_reprova(self):
        editado = self.brief("tests/test_x.py")
        editado.write_text(editado.read_text(encoding="utf-8").replace("tests/test_x.py", "tests/test_x.py hooks/"), encoding="utf-8")
        rc, saida = self.entregar(editado)
        self.assertEqual(rc, 1, saida)
        self.assertIn(NAO_SELADO + editado.name, saida)

    def test_x3_sonda_do_brief_nao_selado_fica_de_fora(self):
        """`sondas_no_corpus` pula o brief sem selo: a sonda dele não vira linha (nem ok nem fora do corpus); só o `não selado` reprova."""
        sonda = "- (sonda review abcdef1 S1) grave no corpus da branch: entrada-que-nao-esta-no-corpus · espera: rc 1"
        forjado = self.brief(f"tests/test_x.py\n{sonda}", selo=False)
        rc, saida = self.entregar(forjado)
        self.assertEqual(rc, 1, saida)
        self.assertIn(NAO_SELADO + forjado.name, saida)
        self.assertNotIn("sonda S1", saida)

    def test_sonda_do_brief_selado_segue_conferida(self):
        """Controle do anterior: com selo, a mesma sonda fora do corpus reprova pela linha dela."""
        sonda = "- (sonda review abcdef1 S1) grave no corpus da branch: entrada-que-nao-esta-no-corpus · espera: rc 1"
        rc, saida = self.entregar(self.brief(f"tests/test_x.py\n{sonda}"))
        self.assertEqual(rc, 1, saida)
        self.assertIn("escopo: sonda S1 de review abcdef1 fora do corpus da branch (PAR-P1)", saida)

    def test_nao_regressao_brief_de_outra_entrega_reprova(self):
        """A develop já reprova: o brief SELADO de outra Branch não une (o selo não o salva)."""
        outro = self.brief("tests/test_x.py", branch="melhoria/outro")
        rc, saida = self.entregar(outro)
        self.assertEqual(rc, 1, saida)
        self.assertIn(OUTRA_ENTREGA + outro.name, saida)

    def test_controle_brief_selado_passa(self):
        rc, saida = self.entregar(self.legitimo)
        self.assertEqual(rc, 0, saida)
        self.assertIn(f"brief: docs/briefs/{self.legitimo.name} sha256 ", saida)
        self.assertNotIn("não selado", saida)

    def test_controle_dois_briefs_selados_unem(self):
        outro = self.brief("tests/test_y.py")
        rc, saida = self.entregar(self.legitimo, outro)
        self.assertEqual(rc, 0, saida)
        self.assertIn("união de 2 briefs", saida)
        self.assertNotIn("não selado", saida)


if __name__ == "__main__":
    unittest.main()
