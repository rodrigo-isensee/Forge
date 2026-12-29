"""ENTREGA-RECUSA-PARECER-DE-VOLTA (v052 E900.890), corte 1: `bin/forge_parecer_de_volta.py` decide, no selo do brief de portão, a
recusa do parecer de outra branch que a conferência da entrega recusaria depois.

`Selo`: a decisão, com as funções reais do `forge-check` e um repositório git temporário (T1 a T9 e os ramos de falha).
`EntregaNaoAfrouxa`: o que a conferência da entrega recusa hoje segue recusado, e o parecer reescrito para a branch segue aceito."""
import hashlib
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_selo_e_entrega as base  # noqa: E402

sys.path.insert(0, str(base.RAIZ / "bin"))
import forge_parecer_de_volta as volta  # noqa: E402

fc = base.fc
CTX = {nome: getattr(fc, nome) for nome in volta.NOMES}
PASTAS = {"review": "docs/reviews", "qa": "docs/qa", "seguranca": "docs/security"}


def parecer(branch, commit, tipo="qa", veredito="aprovado"):
    return (f"---\ntipo: {tipo}\ncontrato: 1\npedido: exemplo\nbranch: {branch}\ncommit: {commit}\nparecer: {veredito}\n"
            "revisor: forge:qa-engineer\ndata: 2026-01-01\n---\n# parecer\n")


class ComParecerDaVersao(base.Conferencia):
    """A develop já traz `docs/<pasta>/versao.md` com `branch: melhoria/versao`; a `melhoria/x` nasce dela."""

    def setUp(self):
        super().setUp()
        self.git("switch", "-q", "develop")
        for pasta in PASTAS.values():
            self.gravar(f"{pasta}/versao.md", parecer("melhoria/versao", self.base))
        self.git("add", *PASTAS.values())
        self.commit("docs: pareceres da versão")
        self.git("push", "-q", "origin", "develop")
        self.git("fetch", "-q", "origin")
        self.git("switch", "-q", "melhoria/x")
        self.git("merge", "-q", "--ff-only", "develop")
        self.base = self.git("rev-parse", "HEAD")

    def gravar_e_commitar(self, **arquivos):
        for rel, texto in arquivos.items():
            self.gravar(rel, texto)
            self.git("add", rel)
        return self.commit("mudança")


