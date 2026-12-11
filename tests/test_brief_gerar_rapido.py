"""v049 E1.1557, testes antes do código do P1 e do P3 do BRIEF-GERAR-LENTO (item 1 da 0.49.7; sonda E1.1496, ataques E1.1537).

Obrigações (o que precisa quebrar para cada teste falhar):
- P1 (T-P1): com `--branch`, `estado_da_branch` chama `pr_da_cli(..., conferir=False)`: a conferência da entrega que ele descarta
  não se calcula; as linhas `estado:` e a recusa de PR mesclado ficam as de hoje. Quebra se a chamada ficar com a conferência ligada.
- A1, A2 (T-A1, T-A2): `pareceres_da_etapa` e `portao_na_branch` seguem com a conferência ligada: a entrega que não confere ainda
  recusa (etapa `pr`) ou cala o aviso de "em dia" (portão). Quebra se o `conferir=False` for estendido a elas. Verdes na base.
- P3 (T-P3, A7): o `gerar` de uma etapa só lê as branches dos briefs que cobrem a etapa do `--cobre`; o descarte compara o `Cobre`
  por igualdade exata (E1.15 não é E1.150, nem prefixo, nem a lista `E1.15,E1.16`). Quebra se as outras branches forem lidas ou se
  o casamento afrouxar.
- T-K166, T-SELO: a etapa conferida na branch certa continua recusada; a conferida só na branch errada não vale; `etapas_conferidas`
  sem filtro (o `proximo` e o selo) devolve todas as etapas, como hoje. Verdes na base.

Sem rede nem `gh`: `pr_da_branch` e `pr_da_cli` entram como espiões; o git é um repositório temporário."""
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_pre_envio_brief import fc  # noqa: E402  (o bin/forge-check carregado como módulo, como em test_forge.py)

AMBIENTE_GIT = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
LINHA_PARECER = "docs/qa/p.md: commit: o parecer revisou aaaaaaa e o head é bbbbbbb (R-QA)"
LINHA_ENTREGA = "entrega: o diff toca fora do escopo declarado do brief (R-ENTREGA)"
SHA_FALSO = "f" * 64


def git(pasta, *args):
    r = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *args], cwd=pasta,
                       env=AMBIENTE_GIT, capture_output=True, text=True)
    assert r.returncode == 0, (args, r.stderr)
    return r.stdout.strip()


def repositorio(prefixo):
    pasta = Path(tempfile.mkdtemp(prefix=prefixo)).resolve()
    git(pasta, "init", "-q", "-b", "develop")
    git(pasta, "commit", "-q", "--allow-empty", "-m", "base")
    git(pasta, "update-ref", "refs/remotes/origin/develop", "HEAD")
    return pasta


def branch_com_commit(pasta, nome):
    """Cria `nome` a partir da develop com um commit próprio (arquivo próprio) e devolve o sha dele; volta à develop."""
    git(pasta, "switch", "-q", "--no-track", "-c", nome, "develop")
    (pasta / f"{nome.replace('/', '-')}.txt").write_text(nome, encoding="utf-8")
    git(pasta, "add", ".")
    git(pasta, "commit", "-q", "-m", f"commit de {nome}")
    sha = git(pasta, "rev-parse", "HEAD")
    git(pasta, "switch", "-q", "develop")
    return sha


class ComRepositorio(unittest.TestCase):
    def setUp(self):
        self.tmp = repositorio("forge-gerar-rapido-")
        self.addCleanup(shutil.rmtree, self.tmp, True)


