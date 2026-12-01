"""Conferência da entrega com os pareceres de portão da própria branch (v048 E14.1029, grupo D1 do corte de 01/12).

1. ENTREGA-VOLTA-PARECER-SUPERADO: com `parecer conferido` no Histórico (M2), o parecer da branch ancorado num brief selado do portão
   não é "não conferido ou superado"; o sem âncora segue fora.
2. ENTREGA-PARECER-FORA-DA-CLASSE: o parecer de um portão que a classe da entrega não exige, da branch e do pedido, não é escopo; o de
   portão exigido, o de outra branch e o de outro pedido seguem fora.
3. ENTREGA-RECONHECE-PARECER-DE-RELEASE (parte do forge-check): o parecer do pedido `release-<versão>` ancorado num brief selado do portão
   dele na mesma branch vale na entrega do pedido do código; o de outro pedido de código e o de outra branch, não."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_conferencia_dois_pedidos as dois  # noqa: E402

ANCORADO = 'escopo: ok (anexo do portão: parecer de tech-lead da própria branch) "docs/reviews/x.md"'
SUPERADO = 'escopo: fora (parecer não conferido ou superado) "docs/reviews/x.md"'


class Base(dois.base.Conferencia):
    """O cenário do ParecerMandadoPeloPortao (entrega de código conferida e brief de portão selado), sem herdar os testes dele."""

    RELEASE = dois.ParecerMandadoPeloPortao.RELEASE
    portao = dois.ParecerMandadoPeloPortao.portao

    def setUp(self):
        super().setUp()
        self.brief()
        self.assertEqual(self.selar()[0], 0)
        self.entregar()
        self.revisado = self.git("rev-parse", "HEAD")
        self.n = 10

    def gravar_parecer(self, pasta="docs/reviews", tipo="review", pedido="exemplo", branch="melhoria/x", commit=None):
        rel = f"{pasta}/x.md"
        self.gravar(rel, f"---\ntipo: {tipo}\ncontrato: 1\npedido: {pedido}\nbranch: {branch}\ncommit: {commit or self.base}\n"
                         "parecer: reprovado\n---\n# parecer\n")
        self.git("add", rel)
        self.commit("docs: parecer")
        return rel

    def portao_sem_declarar(self, pedido="exemplo"):
        """Brief selado do portão de review cujo Revisar-sha é o Base-sha e cujo Entregar não declara o docs/reviews/x.md."""
        self.portao(pedido=pedido, arquivos="docs/reviews/outro.md", manda="nada")

    def conferido_no_historico(self):
        """Uma linha `parecer conferido` no Histórico (de outra branch): liga o M2 na etapa codigo."""
        pedido = self.proj / "docs/pedidos/exemplo.md"
        pedido.write_text(pedido.read_text(encoding="utf-8") + f"- 2026-01-01 10:00: parecer conferido {self.base}\n", encoding="utf-8")

    def linhas(self):
        return self.conferir()[1].splitlines()


class VoltaParecerSuperado(Base):
    def test_parecer_ancorado_na_volta_nao_e_superado(self):
        self.portao_sem_declarar()
        self.gravar_parecer()
        self.conferido_no_historico()
        linhas = self.linhas()
        self.assertIn(ANCORADO, linhas)
        self.assertNotIn(SUPERADO, linhas)

    def test_fora_da_etapa_de_codigo_o_ancorado_nao_e_anexo(self):
        self.portao_sem_declarar()
        self.gravar_parecer()
        self.gravar_parecer("docs/devops", "revisao-devops")
        self.selar_copia("exemplo-node-backend-2.md", {"Etapa: codigo": "Etapa: pr"}, selar=False)
        rc, saida = self.rodar("entrega", "--pedido", "exemplo", "--branch", "melhoria/x", "--etapa", "pr", "--so-leitura")
        for nome in ("docs/reviews/x.md", "docs/devops/x.md"):
            self.assertIn(f'escopo: fora do declarado no brief "{nome}"', saida)
        self.assertNotIn(ANCORADO, saida)

    def test_parecer_sem_ancora_segue_superado(self):
        self.portao_sem_declarar()
        self.gravar_parecer(commit="e" * 40)
        self.conferido_no_historico()
        self.assertIn(SUPERADO, self.linhas())


class ParecerForaDaClasse(Base):
    def test_parecer_de_portao_que_a_classe_nao_exige_nao_e_escopo(self):
        self.gravar_parecer("docs/devops", "revisao-devops")
        rc, saida = self.conferir()
        self.assertIn('escopo: ok (parecer de devops que a classe não exige: não é escopo do autor) "docs/devops/x.md"', saida)
        self.assertEqual(rc, 0, saida)

    def test_parecer_de_portao_exigido_segue_fora(self):
        self.gravar_parecer("docs/reviews", "review")
        self.assertIn('escopo: fora do declarado no brief "docs/reviews/x.md"', self.linhas())

    def test_parecer_de_outra_branch_ou_de_outro_pedido_segue_fora(self):
        for campos in ({"branch": "melhoria/y"}, {"pedido": "outro"}):
            with self.subTest(**campos):
                self.gravar_parecer("docs/devops", "revisao-devops", **campos)
                self.assertIn('escopo: fora do declarado no brief "docs/devops/x.md"', self.linhas())

    def test_parecer_sem_frontmatter_segue_fora(self):
        self.gravar("docs/devops/x.md", "# parecer sem frontmatter\n")
        self.git("add", "docs/devops/x.md")
        self.commit("docs: sem frontmatter")
        self.assertIn('escopo: fora do declarado no brief "docs/devops/x.md"', self.linhas())

    def test_classe_que_exige_o_portao_mantem_fora(self):
        self.gravar_parecer("docs/devops", "revisao-devops")
        sem_peso = lambda exigidos: dois.fc.parecer_sem_peso(self.proj, "HEAD", "docs/devops/x.md", "revisao-devops",  # noqa: E731
                                                              "melhoria/x", {"exemplo"}, lambda: exigidos)
        self.assertTrue(sem_peso(["review"]))
        self.assertFalse(sem_peso(["review", "revisao-devops"]))


class ReconheceParecerDeRelease(Base):
    def test_parecer_da_release_ancorado_vale_na_entrega_do_codigo(self):
        self.portao_sem_declarar(pedido=self.RELEASE)
        self.gravar_parecer(pedido=self.RELEASE)
        self.assertIn(ANCORADO, self.linhas())

    def test_parecer_de_outro_pedido_de_codigo_segue_fora(self):
        self.portao_sem_declarar(pedido="outro")
        self.gravar_parecer(pedido="outro")
        self.assertIn('escopo: fora do declarado no brief "docs/reviews/x.md"', self.linhas())

    def test_parecer_da_release_de_outra_branch_segue_fora(self):
        self.portao_sem_declarar(pedido=self.RELEASE)
        self.gravar_parecer(pedido=self.RELEASE, branch="melhoria/y")
        self.assertIn('escopo: fora do declarado no brief "docs/reviews/x.md"', self.linhas())

    def test_entrega_da_release_reconhece_so_o_pedido_com_codigo_na_branch(self):
        self.brief_de(self.RELEASE, "codigo")
        self.brief_de("so-portao", "review")
        self.brief_de("outra-branch", "codigo", branch="melhoria/y")
        for pedido in (self.RELEASE, "so-portao", "outra-branch"):
            self.gravar(f"docs/pedidos/{pedido}.md", f"---\nid: {pedido}\n---\n# {pedido}\n\n## Histórico\n")
        achados = [p for p, _, _ in dois.fc.pedidos_que_se_reconhecem(self.proj, self.RELEASE, "melhoria/x")]
        self.assertEqual(achados, ["exemplo"])
        self.assertEqual([p for p, _, _ in dois.fc.pedidos_que_se_reconhecem(self.proj, "exemplo", "melhoria/x")], [self.RELEASE])

    def brief_de(self, pedido, etapa, branch="melhoria/x"):
        self.n += 1
        self.gravar(f"docs/briefs/{pedido}-b{self.n}.md", f"Pedido: {pedido}\nBranch: {branch}   Base: develop\nEtapa: {etapa}\n\n## Objetivo\nx\n")


if __name__ == "__main__":
    unittest.main()
