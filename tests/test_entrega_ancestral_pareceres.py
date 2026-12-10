"""ENTREGA-REVALIDACAO-HEAD-DE-PARECER (v049, E1.568): o código do autor no commit X e, depois de X, só commits de parecer dos portões.

Caso real dos PRs 1252 a 1255: o portão grava o parecer sobre X (`commit: X`, o `Revisar-sha:` do brief selado dele) em commits só de
parecer, sem registro de autoria (o Forge não tem `.forge/run/autoria.jsonl`) e com uma linha `parecer conferido` no pedido (o M2 ativo).
1. `entrega --etapa codigo`: os pareceres ancorados sobre X são anexo do portão, e a conferida do head grava; commit que mexe em código
   depois de X, commit misto ou parecer tocado pelo autor até X seguem fora.
2. `entrega` de portão: o intervalo começa no `Revisar-sha:` X do brief quando, depois dele, só há pareceres; com código depois de X, o
   intervalo segue o do Base-sha."""
import os
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_selo_e_entrega as base  # noqa: E402

OUTRO_CONFERIDO = "f" * 40  # um `parecer conferido` de outra branch: com ele, o M2 vale (o caso do v049)
ANEXO_REVIEW = 'escopo: ok (anexo do portão: parecer de tech-lead da própria branch) "docs/reviews/x.md"'
FORA_REVIEW = 'escopo: fora (parecer não conferido ou superado) "docs/reviews/x.md"'


class PareceresDepoisDoCodigo(base.Conferencia):
    """Brief de codigo selado, o código do autor em X e os briefs dos portões selados com `Revisar-sha: X`."""

    def setUp(self):
        super().setUp()
        self.brief()
        self.assertEqual(self.selar()[0], 0)
        self.x = self.entregar()
        self.n = 10
        self.gravar("docs/pedidos/exemplo.md", self.pedido() + f"- 2026-01-01 09:10: parecer conferido {OUTRO_CONFERIDO}\n")

    def rodar(self, *args):
        """Subprocesso com o Python isolado (`-I`) e o ambiente limpo do `Repositorio`."""
        r = subprocess.run([sys.executable, "-I", str(base.FORGE_CHECK), "--raiz", str(self.proj), *map(str, args)],
                           capture_output=True, text=True, env=self.env, timeout=300)
        return r.returncode, r.stdout + r.stderr

    def portao(self, papel, etapa, arquivos, revisar=None):
        """O brief do portão (cópia do brief 1) com `Revisar-sha:` (padrão X), selado pela linha do Histórico."""
        self.n += 1
        texto = (self.proj / "docs/briefs/exemplo-node-backend-1.md").read_text(encoding="utf-8")
        for de, para in {"Etapa: codigo": f"Revisar-sha: {revisar or self.x}\nEtapa: {etapa}",
                         "Agente destino: forge:node-backend": f"Agente destino: forge:{papel}",
                         "- arquivos: bin/app, docs/notas/": f"- arquivos: {arquivos}"}.items():
            self.assertIn(de, texto)
            texto = texto.replace(de, para)
        nome = f"exemplo-portao-{self.n}.md"
        arq = self.gravar(f"docs/briefs/{nome}", texto)
        sha = base.hashlib.sha256(arq.read_bytes()).hexdigest()
        self.gravar("docs/pedidos/exemplo.md", self.pedido() + f"- 2026-01-01 09:30: brief selado docs/briefs/{nome} {sha}\n")

    def parecer(self, tipo="review", pasta="docs/reviews", commit=None, extra=(), veredito="aprovado"):
        rel = f"{pasta}/x.md"
        self.gravar(rel, f"---\ntipo: {tipo}\ncontrato: 1\npedido: exemplo\nbranch: melhoria/x\ncommit: {commit or self.x}\n"
                         f"parecer: {veredito}\n---\n# parecer\n")
        self.git("add", rel, *extra)
        return self.commit(f"docs({tipo}): parecer")

    def codigo_depois(self):
        self.gravar("bin/app", "x\ny\nz\n")
        self.git("add", "bin/app")
        return self.commit("fix: depois do parecer")

    def conferir_e_gravar(self):
        self.enviar()
        return self.rodar("entrega", "--pedido", "exemplo", "--branch", "melhoria/x", "--etapa", "codigo")


