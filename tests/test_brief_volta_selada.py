"""BRIEF-VOLTA-CONTA-SEM-SELO (v048 E14.374): `forge-check brief gerar --volta` parte do último brief SELADO da branch. O brief de
volta gerado e nunca selado (sem a linha `brief selado <arquivo> <sha256>` no Histórico do pedido, com o sha256 do arquivo) não conta
como volta, não é sucessor do anterior e não serve de anterior; o selado segue contando (R-QA)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_volta_por_delta  # noqa: E402
from test_volta_por_delta import conferida, git, selar  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401


class _SemTestesHerdados(test_volta_por_delta.BriefDeVolta):
    """A base do `BriefDeVolta` (repositório, pedido, parecer reprovado), sem rodar de novo os testes dele aqui."""


for _nome in [n for n in dir(test_volta_por_delta.BriefDeVolta) if n.startswith("test_")]:
    setattr(_SemTestesHerdados, _nome, None)


class VoltaSelada(_SemTestesHerdados):
    def setUp(self):
        super().setUp()
        self.rascunho = self.repo / "docs" / "briefs" / "pedido-sintetico-dev-exemplo-2.md"

    def gerar_cru(self, volta=None):
        """O `brief gerar --volta` sem selar nada antes (o `gerar` da base sela o anterior)."""
        conferida(self.pedido, self.c1)  # E14.875: a volta parte de uma entrega conferida da branch
        args = ["brief", "gerar", "--pedido", self.pedido, "--destino", "forge:dev-exemplo",
                "--volta", volta or self.rel_anterior, "--ref", "melhoria/x"]
        return self.check(*args)

    def com_rascunho(self):
        """O selado (volta 0) e, depois dele, a volta 1 gerada e nunca selada, da mesma branch."""
        selar(self.pedido, self.brief_anterior)
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 0, saida)
        self.assertIn("## Entregar (volta 1)\n", saida)
        self.rascunho.write_text(saida, encoding="utf-8")
        return saida

    def test_volta_parte_do_selado_e_ignora_o_rascunho(self):
        self.com_rascunho()
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 0, saida)
        self.assertNotIn("já tem volta", saida)
        self.assertIn("## Entregar (volta 1)\n", saida)  # o rascunho não conta na numeração
        rc, conferencia = self.conferir(self.preenchido(saida), nome="pedido-sintetico-dev-exemplo-3.md")
        self.assertNotIn("numeração contornada", conferencia)
        self.assertNotIn("já tem volta", conferencia)

    def test_rascunho_nao_serve_de_anterior(self):
        self.com_rascunho()
        rc, saida = self.gerar_cru(volta="docs/briefs/pedido-sintetico-dev-exemplo-2.md")
        self.assertEqual(rc, 1, saida)
        self.assertIn("não é brief selado do pedido", saida)
        self.assertNotIn("## Entregar", saida)

    def test_anterior_sem_selo_e_recusado(self):
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 1, saida)
        self.assertIn("não é brief selado do pedido", saida)

    def test_selo_com_outro_sha_nao_vale(self):  # de anterior, selado é o sha256 batendo com o arquivo, não só o nome no Histórico
        selar(self.pedido, self.brief_anterior, sha="0" * 64)
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 1, saida)
        self.assertIn("não é brief selado do pedido", saida)
        selar(self.pedido, self.brief_anterior)
        self.com_rascunho()
        selar(self.pedido, self.rascunho, sha="0" * 64)  # o nome selado com outro conteúdo conta como volta, sem ser lido (E14.1265)
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 0, saida)
        self.assertIn("## Entregar (volta 2)\n", saida)

    def test_volta_selada_editada_segue_contando(self):  # segurança S1: editar 1 byte da volta selada não zera a contagem (R-QA)
        self.com_rascunho()
        selar(self.pedido, self.rascunho)
        with open(self.rascunho, "a", encoding="utf-8") as f:
            f.write("\n")
        rc, saida = self.gerar_cru()  # E14.1265: o sha fora do selo conta como o apagado, volta sem ser lido nem virar sucessor
        self.assertEqual(rc, 0, saida)
        self.assertIn("## Entregar (volta 2)\n", saida)
        self.assertNotIn("## Entregar (volta 1)\n", saida)

    def test_conferencia_recusa_anterior_nunca_selado(self):  # segurança S2: o Volta-de: para um brief sem selo reprova, como no gerar
        self.com_rascunho()
        selar(self.pedido, self.rascunho)
        rc, segunda = self.gerar_cru(volta="docs/briefs/pedido-sintetico-dev-exemplo-2.md")
        self.assertEqual(rc, 0, segunda)
        pedido = Path(self.pedido)
        pedido.write_text("".join(l for l in pedido.read_text(encoding="utf-8").splitlines(keepends=True)
                                  if "brief selado docs/briefs/pedido-sintetico-dev-exemplo-2.md " not in l), encoding="utf-8")
        rc, conferencia = self.conferir(self.preenchido(segunda), nome="pedido-sintetico-dev-exemplo-3.md")
        self.assertNotEqual(rc, 0, conferencia)
        self.assertIn("pedido-sintetico-dev-exemplo-2.md\" não é brief selado do pedido", conferencia)

    def test_volta_selada_segue_contando(self):
        volta1 = self.com_rascunho()
        selar(self.pedido, self.rascunho)
        rc, saida = self.gerar_cru()
        self.assertEqual(rc, 1, saida)
        self.assertIn("já tem volta", saida)  # selada, a volta 1 é sucessora do anterior
        rc, segunda = self.gerar_cru(volta="docs/briefs/pedido-sintetico-dev-exemplo-2.md")
        self.assertEqual(rc, 0, segunda)
        self.assertIn("## Entregar (volta 2)\n", segunda)
        rc, conferencia = self.conferir(self.preenchido(volta1), nome="pedido-sintetico-dev-exemplo-3.md")
        self.assertIn("já tem volta", conferencia)  # na conferência, o selado segue sucessor

    def test_volta_selada_reconferida_nao_e_sucessora_de_si(self):  # o próprio brief, já selado, fica fora da contagem
        volta1 = self.preenchido(self.com_rascunho())
        self.rascunho.write_text(volta1, encoding="utf-8")
        selar(self.pedido, self.rascunho)
        _, conferencia = self.conferir(volta1, nome="pedido-sintetico-dev-exemplo-2.md")
        self.assertNotIn("já tem volta", conferencia)
        self.assertNotIn("numeração contornada", conferencia)

    def test_conferencia_ignora_o_rascunho_na_contagem(self):  # R-QA conta os selados: o rascunho não sobe a volta do item
        saida = self.com_rascunho()
        _, conferencia = self.conferir(self.preenchido(saida), nome="pedido-sintetico-dev-exemplo-3.md")
        self.assertNotIn("do item) sem", conferencia)
        self.assertNotIn("já tem volta", conferencia)


class VoltaSemEntregaConferida(_SemTestesHerdados):
    """E14.875 (VOLTA-SEM-ENTREGA-CONFERIDA): o `gerar --volta` escrevia 'Escopo da entrega original, já conferido' sem nenhuma
    `entrega conferida` da branch no `## Histórico`; agora recusa (rc 1) e manda conferir a entrega antes."""

    def gerar_sem_conferida(self, *conferidas):
        selar(self.pedido, self.brief_anterior)
        for sha in conferidas:
            conferida(self.pedido, sha)
        return self.check("brief", "gerar", "--pedido", self.pedido, "--destino", "forge:dev-exemplo",
                          "--volta", self.rel_anterior, "--ref", "melhoria/x")

    def test_volta_sem_entrega_conferida_da_branch_recusa(self):
        git("switch", "-q", "-c", "melhoria/outra", self.base, cwd=self.repo)
        outra = self.commitar({"src/outra.txt": "o\n"}, "entrega de outra branch")
        git("switch", "-q", "melhoria/x", cwd=self.repo)
        casos = {"nenhuma conferida": (), "conferida de outra branch": (outra,), "conferida já na base": (self.base,)}
        for nome, conferidas in casos.items():
            with self.subTest(nome):
                self.pedido.write_text(self.PEDIDO_FIXTURE.read_text(encoding="utf-8"), encoding="utf-8")
                rc, saida = self.gerar_sem_conferida(*conferidas)
                self.assertEqual(rc, 1, saida)
                self.assertIn("nenhuma linha `entrega conferida <sha40>` do ## Histórico é da branch", saida)
                self.assertIn("confira a entrega antes", saida)
                self.assertNotIn("## Entregar", saida)

    def test_volta_com_entrega_conferida_da_branch_gera(self):
        rc, saida = self.gerar_sem_conferida(self.c1)
        self.assertEqual(rc, 0, saida)
        self.assertIn("## Entregar (volta 1)\n", saida)


if __name__ == "__main__":
    unittest.main()
