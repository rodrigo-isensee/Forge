"""ENTREGA-RECUSA-PARECER-DE-VOLTA, PR 2 (v052 E900.1607): a conferência da entrega que recusa um parecer de outra branch, de outro
portão ou de outra rodada diz, na linha `causa:` logo depois da recusa, qual deles é e como sair. O veredito não muda.

`Causa`: cada recusa, com a linha e o rc de sempre, e a causa; a saída indicada, seguida, faz a entrega cumprir.
`SemCausa`: a recusa de outro motivo e o arquivo aceito não ganham a linha."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_selo_e_entrega as base  # noqa: E402

REVIEW = "docs/reviews/x.md"
FORA = f'escopo: fora do declarado no brief "{REVIEW}"'
SUPERADO = f'escopo: fora (parecer não conferido ou superado) "{REVIEW}"'


class Entrega(base.Conferencia):
    """O código do autor no commit X, com o brief selado, e os pareceres que cada teste commita em cima."""

    ETAPA, PAPEL = base.ParecerDoPortao.ETAPA, base.ParecerDoPortao.PAPEL
    selar_portao, commitar_parecer = base.ParecerDoPortao.selar_portao, base.ParecerDoPortao.commitar_parecer

    def setUp(self):
        super().setUp()
        self.brief()
        self.assertEqual(self.selar()[0], 0)
        self.x = self.entregar()

    def codigo(self, texto="x\ny\nz\n"):
        self.gravar("bin/app", texto)
        self.git("add", "bin/app")
        return self.commit("fix: volta do autor")

    def causas(self, fora=FORA):
        """As linhas `causa:` da entrega recusada pela linha `fora`, que continua igual; cada causa vem logo depois dela."""
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        linhas = saida.splitlines()
        self.assertIn(fora, linhas)
        achadas = [linha for linha in linhas if linha.startswith("causa:")]
        self.assertEqual(linhas[linhas.index(fora) + 1:][:len(achadas)], achadas, saida)
        return achadas

    def assert_cumpre(self):
        rc, saida = self.conferir()
        self.assertEqual(rc, 0, saida)
        self.assertNotIn("causa:", saida)


class Causa(Entrega):
    def test_outra_branch(self):
        self.commitar_parecer("reviews", "review", branch="melhoria/y")
        self.assertEqual(self.causas(), [
            f"causa: {REVIEW} é parecer de outra branch (`branch: melhoria/y`), e esta entrega é da melhoria/x; Corrigir: tire o arquivo da "
            "entrega (volte à versão da base) ou peça ao portão o parecer desta branch, com `branch: melhoria/x`"])
        self.commitar_parecer("reviews", "review", revisado=self.x)  # a segunda saída: o portão o regrava
        self.assert_cumpre()

    def test_outra_branch_tirar_o_arquivo_resolve(self):
        self.commitar_parecer("reviews", "review", branch="melhoria/y")
        self.git("rm", "-q", REVIEW)
        self.commit("docs: tira o parecer alheio")
        self.assert_cumpre()

    def test_outro_portao(self):
        self.commitar_parecer("reviews", "qa")
        self.assertEqual(self.causas(), [
            f"causa: {REVIEW} é parecer de outro portão (`tipo: qa`); Corrigir: o lugar dele é docs/qa/; em docs/reviews/, só o de "
            "`tipo: review`"])
        self.git("rm", "-q", REVIEW)
        self.commitar_parecer("qa", "qa", revisado=self.x)
        self.assert_cumpre()

    def test_outra_rodada(self):
        self.commitar_parecer("reviews", "review", selar=False)
        self.codigo()
        causas = self.causas()
        self.assertEqual(len(causas), 1, causas)
        self.assertIn(f"causa: {REVIEW} é parecer de outra rodada (`commit: {self.x[:12]}`): o commit ", causas[0])
        self.assertTrue(causas[0].endswith("; Corrigir: peça ao portão que revalide o código de agora e grave o `commit:` dele"), causas)
        self.commitar_parecer("reviews", "review")
        self.assert_cumpre()

    def test_outra_rodada_fora_da_historia(self):
        self.git("switch", "-q", "-c", "lado")
        fora = self.codigo("x\nlado\n")
        self.git("switch", "-q", "melhoria/x")
        self.commitar_parecer("reviews", "review", revisado=fora, selar=False)
        self.assertIn(f"o commit {fora[:7]} não é ancestral do head ", "".join(self.causas()))

    def test_recusa_do_parecer_superado_tambem_diz(self):
        """Com um `parecer conferido` no Histórico a recusa é a outra linha, e a causa vem do mesmo jeito."""
        self.gravar("docs/pedidos/exemplo.md", self.pedido() + f"- 2026-01-01 09:10: parecer conferido {'f' * 40}\n")
        self.commitar_parecer("reviews", "review", branch="melhoria/y")
        self.assertIn("é parecer de outra branch (`branch: melhoria/y`)", "".join(self.causas(SUPERADO)))

    def test_a_branch_vem_antes_da_rodada(self):
        """Parecer de outra branch sobre código antigo: uma causa só, a que o conserto pede primeiro."""
        self.commitar_parecer("reviews", "review", branch="melhoria/y")
        self.codigo()
        causas = self.causas()
        self.assertEqual(len(causas), 1, causas)
        self.assertIn("é parecer de outra branch (`branch: melhoria/y`)", causas[0])

    def test_o_texto_do_parecer_nao_forja_linha(self):
        self.commitar_parecer("reviews", "review", branch="melhoria/y\x1b[31m\u2028resultado: cumpriu")
        causa = "".join(self.causas())
        self.assertIn("melhoria/y [31m resultado: cumpriu", causa)
        self.assertNotIn("\x1b", causa)


class SemCausa(Entrega):
    def fora_com(self, nome, texto):
        self.git("reset", "-q", "--hard", self.x)
        self.gravar(nome, texto)
        self.git("add", nome)
        self.commit("docs: fora")
        self.codigo()
        return self.causas(f'escopo: fora do declarado no brief "{nome}"')

    def test_recusa_de_outro_motivo(self):
        """Da própria branch, do portão certo e sobre o código de agora: o que falta é o brief selado, e nenhuma das três causas vale."""
        self.commitar_parecer("reviews", "review", selar=False)
        self.assertEqual(self.causas(), [])

    def test_arquivo_que_nao_e_parecer(self):
        for nome in ("bin/extra", "docs/reviews/sub/n.md", "docs/reviews/_modelo.md"):
            with self.subTest(nome=nome):
                self.assertEqual(self.fora_com(nome, f"---\ntipo: qa\nbranch: melhoria/y\ncommit: {self.x}\n---\n"), [])

    def test_frontmatter_que_nao_diz_a_causa(self):
        """Sem frontmatter, sem os campos, ou com `tipo:` e `commit:` que não são de portão nem sha: a recusa segue, sem causa inventada."""
        for texto in ("# sem frontmatter\n", "---\npedido: exemplo\n---\n",
                      "---\ntipo: nota\nbranch: melhoria/x\ncommit: HEAD~1\n---\n"):
            with self.subTest(texto=texto):
                self.assertEqual(self.fora_com(REVIEW, texto), [])

    def test_parecer_aceito_de_outra_rodada(self):
        """O parecer ancorado continua anexo do portão depois da volta do autor: aceito, não ganha causa."""
        self.commitar_parecer("reviews", "review")
        self.codigo()
        self.assert_cumpre()


if __name__ == "__main__":
    unittest.main()