class EntregaDoCodigo(PareceresDepoisDoCodigo):
    """1. A entrega do código com os pareceres dos portões em cima."""

    def setUp(self):
        super().setUp()
        self.portao("tech-lead", "review", "docs/reviews/x.md")

    def test_so_pareceres_depois_de_x_grava_a_conferida(self):
        head = self.parecer()
        rc, saida = self.conferir_e_gravar()
        self.assertEqual(rc, 0, saida)
        self.assertIn(ANEXO_REVIEW, saida)
        self.assertNotIn("parecer não conferido", saida)
        self.assertIn(f"entrega conferida {head}", self.pedido())

    def test_dois_portoes_em_commits_separados(self):
        self.portao("security-engineer", "seguranca", "docs/security/x.md")
        self.parecer()
        self.parecer("revisao-seguranca", "docs/security")
        rc, saida = self.conferir()
        self.assertEqual(rc, 0, saida)
        self.assertIn('escopo: ok (anexo do portão: parecer de seguranca da própria branch) "docs/security/x.md"', saida)

    def test_volta_depois_dos_pareceres_mantem_o_anexo(self):
        """E1.632 caso 2 (PRs 1252 e 1219): o portão grava o parecer sobre X e o autor sobe a volta em cima; o parecer segue anexo do
        portão na entrega de código (na develop saía `parecer não conferido ou superado`)."""
        self.parecer()
        self.codigo_depois()
        rc, saida = self.conferir()
        self.assertEqual(rc, 0, saida)
        self.assertIn(ANEXO_REVIEW, saida)
        self.assertNotIn("parecer não conferido", saida)

    def test_commit_misto_de_parecer_e_codigo_segue_fora(self):
        self.gravar("bin/app", "x\ny\nmisto\n")
        self.parecer(extra=("bin/app",))
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn(FORA_REVIEW, saida)

    def test_parecer_em_subpasta_depois_de_x_segue_fora(self):
        """Só a raiz da pasta de parecer: um arquivo em `docs/reviews/sub/` depois de X não é commit de parecer."""
        self.gravar("docs/reviews/sub/n.md", "n\n")
        self.parecer(extra=("docs/reviews/sub/n.md",))
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn(FORA_REVIEW, saida)

    def test_parecer_tocado_pelo_autor_ate_x_segue_fora(self):
        """O autor gravou o arquivo do parecer no código (até X); o portão o reescreve depois: segue fora."""
        self.gravar("docs/reviews/x.md", "rascunho do autor\n")
        self.git("add", "docs/reviews/x.md")
        self.x = self.commit("feat: com o parecer")
        self.portao("tech-lead", "review", "docs/reviews/x.md")
        self.parecer()
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn(FORA_REVIEW, saida)

    def test_parecer_sobre_commit_fora_da_branch_segue_fora(self):
        """O `commit:` (selado) é um filho de X que não está na branch: depois dele, no `head`, só há o parecer, mas ele não é ancestral."""
        self.git("switch", "-q", "-c", "lado")
        self.gravar("bin/app", "x\ny\nlado\n")
        self.git("add", "bin/app")
        fora = self.commit("feat: lado")
        self.git("switch", "-q", "melhoria/x")
        self.portao("tech-lead", "review", "docs/reviews/x.md", revisar=fora)
        self.parecer(commit=fora)
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn(FORA_REVIEW, saida)

    def test_parecer_sem_brief_selado_do_portao_segue_fora(self):
        """O parecer de segurança sobre X sem brief selado do portão de segurança não é ancorado: segue no M2."""
        self.parecer("revisao-seguranca", "docs/security")
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn('escopo: fora (parecer não conferido ou superado) "docs/security/x.md"', saida)

    def test_brief_de_codigo_com_revisar_sha_nao_encurta_o_intervalo(self):
        """A etapa codigo confere o código inteiro: um `Revisar-sha:` no brief de codigo não vira o Desde."""
        self.selar_copia("exemplo-node-backend-2.md", {"Etapa: codigo": f"Revisar-sha: {self.x}\nEtapa: codigo"}, selar=False)
        head = self.parecer()
        rc, saida = self.conferir()
        self.assertEqual(rc, 0, saida)
        self.assertIn(f"intervalo: {self.base}..{head}", saida)

    def test_parecer_do_papel_autor_da_volta_segue_fora(self):
        """Segurança A1 (S1), a guarda do E50.6 (A4): com um brief de codigo de forge:tech-lead na branch, o parecer de review sobre X,
        em commit só de parecer e ancorado no `Revisar-sha:` X, pode ser da instância autora: sem ser o trazido, segue no M2."""
        self.selar_copia("exemplo-tech-lead-2.md", {"Agente destino: forge:node-backend": "Agente destino: forge:tech-lead"}, selar=False)
        self.parecer()
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn(FORA_REVIEW, saida)

    def test_parecer_sobre_commit_que_nao_e_x_segue_fora(self):
        """O `commit:` do parecer é o Base-sha (selado), não o código: o parecer não revisou X."""
        self.portao("tech-lead", "review", "docs/reviews/x.md", revisar=self.base)
        self.parecer(commit=self.base)
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn(FORA_REVIEW, saida)