class EstadoDaBranch(ComRepositorio):
    """T-P1: `estado_da_branch` não calcula a conferência da entrega; o que ele diz continua igual."""

    def setUp(self):
        super().setUp()
        self.sha = branch_com_commit(self.tmp, "melhoria/x")
        self.chamadas = []

    def espiao(self, raiz, pedido, **kw):
        """Como o `pr_da_cli`: os pareceres sempre; a conferência da entrega só com `conferir` ligado (o padrão)."""
        self.chamadas.append(kw)
        return [LINHA_PARECER] + ([LINHA_ENTREGA] if kw.get("conferir", True) else [])

    def estado(self, pr, etapa="codigo", pareceres=True):
        with mock.patch.object(fc, "pr_da_branch", return_value=(pr, None)), mock.patch.object(fc, "worktree_da_branch", return_value=None), \
                mock.patch.object(fc, "pr_da_cli", side_effect=self.espiao if pareceres else lambda *a, **k: []):
            return fc.estado_da_branch(self.tmp, "p", "melhoria/x", "develop", etapa)

    def test_a_conferencia_da_entrega_nao_e_calculada(self):  # quebra: conferir fica ligado (o padrão do pr_da_cli)
        self.estado({"number": 12, "state": "OPEN", "head": "a" * 40})
        self.assertEqual(len(self.chamadas), 1, self.chamadas)
        self.assertIs(self.chamadas[0].get("conferir", True), False, self.chamadas)

    def test_linhas_de_estado_com_pr_aberto_e_parecer_desatualizado(self):  # quebra: a linha do PR, da base ou do parecer muda
        linhas, recusas = self.estado({"number": 12, "state": "OPEN", "head": "a" * 40})
        self.assertEqual(recusas, [])
        self.assertEqual(linhas, ["estado: PR #12 OPEN head aaaaaaa",
                                  "estado: origin/develop 0 commits à frente do Base-sha",
                                  "estado: parecer qa desatualizado (o parecer revisou aaaaaaa e o head é bbbbbbb)"])

    def test_linhas_sem_pr_e_sem_parecer_desatualizado(self):  # quebra: o `nenhum PR` ou o filtro das linhas do parecer
        self.assertEqual(self.estado({}, pareceres=False), (["estado: nenhum PR para melhoria/x",
                                                             "estado: origin/develop 0 commits à frente do Base-sha"], []))
        self.assertEqual(self.estado(None, pareceres=False)[0][0], "estado: PR de melhoria/x não verificável (None)")

    def test_pr_mesclado_recusa_so_fora_da_etapa_de_merge(self):  # quebra: a recusa (P5, E3.49) some, muda ou vale no merge
        pr = {"number": 7, "state": "MERGED", "head": "c" * 40}
        linhas, recusas = self.estado(pr, etapa="codigo")
        self.assertEqual(linhas[0], "estado: PR #7 MERGED head ccccccc")
        self.assertEqual(recusas, ["brief gerar: recusado: o PR #7 já foi mesclado; a etapa codigo não cabe mais nesta branch: continue em "
                                   "branch nova a partir da integração (`git switch --no-track -c <branch nova> origin/develop`) e gere o "
                                   "brief com `--branch <branch nova>`; não recrie melhoria/x (P5, E3.49)"])
        for etapa in fc.ETAPAS_DE_MERGE:
            with self.subTest(etapa):
                self.assertEqual(self.estado(pr, etapa=etapa)[1], [])

    def test_o_brief_gerado_imprime_as_mesmas_linhas_e_chama_sem_conferir(self):  # quebra: o texto do brief ou o conferir do caminho do gerar
        pedido = ("---\nid: p\n---\n# P\n\n## Escopo\n- E1. X · `confirmado`\n\n## Etapas\n- E1.1 (dev-exemplo): o recurso X.\n"
                  '\n## Decisões do usuário (registro literal)\nDECISÃO DO DONO (2026-01-01): "A".\n')
        (self.tmp / "docs" / "pedidos").mkdir(parents=True)
        (self.tmp / "docs" / "pedidos" / "p.md").write_text(pedido, encoding="utf-8")
        erro = io.StringIO()
        with mock.patch.object(fc, "e_o_forge", return_value=True), mock.patch.object(fc, "pr_da_branch", return_value=({"number": 12, "state": "OPEN", "head": "a" * 40}, None)), \
                mock.patch.object(fc, "worktree_da_branch", return_value=None), mock.patch.object(fc, "pr_da_cli", side_effect=self.espiao), \
                mock.patch.object(fc, "portao_na_branch", return_value=(None, None)), redirect_stderr(erro):
            saida, rc, _ = fc.montar_brief(self.tmp, "p", "forge:dev-exemplo", "melhoria/x", "develop", etapa="codigo", cobre="E1.1")
        self.assertEqual(rc, 0)
        self.assertEqual([l for l in erro.getvalue().splitlines() if l.startswith("estado:")],
                         ["estado: PR #12 OPEN head aaaaaaa", "estado: origin/develop 0 commits à frente do Base-sha",
                          "estado: parecer qa desatualizado (o parecer revisou aaaaaaa e o head é bbbbbbb)"])
        self.assertIn("Branch: melhoria/x   Base: develop   Base-sha: ", saida)
        self.assertNotIn("estado:", saida)
        self.assertTrue(self.chamadas and all(c.get("conferir", True) is False for c in self.chamadas), self.chamadas)


