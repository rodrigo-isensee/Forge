"""E1.34 (VOLTA-ENTREGA-CIRCULAR): o `brief gerar --volta` exigia uma `entrega conferida` da branch, e a entrega recusava o bug do QA
em docs/qa/bugs/ e o arquivo fora do escopo que só a volta corrige: o item ficava preso. A volta nasce sem entrega conferida quando um
parecer `reprovado` da branch, lido na ref, é o do último `parecer conferido` do `## Histórico` (o registro do Jarvis); o Entregar não
diz "já conferido", lista o que está fora do brief anterior para o Jarvis decidir, e a prova da entrega lê o diff desde o Base-sha."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_volta_por_delta  # noqa: E402
from test_volta_por_delta import git, no_historico, selar  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401


class _SemTestesHerdados(test_volta_por_delta.BriefDeVolta):
    """A base do `BriefDeVolta` (repositório, pedido, parecer reprovado em docs/reviews/p1.md), sem os testes dele."""


for _nome in [n for n in dir(test_volta_por_delta.BriefDeVolta) if n.startswith("test_")]:
    setattr(_SemTestesHerdados, _nome, None)

RECUSA = "nem parecer reprovado da branch com `parecer conferido <sha40>` no head"
SEM_CONFERIDA = "Escopo da entrega original sem entrega conferida da branch (VOLTA-ENTREGA-CIRCULAR)"


class VoltaSemEntregaConferida(_SemTestesHerdados):
    def setUp(self):
        super().setUp()
        self.p1 = self.head()  # o commit que grava docs/reviews/p1.md (reprovado, branch melhoria/x)

    def conferir_parecer(self, sha):
        no_historico(self.pedido, f"- 2026-10-19 16:06: parecer conferido {sha}\n")

    def gerar_volta(self, *extra):
        selar(self.pedido, self.brief_anterior)
        return self.check("brief", "gerar", "--pedido", self.pedido, "--destino", "forge:dev-exemplo",
                          "--volta", self.rel_anterior, "--ref", "melhoria/x", *extra)

    def test_reprovado_conferido_no_head_gera_a_volta_sem_entrega_conferida(self):
        self.commitar({"changelog.d/x.md": "- fragmento\n", "docs/qa/bugs/b1.md": "bug\n"}, "fragmento e bug do QA")
        self.conferir_parecer(self.p1)
        rc, saida = self.gerar_volta()
        self.assertEqual(rc, 0, saida)
        self.assertIn("## Entregar (volta 1)\n", saida)
        self.assertIn(SEM_CONFERIDA, saida)
        self.assertNotIn("já conferido", saida)  # sem entrega conferida, nada é dito conferido
        self.assertIn("etapas do brief anterior: [E1, E1.1, E2].\n", saida)  # o corte por IDs segue com as etapas do anterior
        self.assertIn("a função perde o erro de domínio [src/app.txt:3]", saida)
        fora = next(l for l in saida.splitlines() if "fora do brief anterior:" in l)
        self.assertTrue(fora.startswith("- PREENCHER: "), fora)  # o Jarvis decide; o gerado não declara nada sozinho
        self.assertIn("docs/qa/bugs/b1.md", fora)
        self.assertIn("src/app.txt", fora)
        self.assertNotIn("docs/reviews/p1.md", fora)  # o parecer do portão não é escopo do autor
        self.assertNotIn("changelog.d/x.md", fora)  # o fragmento da branch já é declarado

    def test_sem_conferida_a_prova_da_entrega_parte_do_base_sha(self):
        git("switch", "-q", "-c", "melhoria/outra", self.base, cwd=self.repo)
        outra = self.commitar({"src/outra.txt": "o\n"}, "entrega de outra branch")
        git("switch", "-q", "melhoria/x", cwd=self.repo)
        no_historico(self.pedido, f"- 2026-10-19 16:05: entrega conferida {outra}\n")
        self.conferir_parecer(self.p1)
        rc, saida = self.gerar_volta()
        self.assertEqual(rc, 0, saida)
        self.assertIn(f"--etapa codigo --desde {self.base}` · espera: rc=0", saida)

    def test_sem_parecer_conferido_recusa(self):
        rc, saida = self.gerar_volta()
        self.assertEqual(rc, 1, saida)
        self.assertIn(RECUSA, saida)
        self.assertNotIn("## Entregar", saida)

    def test_parecer_editado_depois_da_conferencia_recusa(self):
        self.conferir_parecer(self.p1)
        self.parecer("reprovado", self.ACHADOS + "- A4 (bloqueante) src/app.txt:9 · achado escrito depois da conferência\n")
        rc, saida = self.gerar_volta()
        self.assertEqual(rc, 1, saida)
        self.assertIn(RECUSA, saida)

    def test_parecer_conferido_aprovado_recusa(self):
        self.parecer("aprovado", "Sem achados.\n", nome="p2")
        self.conferir_parecer(self.head())
        rc, saida = self.gerar_volta("--parecer", "docs/reviews/p2.md")
        self.assertEqual(rc, 1, saida)
        self.assertIn(RECUSA, saida)

    def test_parecer_conferido_de_outra_branch_recusa(self):
        texto = self.REVIEW.format(c=self.c1[:7], p="reprovado", corpo=self.ACHADOS).replace("branch: melhoria/x", "branch: melhoria/outra")
        self.commitar({"docs/reviews/p1.md": texto}, "parecer de outra branch")
        self.conferir_parecer(self.head())
        rc, saida = self.gerar_volta()
        self.assertEqual(rc, 1, saida)
        self.assertIn(RECUSA, saida)


if __name__ == "__main__":
    unittest.main()
