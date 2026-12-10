"""PREVIO-SUITE-FORA (v049 E1.1331, PR-2 do PREVIO-FALHA-POR-PARECER-OU-SUITE-FORA; desenho 45, ataques 281: AT4).

No `adiar` (o `--previo`, o passo 1 e o passo 3 do `forge-fechar`), sem a linha `- ci:` do parecer e com a regra no `commit:`
(`cobra_a_linha_do_ci`), a suíte local não supre a linha: o `suite_do_parecer` não pede mais a suíte dos módulos tocados (o aviso
`suíte:` some) e a recusa PARECER-LE-O-CI aponta o PR em rascunho (`gh pr create --draft`), cujo CI dá a linha. A violação segue,
exatamente uma, nos três caminhos (AT4). Sem rede (R-CUSTO): o `gh` é o `gh_json` simulado, sem PR.
"""
import contextlib
import io
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401  (o Repo roda git num repositório temporário)
import test_forge_check_pr as base  # noqa: E402  (o módulo, não os nomes: as classes de teste dele não rodam de novo aqui)

fc = base.fc
SEM_PR = (None, 'no pull requests found for branch "melhoria/x"')
PROVAS = ("", base.PROVA_COMPLETA)  # sem prova e com a prova completa da suíte: nenhuma supre a linha `- ci:`
# AT4: o `adiar` vem de três caminhos do `pr_da_cli`; os três têm de dar a mesma recusa, uma só.
CAMINHOS = {"previo": {"previo": True}, "passo 1 do fechar": {"sem_checks": True}, "passo 3 do fechar": {"adiar_suite": True}}


class SemALinhaDoCi(base.ProvaDaSuiteBase):
    def parecer(self, prova, regra=True):
        """O review aprovado de melhoria/x sem a linha `- ci:`; `regra=False`: o `commit:` é anterior à PARECER-LE-O-CI."""
        head = self.entregar()
        if regra:
            head = self.commitar({"bin/forge-check": "# PARECER-LE-O-CI\n"}, "regra")
        self.commitar({"docs/reviews/p1.md": base.REVIEW.format(c=head, prova=prova.format(h=head, b=self.base))}, "review")

    def pelo_cmd_pr(self, prova, suite=True, regra=True):
        self.parecer(prova, regra)
        erro = io.StringIO()
        with mock.patch.object(fc, "ci_verde_no_head", return_value=True), contextlib.redirect_stderr(erro):
            linhas = fc.cmd_pr(self.tmp, "p1", None, self.base, "melhoria/x", suite=suite)
        return linhas, erro.getvalue()

    def pela_cli(self, prova, **kw):
        self.parecer(prova)
        erro = io.StringIO()
        with mock.patch.object(fc, "gh_json", return_value=SEM_PR), contextlib.redirect_stderr(erro):
            saida = fc.pr_da_cli(self.tmp, "p1", base="develop", **kw)
        return [l for l in saida if "docs/reviews/p1.md" in l], erro.getvalue()

    def assert_so_a_linha_do_ci(self, linhas, erro):
        recusas = [l for l in linhas if "PARECER-LE-O-CI" in l]
        self.assertEqual(len(recusas), 1, linhas)
        self.assertNotIn("PARECER-SO-COM-CI-VERDE", "\n".join(linhas))
        self.assertNotIn(": suíte:", erro)  # a suíte não supre a linha: não se pede


class AdiarNaoPedeASuite(SemALinhaDoCi):
    def test_sem_a_linha_o_adiar_nao_pede_a_suite(self):
        for prova in PROVAS:
            with self.subTest(prova=prova):
                self.setUp()
                self.assert_so_a_linha_do_ci(*self.pelo_cmd_pr(prova))

    def test_sem_a_linha_a_recusa_aponta_o_rascunho(self):
        for suite in (False, True):
            with self.subTest(suite=suite):
                self.setUp()
                linhas, _ = self.pelo_cmd_pr("", suite=suite)
                recusas = [l for l in linhas if "PARECER-LE-O-CI" in l]
                self.assertEqual(len(recusas), 1, linhas)
                self.assertIn("gh pr create --draft", recusas[0])
                self.assertTrue(recusas[0].startswith("docs/reviews/p1.md: ci: o parecer aprovado traz a linha `- ci:"), recusas)

    def test_previo_sem_pr_so_a_linha_do_ci(self):
        self.assert_so_a_linha_do_ci(*self.pela_cli("", previo=True))


class Adiar3CaminhosAT4(SemALinhaDoCi):
    """S4 do AT4: o mesmo parecer, nos três caminhos do `adiar`, dá exatamente 1 PARECER-LE-O-CI e nenhum pedido de suíte."""

    def test_os_tres_caminhos_do_fechar_uma_recusa_e_sem_suite(self):
        for nome, kw in CAMINHOS.items():
            for prova in PROVAS:
                with self.subTest(caminho=nome, prova=prova):
                    self.setUp()
                    self.assert_so_a_linha_do_ci(*self.pela_cli(prova, **kw))


class Guardas(SemALinhaDoCi):
    """Não regressão (passam antes e depois do código): nada que barrava deixa de barrar (ADR 0019 E9 e E11; A5 do desenho)."""

    def test_sem_adiar_a_recusa_segue_uma(self):
        linhas, _ = self.pelo_cmd_pr("", suite=False)
        self.assertEqual(len([l for l in linhas if "PARECER-LE-O-CI" in l]), 1, linhas)

    def test_commit_anterior_a_regra_o_adiar_segue_pedindo_a_suite(self):
        linhas, erro = self.pelo_cmd_pr("", regra=False)
        self.assertEqual([l for l in linhas if "(PARECER-" in l], [])
        self.assertIn("aviso: docs/reviews/p1.md: suíte:", erro)


if __name__ == "__main__":
    unittest.main()