class EntregaDoPortao(PareceresDepoisDoCodigo):
    """2. A entrega de portão conta o intervalo a partir do `Revisar-sha:` X."""

    def test_review_conta_de_x(self):
        self.portao("tech-lead", "review", "docs/reviews/x.md")
        head = self.parecer()
        rc, saida = self.conferir("review")
        self.assertEqual(rc, 0, saida)
        self.assertIn(f"intervalo: {self.x}..{head}", saida)
        self.assertNotIn('"bin/app"', saida)

    def test_qa_com_o_review_em_cima_conta_de_x(self):
        self.portao("tech-lead", "review", "docs/reviews/x.md")
        self.portao("qa-engineer", "qa", "docs/qa/x.md")
        self.parecer()
        head = self.parecer("qa", "docs/qa")
        rc, saida = self.conferir("qa")
        self.assertEqual(rc, 0, saida)
        self.assertIn(f"intervalo: {self.x}..{head}", saida)
        self.assertIn(ANEXO_REVIEW, saida)

    def test_portao_sem_parecer_no_head_conta_do_base_sha(self):
        """O head ainda é X (nenhum commit de parecer): o intervalo segue o do Base-sha e o código fica fora do declarado do portão."""
        self.portao("tech-lead", "review", "docs/reviews/x.md")
        rc, saida = self.conferir("review")
        self.assertEqual(rc, 1, saida)
        self.assertIn(f"intervalo: {self.base}..{self.x}", saida)
        self.assertIn('escopo: fora do declarado no brief "bin/app"', saida)

    def test_codigo_depois_de_x_segue_no_escopo_do_portao(self):
        """E1.632, ataque 3: o intervalo do portão começa em X, mas o código do autor depois de X segue fora do declarado do portão, e a
        conferida do head não grava (o portão não encobre a volta)."""
        self.portao("tech-lead", "review", "docs/reviews/x.md")
        self.parecer()
        head = self.codigo_depois()
        self.enviar()
        rc, saida = self.rodar("entrega", "--pedido", "exemplo", "--branch", "melhoria/x", "--etapa", "review")
        self.assertEqual(rc, 1, saida)
        self.assertIn(f"intervalo: {self.x}..{head}", saida)
        self.assertIn('escopo: fora do declarado no brief "bin/app"', saida)
        self.assertNotIn(f"entrega conferida {head}", self.pedido())

    def test_codigo_depois_de_x_conta_do_base_sha(self):
        """E1.632: com o `Revisar-sha:` X fora da história do head, o código depois do parecer conta do Base-sha (o X da branch conta de X:
        `test_codigo_depois_de_x_segue_no_escopo_do_portao`)."""
        self.git("switch", "-q", "-c", "lado")
        self.gravar("bin/app", "x\ny\nlado\n")
        self.git("add", "bin/app")
        fora = self.commit("feat: lado")
        self.git("switch", "-q", "melhoria/x")
        self.portao("tech-lead", "review", "docs/reviews/x.md", revisar=fora)
        self.parecer(commit=fora)
        head = self.codigo_depois()
        rc, saida = self.conferir("review")
        self.assertEqual(rc, 1, saida)
        self.assertIn(f"intervalo: {self.base}..{head}", saida)
        self.assertIn('escopo: fora do declarado no brief "bin/app"', saida)

    def test_revalidacao_com_revisar_sha_antigo_conta_da_conferida(self):
        """O brief de revalidação reaproveita o `Revisar-sha:` X antigo e a volta Y já tem a conferida: o intervalo é o da conferida,
        nunca o de X, que traria a volta do autor ao escopo do portão."""
        self.portao("tech-lead", "review", "docs/reviews/x.md")
        self.parecer(veredito="reprovado")
        y = self.codigo_depois()
        self.gravar("docs/pedidos/exemplo.md", self.pedido() + f"- 2026-01-01 10:00: entrega conferida {y}\n")
        self.portao("tech-lead", "review", "docs/reviews/y.md")
        self.gravar("docs/reviews/y.md", f"---\ntipo: review\ncontrato: 1\npedido: exemplo\nbranch: melhoria/x\ncommit: {self.x}\n"
                                         "parecer: aprovado\n---\n# revalidação\n")
        self.git("add", "docs/reviews/y.md")
        head = self.commit("docs(review): revalidação")
        rc, saida = self.conferir("review")
        self.assertEqual(rc, 0, saida)
        self.assertIn(f"intervalo: {y}..{head}", saida)
        self.assertNotIn('"bin/app"', saida)

    def test_revisar_sha_fora_da_branch_nao_vira_desde(self):
        """O `Revisar-sha:` selado é um commit fora da branch: o intervalo segue o do Base-sha, sem `--desde` recusado."""
        self.git("switch", "-q", "-c", "lado")
        self.gravar("bin/app", "x\ny\nlado\n")
        self.git("add", "bin/app")
        fora = self.commit("feat: lado")
        self.git("switch", "-q", "melhoria/x")
        self.portao("tech-lead", "review", "docs/reviews/x.md", revisar=fora)
        head = self.parecer(commit=fora)
        rc, saida = self.conferir("review")
        self.assertIn(f"intervalo: {self.base}..{head}", saida)
        self.assertNotIn("--desde sem conferência anterior", saida)

    def test_ameacas_do_portao_depois_de_x_conta_de_x(self):
        """E1.632 caso 1 (PRs 1252, 1253 e 1219): o portão grava o parecer e o modelo de ameaças (subpasta, no `arquivos:` dele) depois de
        X; o código do autor até X não é escopo do portão (na develop o intervalo voltava ao Base-sha e acusava `bin/app`)."""
        self.portao("security-engineer", "seguranca", "docs/security/x.md, docs/security/ameacas/")
        self.gravar("docs/security/ameacas/m.md", "ameaça\n")
        head = self.parecer("revisao-seguranca", "docs/security", extra=("docs/security/ameacas/m.md",))
        rc, saida = self.conferir("seguranca")
        self.assertEqual(rc, 0, saida)
        self.assertIn(f"intervalo: {self.x}..{head}", saida)
        self.assertNotIn('"bin/app"', saida)