class ConferenciaSegueLigada(ComRepositorio):
    """T-A1, T-A2: `pareceres_da_etapa` e `portao_na_branch` seguem conferindo a entrega (guarda de regressão, verde na base)."""

    def setUp(self):
        super().setUp()
        branch_com_commit(self.tmp, "melhoria/x")
        self.chamadas = []

    def espiao(self, raiz, pedido, **kw):
        self.chamadas.append(kw)
        return [LINHA_PARECER, LINHA_ENTREGA] if kw.get("conferir", True) else [LINHA_PARECER]

    def test_pareceres_da_etapa_confere_a_entrega_no_pr_e_no_merge(self):  # quebra: conferir=False estendido (A1)
        for etapa in ("pr",) + fc.ETAPAS_DE_MERGE:
            with self.subTest(etapa), mock.patch.object(fc, "pr_da_cli", side_effect=self.espiao):
                self.chamadas.clear()
                linhas = fc.pareceres_da_etapa(self.tmp, "p", etapa, "melhoria/x", "develop")
                self.assertEqual(linhas, [LINHA_PARECER, LINHA_ENTREGA])
                self.assertTrue(all(c.get("conferir", True) is not False for c in self.chamadas) and self.chamadas, self.chamadas)

    def test_pareceres_da_etapa_qa_confere_e_filtra_so_o_review(self):  # quebra: conferir=False estendido ou o filtro de `qa`
        with mock.patch.object(fc, "pr_da_cli", side_effect=self.espiao):
            self.assertEqual(fc.pareceres_da_etapa(self.tmp, "p", "qa", "melhoria/x", "develop"), [])
        self.assertTrue(self.chamadas and all(c.get("conferir", True) is not False for c in self.chamadas), self.chamadas)

    def test_entrega_que_nao_confere_ainda_recusa_o_brief_de_pr(self):  # quebra: a entrega que não confere deixa o brief passar
        (self.tmp / "docs" / "pedidos").mkdir(parents=True)
        (self.tmp / "docs" / "pedidos" / "p.md").write_text(
            "---\nid: p\n---\n# P\n\n## Escopo\n- E1. X · `confirmado`\n\n## Etapas\n- E1.1 (tech-lead): o PR.\n"
            '\n## Decisões do usuário (registro literal)\nDECISÃO DO DONO (2026-01-01): "A".\n', encoding="utf-8")
        with mock.patch.object(fc, "e_o_forge", return_value=True), mock.patch.object(fc, "pr_da_cli", side_effect=self.espiao), \
                mock.patch.object(fc, "pr_da_branch", return_value=({}, None)), redirect_stderr(io.StringIO()):
            saida, rc, erros = fc.montar_brief(self.tmp, "p", "forge:tech-lead", "melhoria/x", "develop", etapa="pr", cobre="E1.1")
        self.assertEqual((saida, rc), (None, 1))
        self.assertIn("brief gerar: recusado: " + LINHA_ENTREGA, erros)

    def test_portao_com_entrega_que_nao_confere_nao_afirma_parecer_em_dia(self):  # quebra: conferir=False estendido (A2)
        with mock.patch.object(fc, "pr_da_cli", side_effect=self.espiao), mock.patch.object(fc, "base_do_delta", return_value=("origin/develop", None)), \
                mock.patch.object(fc, "exigidos_do_pr", return_value=({"qa"}, None)):
            resultado = fc.portao_na_branch(self.tmp, "p", "qa", "melhoria/x", "develop")
        self.assertEqual(resultado, (None, None))  # linha desconhecida (a entrega): falha fechada, sem o aviso "não precisa de agente"
        self.assertTrue(self.chamadas and all(c.get("conferir", True) is not False for c in self.chamadas), self.chamadas)


PEDIDO = ("---\nid: p\n---\n# P\n\n## Escopo\n- E1. X · `confirmado`\n\n## Etapas\n"
          + "".join(f"- {e} (dev-exemplo): a etapa {e} em bin/forge-x.\n" for e in ("E1.15", "E1.150", "E1.16", "E1.2"))
          + '\n## Decisões do usuário (registro literal)\nDECISÃO DO DONO (2026-01-01): "A".\n')


