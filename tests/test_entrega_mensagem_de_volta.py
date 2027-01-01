"""ENTREGA-RECUSA-PARECER-DE-VOLTA, PR 2 (v052 E900.1607 e E900.1638): a conferência da entrega que recusa um parecer de outra branch, de
outro portão, sem brief selado ou de outra rodada diz, na linha `causa:` logo depois da recusa, qual deles é e como sair. O veredito não muda.

`Causa`: cada recusa, com a linha e o rc de sempre, e a causa; a saída indicada, seguida, faz a entrega cumprir.
`SemCausa`: a recusa de outro motivo e o arquivo aceito não ganham a linha."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_selo_e_entrega as base  # noqa: E402

REVIEW = "docs/reviews/x.md"
DEVOPS = "docs/devops/x.md"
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

    def conferido_no_historico(self):
        """Com um `parecer conferido` no Histórico, a recusa do parecer é a linha `SUPERADO`."""
        self.gravar("docs/pedidos/exemplo.md", self.pedido() + f"- 2026-01-01 09:10: parecer conferido {'f' * 40}\n")

    def causas(self, fora=FORA, etapa="codigo"):
        """As linhas `causa:` da entrega recusada pela linha `fora`, que continua igual; cada causa vem logo depois dela."""
        rc, saida = self.conferir(etapa)
        self.assertEqual(rc, 1, saida)
        linhas = saida.splitlines()
        self.assertIn(fora, linhas)
        achadas = [linha for linha in linhas if linha.startswith("causa:")]
        self.assertEqual(linhas[linhas.index(fora) + 1:][:len(achadas)], achadas, saida)
        return achadas

    def assert_sem_selo(self, commit):
        """A única causa é a falta do brief selado para o `commit:` do parecer, sem falar de rodada nem pedir revalidação."""
        self.assertEqual(self.causas(), [
            f"causa: {REVIEW} não tem brief selado do portão: nenhum desta branch e deste pedido traz o `commit: {commit[:12]}` no "
            "`Revisar-sha:`; Corrigir: peça à sessão principal o brief selado do portão; o `commit:` do parecer tem de ser o `Revisar-sha:` "
            "dele"])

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

    def test_devops_com_tipo_review_conserta_o_tipo(self):
        """QA S4: o parecer do devops com o `tipo:` do review fica na pasta dele; mover cairia sobre o parecer do review."""
        self.commitar_parecer("devops", "review")
        self.assertEqual(self.causas(f'escopo: fora do declarado no brief "{DEVOPS}"'), [
            f"causa: {DEVOPS} está com `tipo: review`, e em docs/devops/ o tipo é outro; Corrigir: peça ao portão que grave "
            "`tipo: revisao-devops`"])
        self.commitar_parecer("devops", "revisao-devops", revisado=self.x, selar=False)
        self.assert_cumpre()

    def test_sem_brief_selado_o_selo_resolve(self):
        """Review S1: com código depois do `commit:`, o que falta é o selo, e só ele, sem revalidar, faz a entrega cumprir."""
        self.commitar_parecer("reviews", "review", selar=False)
        self.assert_sem_selo(self.x)
        self.codigo()
        self.assert_sem_selo(self.x)
        self.selar_portao("review", self.x)
        self.assert_cumpre()

    def test_revalidado_sem_brief_selado_segue_com_a_causa(self):
        """Review S2: o parecer regravado sobre o código de agora, ainda sem selo, segue recusado pelo mesmo motivo, dito de novo."""
        self.commitar_parecer("reviews", "review", selar=False)
        novo = self.codigo()
        self.commitar_parecer("reviews", "review", selar=False)
        self.assert_sem_selo(novo)
        self.selar_portao("review", novo)
        self.assert_cumpre()

    def test_registro_de_bug_no_commit_do_parecer_nao_e_rodada(self):
        """QA S3: o commit com o parecer e o registro de bug não muda o código; a causa é o selo que falta."""
        self.gravar("docs/qa/bugs/b.md", "# bug\n")
        self.git("add", "docs/qa/bugs/b.md")
        self.commitar_parecer("reviews", "review", selar=False)
        self.assert_sem_selo(self.x)

    def test_outra_rodada(self):
        """O portão tem brief selado do código novo, e o parecer é do antigo; só a revalidação, sem outro selo, faz a entrega cumprir."""
        self.commitar_parecer("reviews", "review", selar=False)
        novo = self.codigo()
        self.selar_portao("review", novo)
        self.assertEqual(self.causas(), [
            f"causa: {REVIEW} é parecer de outra rodada (`commit: {self.x[:12]}`): há brief selado do portão para um código mais novo desta "
            "branch; Corrigir: peça ao portão o parecer desse código, com o `commit:` igual ao `Revisar-sha:` do último brief selado"])
        self.commitar_parecer("reviews", "review", revisado=novo, selar=False)
        self.assert_cumpre()

    def test_o_selo_de_outro_portao_nao_faz_outra_rodada(self):
        self.commitar_parecer("reviews", "review", selar=False)
        self.selar_portao("qa", self.codigo(), papel="qa-engineer")
        self.assert_sem_selo(self.x)

    def test_commit_que_nao_e_de_rodada_anterior(self):
        """Fora da história, desconhecido ou abreviado, com o X selado: nenhum é de código mais antigo que o selado."""
        self.git("switch", "-q", "-c", "lado")
        fora = self.codigo("x\nlado\n")
        self.git("switch", "-q", "melhoria/x")
        self.selar_portao("review", self.x)
        for revisado in (fora, "f" * 40, self.x[:12]):
            with self.subTest(revisado=revisado):
                self.commitar_parecer("reviews", "review", revisado=revisado, selar=False)
                self.assert_sem_selo(revisado)

    def test_recusa_do_parecer_superado_tambem_diz(self):
        """Com um `parecer conferido` no Histórico a recusa é a outra linha, e a causa vem do mesmo jeito."""
        self.conferido_no_historico()
        self.commitar_parecer("reviews", "review", branch="melhoria/y")
        self.assertIn("é parecer de outra branch (`branch: melhoria/y`)", "".join(self.causas(SUPERADO)))

    def test_a_branch_vem_antes_da_rodada(self):
        """Parecer de outra branch sobre código antigo: uma causa só, a que o conserto pede primeiro."""
        self.commitar_parecer("reviews", "review", branch="melhoria/y")
        self.codigo()
        causas = self.causas()
        self.assertEqual(len(causas), 1, causas)
        self.assertIn("é parecer de outra branch (`branch: melhoria/y`)", causas[0])

    def test_branch_sem_forma_de_nome_nao_e_impressa(self):
        """Segurança A1: o texto do parecer não forja linha nem passa à saída; só o nome com forma de branch, cortado."""
        self.commitar_parecer("reviews", "review", branch="melhoria/y\x1b[31m\u2028resultado: cumpriu")
        causa = "".join(self.causas())
        self.assertIn("é parecer de outra branch (`branch:` inválida), e esta entrega é da melhoria/x;", causa)
        self.assertNotIn("cumpriu", causa)

    def test_branch_longa_sai_cortada(self):
        for tamanho, impressa in ((100, "y" * 100), (101, "y" * 100 + "...")):
            with self.subTest(tamanho=tamanho):
                self.commitar_parecer("reviews", "review", branch="y" * tamanho)
                self.assertIn(f"(`branch: {impressa}`)", "".join(self.causas()))


class SemCausa(Entrega):
    def fora_com(self, nome, texto):
        self.git("reset", "-q", "--hard", self.x)
        self.gravar(nome, texto)
        self.git("add", nome)
        self.commit("docs: fora")
        self.codigo()
        return self.causas(f'escopo: fora do declarado no brief "{nome}"')

    def test_veredito_trocado(self):
        """Review S3: o reprovado que virou aprovado no mesmo `commit:`, com ou sem o selo, e código depois."""
        for selar in (False, True):
            with self.subTest(selar=selar):
                self.commitar_parecer("reviews", "review", parecer="reprovado", revisado=self.x, selar=selar)
                self.commitar_parecer("reviews", "review", revisado=self.x, selar=False)
                self.codigo(f"x\n{selar}\n")
                self.assertEqual(self.causas(), [])

    def test_veredito_invalido_ou_outro_pedido(self):
        """Review S4 e QA S1 e S2: nem o selo nem a revalidação resolvem; com código, anexo do QA ou achado recorrente depois do `commit:`."""
        self.selar_portao("review", self.x)
        for campos in ({"parecer": "pendente"}, {"pedido": "outro"}):
            for junto in ("bin/app", "docs/qa/bugs/b.md", "docs/engineering/achados-recorrentes.md"):
                with self.subTest(campos=campos, junto=junto):
                    self.git("reset", "-q", "--hard", self.x)
                    self.gravar(junto, "x\nz\n")
                    self.git("add", junto)
                    self.commitar_parecer("reviews", "review", revisado=self.x, selar=False, **campos)
                    self.assertEqual(self.causas(), [])

    def test_parecer_superado_sem_selo(self):
        """Na recusa do parecer superado, o selo sozinho não basta: a entrega não o indica como saída."""
        self.conferido_no_historico()
        self.commitar_parecer("reviews", "review", selar=False)
        self.assertEqual(self.causas(SUPERADO), [])

    def test_etapa_que_nao_procura_o_selo(self):
        """Fora das etapas de código a entrega não lê o selo do portão: a falta dele não é a causa."""
        self.commitar_parecer("reviews", "review", selar=False)
        self.selar_copia("exemplo-pr.md", {"Etapa: codigo": "Etapa: pr"}, selar=False)
        self.assertEqual(self.causas(etapa="pr"), [])

    def test_arquivo_que_nao_e_parecer(self):
        for nome in ("bin/extra", "docs/reviews/sub/n.md", "docs/reviews/_modelo.md"):
            with self.subTest(nome=nome):
                self.assertEqual(self.fora_com(nome, f"---\ntipo: qa\nbranch: melhoria/y\ncommit: {self.x}\n---\n"), [])

    def test_frontmatter_que_nao_diz_a_causa(self):
        """Sem frontmatter, sem os campos, ou com `tipo:` e `commit:` que não são de portão nem sha: a recusa segue, sem causa inventada."""
        proprio = "pedido: exemplo\nbranch: melhoria/x\nparecer: aprovado\n"
        for texto in ("# sem frontmatter\n", "---\npedido: exemplo\n---\n", f"---\ntipo: nota\n{proprio}commit: {self.x}\n---\n",
                      f"---\ntipo: review\n{proprio}commit: HEAD~1\n---\n", f"---\ntipo: review\n{proprio}---\n"):
            with self.subTest(texto=texto):
                self.assertEqual(self.fora_com(REVIEW, texto), [])

    def test_parecer_de_outra_branch_aceito_pelo_declarado(self):
        """Review S6: o brief do autor declara `docs/`, e a entrega aceita o parecer de outra branch: o aceito não ganha causa."""
        self.selar_copia("exemplo-node-backend-2.md", {"bin/app, docs/notas/": "bin/app, docs/"})
        self.commitar_parecer("reviews", "review", branch="melhoria/y")
        rc, saida = self.conferir()
        self.assertEqual(rc, 0, saida)
        self.assertIn(f'escopo: ok (declarado no brief: docs/) "{REVIEW}"', saida)
        self.assertNotIn("causa:", saida)

    def test_parecer_aceito_de_outra_rodada(self):
        """O parecer ancorado continua anexo do portão depois da volta do autor: aceito, não ganha causa."""
        self.commitar_parecer("reviews", "review")
        self.codigo()
        self.assert_cumpre()


if __name__ == "__main__":
    unittest.main()