class SoPareceresDepois(PareceresDepoisDoCodigo):
    """E1.696 (MUTANTE-GUARDAS-1267-SEM-SPEC): as duas guardas de `so_pareceres_depois`, chamada direto, cada uma no ramo de falha."""

    def test_x_fora_da_historia_do_head_nao_vale(self):
        """`x` filho de X fora da branch: em `x..head` só há o parecer, mas `x` não é ancestral do head."""
        self.git("switch", "-q", "-c", "lado")
        self.gravar("bin/app", "x\ny\nlado\n")
        self.git("add", "bin/app")
        fora = self.commit("feat: lado")
        self.git("switch", "-q", "melhoria/x")
        head = self.parecer()
        self.assertTrue(base.fc.so_pareceres_depois(str(self.proj), self.x, head))  # controle: o X da branch vale
        self.assertFalse(base.fc.so_pareceres_depois(str(self.proj), fora, head))

    def test_sem_commit_depois_de_x_nao_vale(self):
        """`x..head` vazio (o head é o próprio X): não há commit de parecer depois dele."""
        head = self.parecer()
        self.assertTrue(base.fc.so_pareceres_depois(str(self.proj), self.x, head))  # controle: com o parecer depois de X vale
        self.assertFalse(base.fc.so_pareceres_depois(str(self.proj), self.x, self.x))


FORA_SEGURANCA = 'escopo: fora (parecer não conferido ou superado) "docs/security/x.md"'