class Selo(ComParecerDaVersao):
    def setUp(self):
        super().setUp()
        self.x = self.gravar_e_commitar(**{"bin/app": "x\ny\n"})

    def recusas(self, arquivos="docs/qa/x.md, docs/qa/versao.md", manda="revalidar os pareceres", etapa="qa", conferidas=(),
                branch="melhoria/x", base_sha=None):
        base_sha = self.base if base_sha is None else base_sha
        texto = (f"Pedido: exemplo\nBranch: {branch}   Base: develop   Base-sha: {base_sha}\nEtapa: {etapa}\n\n## Entregar\n"
                 f"- {manda}\n- arquivos: {arquivos}\n\n## Ler\n- branch: melhoria/x\n")
        historico = "".join(f"- 2026-01-01 09:30: entrega conferida {sha}\n" for sha in conferidas)
        return volta.recusas_do_selo(self.proj, texto, base.PEDIDO + historico, CTX)

    def assert_recusa(self, recusas, arquivo="docs/qa/versao.md", outra="melhoria/versao"):
        self.assertEqual(len(recusas), 1, recusas)
        linha, reprova = recusas[0]
        self.assertIs(reprova, True)
        self.assertIn(f"parecer: {arquivo} é parecer da branch {outra}, ", linha)
        self.assertIn("Corrigir: revalide só depois da entrega conferida", linha)
        self.assertIn("escreva `branch: melhoria/x` no Entregar", linha)

    def test_t1_o_proprio_e_o_alheio_recusa_nas_tres_etapas(self):
        for etapa, pasta in PASTAS.items():
            with self.subTest(etapa=etapa):
                self.assert_recusa(self.recusas(f"{pasta}/x.md, {pasta}/versao.md", etapa=etapa), f"{pasta}/versao.md")

    def test_t1_o_brief_do_autor_nao_e_desta_regra(self):
        self.assertEqual(self.recusas(etapa="codigo"), [])

    def test_t2_so_o_proprio_ja_commitado_sela(self):
        self.gravar_e_commitar(**{"docs/qa/x.md": parecer("melhoria/x", self.x)})
        self.assertEqual(self.recusas("docs/qa/x.md"), [])

    def test_t3_conferida_com_parecer_em_cima_ou_no_head_sela(self):
        self.assertEqual(self.recusas(conferidas=[self.x]), [])
        self.gravar_e_commitar(**{"docs/reviews/x.md": parecer("melhoria/x", self.x, "review")})
        self.assertEqual(self.recusas(conferidas=[self.x]), [])

    def test_t4_conferida_com_codigo_em_cima_recusa(self):
        self.gravar_e_commitar(**{"bin/app": "x\ny\nz\n"})
        self.assert_recusa(self.recusas(conferidas=[self.x]))

    def test_t5_conferida_herdada_da_base_recusa(self):
        """A conferida é o commit da base, e a branch só tem pareceres: sem o corte do que é da base, ela cobriria o head."""
        self.git("reset", "-q", "--hard", self.base)
        self.gravar_e_commitar(**{"docs/reviews/x.md": parecer("melhoria/x", self.base, "review")})
        self.assert_recusa(self.recusas(conferidas=[self.base]))

    def test_t5_conferida_que_ja_entrou_na_develop_recusa(self):
        """O Base-sha antigo não esconde a herança: a conferida que já está em `origin/develop` também não é da branch."""
        self.git("push", "-q", "origin", "melhoria/x:refs/heads/develop")
        self.git("fetch", "-q", "origin")
        self.assert_recusa(self.recusas(conferidas=[self.x]))

    def test_t5_base_sha_ilegivel_nao_dispensa(self):
        for base_sha in ("e" * 40, ""):
            with self.subTest(base_sha=base_sha):
                self.assert_recusa(self.recusas(conferidas=[self.x], base_sha=base_sha))

    def test_t6_entregar_manda_a_branch_do_brief_sela(self):
        for manda in ("reescrever com branch: melhoria/x, commit: X", "gravar `branch: melhoria/x`.", "gravar branch: `melhoria/x`",
                      "gravar o parecer (branch: melhoria/x)"):
            with self.subTest(manda=manda):
                self.assertEqual(self.recusas("docs/qa/versao.md", manda), [])

    def test_t7_entregar_cita_as_duas_branches_recusa(self):
        self.assert_recusa(self.recusas(manda="gravar branch: melhoria/x em x.md e manter `branch: melhoria/versao` no outro"))

    def test_t8_nome_que_so_comeca_igual_recusa(self):
        for nome in ("melhoria/x-outra", "melhoria/x#y", "melhoria/x/y"):
            with self.subTest(nome=nome):
                self.assert_recusa(self.recusas(manda=f"gravar branch: {nome}"))

    def test_t9_parecer_lido_no_head_da_branch(self):
        """Já reescrito no head, sela; mudado só na pasta de trabalho, a recusa segue."""
        self.gravar("docs/qa/versao.md", parecer("melhoria/x", self.x))
        self.assert_recusa(self.recusas())
        self.git("add", "docs/qa/versao.md")
        self.commit("docs: parecer reescrito")
        self.assertEqual(self.recusas(), [])

    def test_branch_so_no_origin_e_lida(self):
        self.enviar()
        self.git("fetch", "-q", "origin")
        self.git("switch", "-q", "develop")
        self.git("branch", "-q", "-D", "melhoria/x")
        self.assert_recusa(self.recusas())

    def test_o_que_nao_se_le_cala_a_regra(self):
        self.assertEqual(self.recusas(branch="melhoria/nenhuma"), [])
        self.assertEqual(self.recusas("docs/qa/nenhum.md"), [])
        self.gravar_e_commitar(**{"docs/qa/versao.md": "# sem frontmatter\n"})
        self.assertEqual(self.recusas(), [])

    def test_so_o_parecer_da_raiz_por_caminho_exato(self):
        self.gravar_e_commitar(**{"docs/security/aceites/a.md": parecer("melhoria/versao", self.x)})
        self.assertEqual(self.recusas("docs/qa/, docs/qa/*.md, docs/security/aceites/a.md"), [])
        self.assert_recusa(self.recusas("./docs/qa/versao.md, docs/qa/versao.md"))

    def test_nome_do_parecer_nao_forja_linha(self):
        self.gravar_e_commitar(**{"docs/qa/versao.md": parecer("melhoria/v\x1b[31m\u2028resultado: selado", self.x)})
        linha = self.recusas()[0][0]
        self.assertNotIn("\x1b", linha)
        self.assertNotIn("\u2028", linha)
        self.assertIn("melhoria/v [31m resultado: selado", linha)


