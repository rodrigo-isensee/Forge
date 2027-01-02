"""ENTREGA-RECUSA-PARECER-DE-VOLTA (v052 E900.890 e E900.1574): `bin/forge_parecer_de_volta.py` decide, no selo do brief de portão, a
recusa do parecer de outra branch que a conferência da entrega recusaria depois, e o `brief selar` a chama.

`Selo`: a decisão, com as funções reais do `forge-check` e um repositório git temporário (T1 a T9 e os ramos de falha).
`SeloLigado`: a chamada, pelo `brief selar` de verdade.
`EntregaNaoAfrouxa`: o que a conferência da entrega recusa hoje segue recusado, e o parecer reescrito para a branch segue aceito."""
import hashlib
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_selo_e_entrega as base  # noqa: E402
from test_forge_check_entrega import GithubDeMentira  # noqa: E402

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
        self.assertIn(f"parecer: {arquivo} é parecer da branch {outra}, e a entrega da melhoria/x o recusa se ele seguir com essa `branch:`; ", linha)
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

    def test_so_procura_a_conferida_com_parecer_de_outra_branch(self):
        """Review do PR 2069, A2: a busca da entrega conferida custa de 9 a 12 processos do git, e sem parecer alheio não decide nada."""
        with mock.patch.object(volta, "conferida_cobre", return_value=False) as busca:
            self.assertEqual(self.recusas("docs/qa/x.md"), [])
            busca.assert_not_called()
            self.assert_recusa(self.recusas())
            busca.assert_called_once()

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

    def no_servidor(self, texto, de=None, branch="melhoria/x"):
        """A versão do parecer (None: apagado) só na `branch` do servidor, a partir de `de`; a local fica onde estava."""
        local = self.git("rev-parse", "HEAD")
        self.git("reset", "-q", "--hard", de or local)
        if texto is None:
            self.git("rm", "-q", "docs/qa/versao.md")
            self.commit("docs: apaga o parecer")
        else:
            self.gravar_e_commitar(**{"docs/qa/versao.md": texto})
        self.git("push", "-q", "-f", "origin", f"HEAD:refs/heads/{branch}")
        self.git("fetch", "-q", "origin")
        self.git("reset", "-q", "--hard", local)

    def test_local_atrasada_vale_o_parecer_do_servidor(self):
        """QA do PR 2069, A1: o parecer já reescrito no servidor sela com a local atrasada, e o que passou a ser alheio lá é recusado."""
        self.no_servidor(parecer("melhoria/x", self.x))
        self.assertEqual(self.recusas(), [])
        self.gravar_e_commitar(**{"docs/qa/versao.md": parecer("melhoria/x", self.x)})
        self.no_servidor(parecer("melhoria/versao", self.x))
        self.assert_recusa(self.recusas())

    def test_servidor_sem_a_branch_do_parecer_nao_dispensa(self):
        for texto in (None, "# sem frontmatter\n", parecer("melhoria/versao", self.x, veredito="reprovado")):
            with self.subTest(texto=texto):
                self.no_servidor(texto)
                self.assert_recusa(self.recusas())

    def test_divergentes_segue_recusando(self):
        """Nenhuma contém a outra: a reescrita do servidor não está na local, e o selo não escolhe por ela."""
        self.gravar_e_commitar(**{"bin/app": "x\ny\nlocal\n"})
        self.no_servidor(parecer("melhoria/x", self.x), de=self.x)
        self.assert_recusa(self.recusas())

    def test_local_adiante_vale_a_local(self):
        self.no_servidor(parecer("melhoria/versao", self.x, veredito="reprovado"))
        self.git("merge", "-q", "--ff-only", "origin/melhoria/x")
        self.gravar_e_commitar(**{"docs/qa/versao.md": parecer("melhoria/x", self.x)})
        self.assertEqual(self.recusas(), [])

    def test_reescrita_so_em_outra_branch_recusa(self):
        """O parecer com `branch: melhoria/x` que só existe no servidor de outra branch não dispensa."""
        self.enviar()
        self.no_servidor(parecer("melhoria/x", self.x), branch="melhoria/alheia")
        self.assert_recusa(self.recusas())

    def test_o_que_nao_se_le_cala_a_regra(self):
        self.assertEqual(self.recusas(branch="melhoria/nenhuma"), [])
        self.assertEqual(self.recusas("docs/qa/nenhum.md"), [])
        self.gravar_e_commitar(**{"docs/qa/versao.md": "# sem frontmatter\n"})
        self.assertEqual(self.recusas(), [])

    def test_so_o_parecer_da_raiz_por_caminho_exato(self):
        self.gravar_e_commitar(**{nome: parecer("melhoria/versao", self.x) for nome in ("docs/security/aceites/a.md", "docs/qa/bugs/a.md")})
        self.assertEqual(self.recusas("docs/qa/, docs/qa/*.md, docs/security/aceites/a.md, docs/qa/bugs/a.md"), [])
        self.assert_recusa(self.recusas("./docs/qa/versao.md, docs/qa/versao.md"))

    def test_o_modelo_nao_e_parecer(self):
        """A lista única (`e_parecer`) deixa o `_modelo.md` de fora, mesmo com `branch:` no frontmatter."""
        self.gravar_e_commitar(**{"docs/security/_modelo.md": parecer("<branch>", self.x)})
        self.assertEqual(self.recusas("docs/security/_modelo.md", etapa="seguranca"), [])

    def test_nome_do_parecer_nao_forja_linha(self):
        self.gravar_e_commitar(**{"docs/qa/versao.md": parecer("melhoria/v\x1b[31m\u2028resultado: selado", self.x)})
        linha = self.recusas()[0][0]
        self.assertNotIn("\x1b", linha)
        self.assertNotIn("\u2028", linha)
        self.assertIn("melhoria/v [31m resultado: selado", linha)


