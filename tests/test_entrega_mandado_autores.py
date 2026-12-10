"""PARECER-MANDADO-SEM-AUTORES-DA-VOLTA (v049 E1.1105): o parecer anexo mandado por brief selado do portão (`parecer_mandado_pelo_portao`)
lê os autores da volta e o blob conferido, como o `parecer_mesclado_na_volta` (E50.6, A4): com o papel do tipo autor da volta, ou sem
nenhum autor lido (falha fechada), só vale com o blob do último `parecer conferido` do Histórico."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_conferencia_dois_pedidos as dois  # noqa: E402

base, fc = dois.base, dois.fc
QA = "docs/qa/x.md"
OK_QA = f'escopo: ok (anexo do portão: parecer de qa mandado por brief selado do portão da branch) "{QA}"'
FORA_QA = f'escopo: fora do declarado no brief "{QA}"'


class MandadoSemAutores(base.Conferencia):
    RELEASE = dois.ParecerMandadoPeloPortao.RELEASE
    def setUp(self):  # o do ParecerMandadoPeloPortao, sem herdar os testes dele
        super().setUp()
        self.brief()
        self.assertEqual(self.selar()[0], 0)
        self.entregar()
        self.revisado = self.git("rev-parse", "HEAD")
        self.n = 10

    portao = dois.ParecerMandadoPeloPortao.portao
    parecer = dois.ParecerMandadoPeloPortao.parecer
    assert_anexo = dois.ParecerMandadoPeloPortao.assert_anexo

    def qa_autor(self):
        """Um brief selado de `codigo` desta branch e deste pedido com o qa-engineer como `Agente destino` (autor da volta)."""
        self.selar_copia("exemplo-qa-engineer-1.md", {"Agente destino: forge:node-backend": "Agente destino: forge:qa-engineer"}, selar=False)

    def parecer_qa(self, corpo="# parecer\n"):
        self.gravar(QA, f"---\ntipo: qa\ncontrato: 1\npedido: {self.RELEASE}\nbranch: melhoria/x\ncommit: {self.revisado}\n"
                        f"parecer: aprovado\n---\n{corpo}")
        self.git("add", QA)
        return self.commit("docs(qa): parecer")

    def mandado_qa(self):
        self.portao(papel="qa-engineer", etapa="qa", arquivos=QA)

    def conferido(self, sha):
        self.gravar("docs/pedidos/exemplo.md", self.pedido() + f"- 2026-01-01 10:00: parecer conferido {sha}\n")

    def saida(self, rc_esperado):
        rc, saida = self.conferir()
        self.assertEqual(rc, rc_esperado, saida)
        return saida

    def test_a1_qa_autor_da_volta_sem_blob_conferido_segue_fora(self):
        self.qa_autor()
        self.mandado_qa()
        self.parecer_qa()
        saida = self.saida(1)
        self.assertNotIn(OK_QA, saida)
        self.assertIn(FORA_QA, saida)

    def test_a2_papel_do_tipo_fora_dos_autores_segue_anexo(self):
        self.qa_autor()
        self.portao()
        self.parecer()
        self.assert_anexo()

    def test_a3_qa_autor_com_o_parecer_trazido_segue_anexo(self):
        self.qa_autor()
        self.mandado_qa()
        self.conferido(self.parecer_qa())
        self.assertIn(OK_QA, self.saida(0))

    def test_a4_sem_autor_lido_falha_fechada(self):
        self.portao()
        self.parecer()
        head = self.git("rev-parse", "HEAD")
        nome = "docs/reviews/x.md"
        args = (str(self.proj), self.base, head, nome, "review", "melhoria/x", "exemplo")
        self.assertTrue(fc.parecer_mandado_pelo_portao(*args, {"node-backend"}, {}))
        self.assertFalse(fc.parecer_mandado_pelo_portao(*args, set(), {}))
        self.assertTrue(fc.parecer_mandado_pelo_portao(*args, set(), {nome: head}))  # o blob conferido vale

    def test_a5_blob_alterado_depois_do_conferido_segue_fora(self):
        self.qa_autor()
        self.mandado_qa()
        self.conferido(self.parecer_qa())
        self.parecer_qa("# parecer.\n")
        saida = self.saida(1)
        self.assertNotIn(OK_QA, saida)
        self.assertIn(FORA_QA, saida)


if __name__ == "__main__":
    unittest.main()