class VoltaDepoisDoPortao(PareceresDepoisDoCodigo):
    """E1.632: a volta do autor em cima do parecer do portão (segurança, papel que não é autor da volta)."""

    def setUp(self):
        super().setUp()
        self.portao("security-engineer", "seguranca", "docs/security/x.md")

    def test_segunda_rodada_mantem_o_anexo(self):
        """Caso 2 (PR 1252): o parecer da rodada anterior (sobre X0) e o da nova (sobre X), cada um em commit só da pasta, e a volta em cima."""
        self.parecer("revisao-seguranca", "docs/security")
        self.gravar("bin/app", "x\ny\nvolta\n")
        self.git("add", "bin/app")
        self.x = self.commit("fix: volta 1")
        self.portao("security-engineer", "seguranca", "docs/security/x.md")
        self.parecer("revisao-seguranca", "docs/security")
        self.codigo_depois()
        rc, saida = self.conferir()
        self.assertEqual(rc, 0, saida)
        self.assertIn('escopo: ok (anexo do portão: parecer de seguranca da própria branch) "docs/security/x.md"', saida)

    def test_ataque_reprovado_trocado_pelo_autor_depois_da_volta(self):
        """Ataque 1: o portão reprova, o autor sobe a volta e depois troca o veredito num commit só de parecer: segue fora."""
        self.parecer("revisao-seguranca", "docs/security", veredito="reprovado")
        self.codigo_depois()
        self.parecer("revisao-seguranca", "docs/security")
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn(FORA_SEGURANCA, saida)

    def test_ataque_reprovado_apagado_pelo_autor_na_volta(self):
        """Ataque 1: o autor apaga o parecer reprovado do portão junto da volta: o reprovado escondido reprova."""
        self.parecer("revisao-seguranca", "docs/security", veredito="reprovado")
        self.git("rm", "-q", "docs/security/x.md")
        self.codigo_depois()
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn("escopo: fora (parecer reprovado de seguranca escondido", saida)

    def test_ataque_parecer_sem_brief_selado_do_papel(self):
        """Ataque 2: o parecer de review sobre X, sem brief selado do portão de review (só o de segurança), com a volta em cima: não é
        ancorado e segue fora."""
        self.parecer("review", "docs/reviews")
        self.codigo_depois()
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn(FORA_REVIEW, saida)

    def test_ataque_parecer_do_papel_autor_com_a_volta(self):
        """Ataque 2 (a guarda do E50.6 e do E1.568 A1): com brief de codigo de forge:security-engineer na branch, o parecer de segurança
        ancorado em X com a volta em cima pode ser da instância autora: sem ser o trazido, segue fora."""
        self.selar_copia("exemplo-security-2.md", {"Agente destino: forge:node-backend": "Agente destino: forge:security-engineer"},
                         selar=False)
        self.parecer("revisao-seguranca", "docs/security")
        self.codigo_depois()
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn(FORA_SEGURANCA, saida)

    def test_ataque_codigo_disfarcado_no_commit_do_parecer(self):
        """Ataque 3: o commit do parecer leva código junto, e a volta vem depois: o parecer não é da leva só de parecer e segue fora."""
        self.gravar("bin/app", "x\ny\nmisto\n")
        self.parecer("revisao-seguranca", "docs/security", extra=("bin/app",))
        self.codigo_depois()
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn(FORA_SEGURANCA, saida)

    def test_ataque_parecer_gravado_pelo_autor_antes_de_x_junto_do_codigo(self):
        """Ataque 3: o autor grava o arquivo do parecer num commit com código antes de X; o portão o reescreve: segue fora."""
        self.gravar("docs/security/x.md", "rascunho do autor\n")
        self.gravar("bin/app", "x\ny\nantes\n")
        self.git("add", "docs/security/x.md", "bin/app")
        self.commit("feat: com o parecer")
        self.gravar("bin/app", "x\ny\nantes\nx\n")
        self.git("add", "bin/app")
        self.x = self.commit("feat: x")
        self.portao("security-engineer", "seguranca", "docs/security/x.md")
        self.parecer("revisao-seguranca", "docs/security")
        self.codigo_depois()
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn(FORA_SEGURANCA, saida)


if __name__ == "__main__":
    unittest.main()