class EtapasConferidasDoGerar(ComRepositorio):
    """T-P3, A7, T-K166, T-SELO: o `gerar` só lê as branches da etapa do `--cobre`, com o `Cobre` por igualdade exata."""

    def setUp(self):
        super().setUp()
        self.shas = {n: branch_com_commit(self.tmp, f"melhoria/{n}") for n in "abcd"}
        (self.tmp / "docs" / "briefs").mkdir(parents=True)

    def pedido(self, briefs, conferidas):
        """`briefs`: [(letra da branch, Cobre)]; `conferidas`: [letra do commit]. Grava o pedido com o Histórico."""
        linhas = []
        for i, (letra, cobre) in enumerate(briefs):
            nome = f"b-{i}.md"
            (self.tmp / "docs" / "briefs" / nome).write_text(
                f"Agente destino: forge:dev-exemplo\nPedido: p\nTipo: codigo\nBranch: melhoria/{letra}   Base: develop   Base-sha: {'0' * 40}\n"
                f"Etapa: codigo   Cobre: {cobre}\n\n## Objetivo\nx\n", encoding="utf-8")
            linhas.append(f"- 2026-01-01 10:0{i}: brief selado docs/briefs/{nome} {SHA_FALSO}")
        linhas += [f"- 2026-01-01 11:0{i}: entrega conferida {self.shas[letra]}" for i, letra in enumerate(conferidas)]
        (self.tmp / "docs" / "pedidos").mkdir(exist_ok=True)
        (self.tmp / "docs" / "pedidos" / "p.md").write_text(PEDIDO + "\n## Histórico\n" + "\n".join(linhas) + "\n", encoding="utf-8")

    def gerar(self, cobre):
        """(rc, erros, refs lidas por sha_do_commit, argumentos dos rev-list) do `gerar` sem `--branch`."""
        refs, listas = [], []
        sha_real, git_real = fc.sha_do_commit, fc.git

        def sha(raiz, ref):
            refs.append(ref)
            return sha_real(raiz, ref)

        def espiao(raiz, *args, **kw):
            if args and args[0] == "rev-list":
                listas.append(args[1:])
            return git_real(raiz, *args, **kw)

        with mock.patch.object(fc, "e_o_forge", return_value=True), mock.patch.object(fc, "sha_do_commit", side_effect=sha), \
                mock.patch.object(fc, "git", side_effect=espiao), redirect_stderr(io.StringIO()):
            _, rc, erros = fc.montar_brief(self.tmp, "p", "forge:dev-exemplo", None, "develop", etapa="codigo", cobre=cobre)
        return rc, erros, refs, listas

    BRIEFS = [("a", "E1.15"), ("b", "E1.150"), ("c", "E1.2")]

    def test_so_as_branches_da_etapa_do_cobre_sao_lidas(self):  # quebra: etapas_conferidas percorre as branches de todas as etapas
        self.pedido(self.BRIEFS, ["a", "b", "c"])
        rc, erros, refs, listas = self.gerar("E1.15")
        self.assertEqual(rc, 1, erros)
        outras = [r for r in refs if r and ("melhoria/b" in r or "melhoria/c" in r)]
        self.assertEqual(outras, [], refs)
        self.assertTrue(any("melhoria/a" in r for r in refs if r), refs)  # a da etapa continua lida
        self.assertEqual([l for l in listas if l[0] in (self.shas["b"], self.shas["c"])], [], listas)

    def test_k166_recusa_a_etapa_conferida_na_branch_certa(self):  # quebra: a etapa conferida deixa de recusar (T-K166)
        self.pedido(self.BRIEFS, ["a", "b"])
        for cobre in ("E1.15", "E1.150"):
            with self.subTest(cobre):
                rc, erros, *_ = self.gerar(cobre)
                self.assertEqual(rc, 1, erros)
                self.assertTrue(erros[0].startswith(f"brief gerar: recusado: {cobre} já tem entrega conferida"), erros)
                self.assertIn("(K-166)", erros[0])

    def test_etapa_sem_entrega_conferida_passa(self):  # quebra: a recusa vale para a etapa que não foi conferida
        self.pedido(self.BRIEFS, ["a", "b"])
        self.assertEqual(self.gerar("E1.2")[0], 0)

    def test_conferida_so_na_branch_errada_nao_vale(self):  # quebra: o commit de outra branch vale como conferida (T-SELO)
        self.pedido([("a", "E1.15")], ["b"])
        self.assertEqual(self.gerar("E1.15")[0], 0)

    def test_cobre_por_igualdade_exata(self):  # quebra: E1.15 casa com E1.150, com prefixo ou com a lista parcial (A7)
        self.pedido([("b", "E1.150"), ("d", "E1.15,E1.16")], ["b", "d"])
        self.assertEqual(self.gerar("E1.15")[0], 0)
        self.assertEqual(self.gerar("E1.16")[0], 0)
        self.assertEqual(self.gerar("E1.150")[0], 1)
        self.pedido([("a", "E1.15")], ["a"])  # e o inverso: E1.150 não é descartada pela E1.15
        self.assertEqual(self.gerar("E1.150")[0], 0)

    def test_sem_filtro_etapas_conferidas_devolve_todas(self):  # quebra: o filtro do gerar vaza para o `proximo` e o selo (T-SELO)
        self.pedido(self.BRIEFS, ["a", "b", "c"])
        historico = (self.tmp / "docs" / "pedidos" / "p.md").read_text(encoding="utf-8").split("## Histórico\n")[1].splitlines()
        self.assertEqual(fc.etapas_conferidas(self.tmp, self.tmp / "docs" / "pedidos" / "p.md", historico), {"E1.15", "E1.150", "E1.2"})


if __name__ == "__main__":
    unittest.main()