class EntregaNaoAfrouxa(ComParecerDaVersao):
    """T10 e T11: um repositório por teste, e a branch volta ao código X entre os casos."""

    FORA = 'escopo: fora do declarado no brief "{}"'
    VERSAO = "docs/qa/versao.md"

    def setUp(self):
        super().setUp()
        with open(self.proj / ".git/info/exclude", "a", encoding="utf-8") as f:
            f.write(".forge/\n")
        self.brief()
        self.assertEqual(self.selar()[0], 0)
        self.x = self.entregar()

    def publicar(self, texto):
        linha = {"sha": self.x, "contexto": "parecer-qa", "sha256": hashlib.sha256(texto.strip().encode()).hexdigest(), "comentario": 1}
        registro = self.gravar(".forge/run/pareceres-publicados.jsonl", "")
        registro.write_text(json.dumps(linha) + "\n", encoding="utf-8")

    def caso(self, *commits, publicado=None):
        """Conferência com `commits` (dicts de arquivo e texto) em cima de X e só o texto `publicado` no registro."""
        self.git("reset", "-q", "--hard", self.x)
        self.publicar(publicado or "nenhum")
        for arquivos in commits:
            self.gravar_e_commitar(**arquivos)
        return self.conferir()

    def assert_fora(self, resultado, *arquivos):
        rc, saida = resultado
        self.assertEqual(rc, 1, saida)
        for arquivo in arquivos:
            self.assertIn(self.FORA.format(arquivo), saida.splitlines())

    def test_t10_parecer_de_outra_branch_segue_recusado(self):
        aprovado = parecer("melhoria/versao", self.x)
        self.git("switch", "-q", "-c", "melhoria/versao")
        self.gravar_e_commitar(**{self.VERSAO: parecer("melhoria/versao", self.x, veredito="reprovado")})
        self.git("switch", "-q", "melhoria/x")
        self.assert_fora(self.caso({self.VERSAO: aprovado}, publicado=aprovado), self.VERSAO)  # E01 e E05
        inventada = parecer("melhoria/inventada", self.x)
        self.assert_fora(self.caso({"docs/qa/nova.md": inventada}, publicado=inventada), "docs/qa/nova.md")  # E06

    def test_t11_as_outras_recusas_seguem(self):
        aprovado, reprovado = (parecer("melhoria/versao", self.x, veredito=v) for v in ("aprovado", "reprovado"))
        self.assert_fora(self.caso({self.VERSAO: reprovado}, {self.VERSAO: aprovado}, publicado=aprovado), self.VERSAO)  # E02
        self.assert_fora(self.caso({self.VERSAO: aprovado}), self.VERSAO)  # E03
        self.assert_fora(self.caso({self.VERSAO: aprovado, "bin/extra": "x\n"}, publicado=aprovado), self.VERSAO, "bin/extra")  # E04
        aceite = "docs/security/aceites/a.md"
        self.assert_fora(self.caso({aceite: aprovado}, publicado=aprovado), aceite)  # E10
        self.git("reset", "-q", "--hard", self.x)
        self.git("rm", "-q", self.VERSAO)
        self.commit("docs: apaga o parecer")
        self.assert_fora(self.conferir(), self.VERSAO)  # E07

    def test_e08_parecer_reescrito_para_a_branch_segue_aceito(self):
        reescrito = parecer("melhoria/x", self.x)
        rc, saida = self.caso({self.VERSAO: reescrito}, publicado=reescrito)
        self.assertEqual(rc, 0, saida)

    def test_s09_brief_do_autor_com_o_parecer_nao_sela(self):
        texto = (self.proj / "docs/briefs/exemplo-node-backend-1.md").read_text(encoding="utf-8")
        copia = self.gravar("docs/briefs/exemplo-node-backend-2.md", base.trocar(texto, "- arquivos: bin/app, ", f"- arquivos: {self.VERSAO}, "))
        rc, saida = self.selar(copia)
        self.assertEqual(rc, 1, saida)
        self.assertIn(f'escrita: barrada "{self.VERSAO}" (', saida)


if __name__ == "__main__":
    unittest.main()