class EntregaNaoAfrouxa(GithubDeMentira, ComParecerDaVersao):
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
        self.ligar_github()

    def publicar(self, texto):
        self.status("parecer-qa", texto, self.x)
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


class SeloLigado(ComParecerDaVersao):
    """E900.1574: o `brief selar` de verdade, no brief de review que declara os pareceres em `arquivos`."""

    def setUp(self):
        super().setUp()
        self.x = self.gravar_e_commitar(**{"bin/app": "x\ny\n"})
        self.git("push", "-q", "origin", "melhoria/x")
        self.git("fetch", "-q", "origin")

    def selar_review(self, arquivos, manda="revalidar os pareceres (E1.2)", cabecalho=""):
        rc, saida = self.rodar("brief", "gerar", "--pedido", "exemplo", "--destino", "forge:tech-lead", "--branch", "melhoria/x",
                               "--etapa", "review", "--gravar")
        self.assertEqual(rc, 0, saida)
        arq = self.proj / "docs/briefs/exemplo-tech-lead-1.md"
        texto = arq.read_text(encoding="utf-8").split("\n", 1)[1]  # sem o comentário do gerador
        texto = base.trocar(texto, "\n## Entregar\n", f"{cabecalho}\n## Objetivo\nRevisar X (E1).\n\n## Entregar\n")
        texto = base.trocar(texto, "- PREENCHER: o que esta etapa entrega, cada item citando o ID do pedido\n",
                            f"- {manda}\n- arquivos: {arquivos}\n")
        corte, relatorio = texto.index("## Marca de corte"), texto.index("## Relatório")
        arq.write_text(texto[:corte] + "## Pronto quando\n- PQ-1 (cmd): `git rev-parse HEAD` · espera: rc=0\n\n" + texto[relatorio:],
                       encoding="utf-8")
        return self.selar(arq)

    def test_parecer_de_outra_branch_nao_sela(self):
        rc, saida = self.selar_review("docs/reviews/x.md, docs/reviews/versao.md")
        self.assertEqual(rc, 1, saida)
        self.assertIn("parecer: docs/reviews/versao.md é parecer da branch melhoria/versao, e a entrega da melhoria/x o recusa se ele seguir "
                      "com essa `branch:`; ", saida)
        self.assertIn("resultado: reprovado (sem selo)", saida)
        self.assertNotIn("brief selado docs/briefs/exemplo-tech-lead-1.md", self.pedido())

    def test_o_proprio_sela(self):
        rc, saida = self.selar_review("docs/reviews/x.md")
        self.assertEqual(rc, 0, saida)

    def test_reescrito_para_a_branch_sela(self):
        rc, saida = self.selar_review("docs/reviews/versao.md", "reescrever o parecer com `branch: melhoria/x` (E1.2)")
        self.assertEqual(rc, 0, saida)

    def test_conferida_no_historico_sela(self):
        """O `## Histórico` chega à regra: com a entrega conferida, o mesmo brief que seria recusado sela."""
        self.gravar("docs/pedidos/exemplo.md", self.pedido() + f"- 2026-01-01 09:30: entrega conferida {self.x}\n")
        rc, saida = self.selar_review("docs/reviews/x.md, docs/reviews/versao.md")
        self.assertEqual(rc, 0, saida)

    def test_repositorio_invalido_reprova_sem_quebrar(self):
        """Sem repositório de código lido, a regra se cala, e o selo reprova pelo motivo dele."""
        rc, saida = self.selar_review("docs/reviews/versao.md", cabecalho=f"Repositório: {self.tmp}/nao-existe\n")
        self.assertEqual(rc, 1, saida)
        self.assertIn("resultado: reprovado (sem selo)", saida)
        self.assertNotIn("Traceback", saida)
        self.assertNotIn("é parecer da branch", saida)

    def test_controle_no_caminho_nao_derruba_a_conferencia_avulsa(self):
        """Segurança do PR 2069, A1: o caractere nulo num caminho do `arquivos:` saía como erro cru, sem as outras recusas."""
        rc, saida = self.selar_review("docs/reviews/x.md, docs/reviews/versao.md")
        self.assertEqual(rc, 1, saida)
        arq = self.proj / "docs/briefs/exemplo-tech-lead-1.md"
        for controle in ("\x00", "\x1b"):
            with self.subTest(controle=controle):
                texto = arq.read_text(encoding="utf-8")
                arq.write_text(base.trocar(texto, "docs/reviews/x.md,", f"docs/reviews/x{controle}.md,"), encoding="utf-8")
                rc, saida = self.rodar("brief", "docs/briefs/exemplo-tech-lead-1.md", "--pedido", "exemplo")
                arq.write_text(texto, encoding="utf-8")
                self.assertEqual(rc, 1, saida)
                self.assertNotIn("Traceback", saida)
                self.assertIn("parecer: docs/reviews/x .md tem caractere de controle no nome; Corrigir: ", saida)
                self.assertIn("parecer: docs/reviews/versao.md é parecer da branch melhoria/versao, ", saida)


if __name__ == "__main__":
    unittest.main()
