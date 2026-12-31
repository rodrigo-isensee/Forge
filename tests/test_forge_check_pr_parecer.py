"""Lote L1 da 0.50.5 (v049 E1.3156): três defeitos do `forge-check pr` e da conferência de parecer. Sem rede.

- CI-ITEM-ACEITA-NENHUM-NO-PARECER, P1: o `pr` de uma branch de trabalho com base confere no estrito todo documento do contrato do
  diff (o parecer superado, o de tipo não exigido, o de outra branch ou pedido), pela mesma `conferir_documento` do `docs`: o CI do
  item reprova o mesmo parecer que o `docs --base` reprova.
- PREVIO-FALHA-POR-PARECER-OU-SUITE-FORA: no `--previo`, o `parecer conferido` que o git não lê (o de outro PR do pedido, ausente da
  cópia de uma branch só) vira aviso; o `pr` sem `--previo` segue reprovando. Sem a linha `- ci:` cobrada, o aviso que sugere a suíte
  do módulo some (a inteira roda só no CI do PR, M8): ver também `tests/test_forge_check_pr.py`, `PrevioAceitaOCiDoRevisado`.
- FORGE-CHECK-PR-SLUG-SEM-PARECER: numa branch `melhoria/<slug>`, o slug sem parecer que leve `pedido: <slug>` vira o `pedido:` dos
  pareceres da branch, se for um só; a ajuda do `pr` diz isso.
"""
import contextlib
import io
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_aq5_parecer_novo import PARECER, Base  # noqa: E402
from test_selo_e_entrega import FORGE_CHECK, fc  # noqa: E402
from test_revisor_wt import ComParecer  # noqa: E402
import test_volta_por_delta as volta  # noqa: E402 (o módulo: os testes de lá não rodam de novo)
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

NENHUM = "- Nenhum.\n"
FORA_DO_FORMATO = "achados: linha do bloco ## Achados fora do formato"


class DocumentoUnicoNoPr(Base):
    """P1: o parecer fora do escolhido pelo `pr` (C1 a C3 do desenho 43) passa pelo estrito como no `docs`."""

    def review_valido(self):
        codigo = self.codigo_e_pareceres()
        self.gravar("docs/reviews/x.md", PARECER.format(tipo="review", commit=codigo, extra="revisor: forge:tech-lead\n"))
        self.git("add", "docs/reviews/x.md")
        self.commit("docs(review): parecer")
        return codigo

    def com(self, rel, texto):
        self.gravar(rel, texto)
        self.git("add", rel)
        self.commit("docs: outro parecer")

    def linhas_do_pr(self, rel, branch="melhoria/x", base="develop"):
        return [l for l in fc.cmd_pr(self.proj, "x", None, base, branch) if l.startswith(f"{rel}: {FORA_DO_FORMATO}")]

    def linhas_do_docs(self, rel):  # o `docs` com o caminho dado imprime o caminho dado: volta ao relativo para comparar
        dado = str(self.proj / rel)
        linhas = [rel + l[len(dado):] if l.startswith(f"{dado}:") else l for l in fc.cmd_docs(self.proj, (dado,))]
        return [l for l in linhas if l.startswith(f"{rel}: {FORA_DO_FORMATO}")]

    def test_parecer_de_tipo_nao_exigido_com_nenhum_reprova_como_no_docs(self):  # C2
        codigo = self.review_valido()
        rel = "docs/devops/x.md"
        self.com(rel, PARECER.format(tipo="revisao-devops", commit=codigo, extra="revisor: forge:devops-engineer\n") + NENHUM)
        self.assertEqual(len(self.linhas_do_docs(rel)), 1)
        self.assertEqual(self.linhas_do_pr(rel), self.linhas_do_docs(rel))

    def test_parecer_de_outra_branch_com_nenhum_reprova_como_no_docs(self):  # C3
        codigo = self.review_valido()
        rel = "docs/reviews/x-outra.md"
        self.com(rel, PARECER.format(tipo="review", commit=codigo, extra="revisor: forge:tech-lead\n")
                 .replace("branch: melhoria/x", "branch: melhoria/outra") + NENHUM)
        self.assertEqual(len(self.linhas_do_pr(rel)), 1)
        self.assertEqual(self.linhas_do_pr(rel), self.linhas_do_docs(rel))

    def test_parecer_escolhido_com_nenhum_sai_uma_vez(self):  # a mesma linha não se repete pelas duas leituras
        codigo = self.codigo_e_pareceres()
        rel = "docs/reviews/x.md"
        self.com(rel, PARECER.format(tipo="review", commit=codigo, extra="revisor: forge:tech-lead\n") + NENHUM)
        self.assertEqual(len(self.linhas_do_pr(rel)), 1)

    def test_documento_fora_do_diff_nao_e_conferido_no_estrito(self):
        codigo = self.review_valido()
        rel = "docs/devops/x.md"
        self.com(rel, PARECER.format(tipo="revisao-devops", commit=codigo, extra="revisor: forge:devops-engineer\n") + NENHUM)
        self.git("switch", "-q", "develop")
        self.git("merge", "-q", "--ff-only", "melhoria/x")
        self.git("switch", "-q", "melhoria/x")
        self.assertEqual(self.linhas_do_pr(rel), [])  # o diff contra a develop não tem o parecer: nada no estrito

    def test_sem_branch_de_trabalho_nao_confere_o_diff(self):  # a promoção segue o modo de hoje
        codigo = self.review_valido()
        rel = "docs/devops/x.md"
        self.com(rel, PARECER.format(tipo="revisao-devops", commit=codigo, extra="revisor: forge:devops-engineer\n") + NENHUM)
        self.assertEqual(self.linhas_do_pr(rel, branch="develop"), [])

    def test_com_ref_confere_o_diff_da_ref(self):  # a catraca passa o sha do head, não o HEAD da cópia
        codigo = self.review_valido()
        rel = "docs/devops/x.md"
        self.com(rel, PARECER.format(tipo="revisao-devops", commit=codigo, extra="revisor: forge:devops-engineer\n") + NENHUM)
        ref = self.git("rev-parse", "HEAD")
        self.git("switch", "-q", "develop")
        linhas = [l for l in fc.cmd_pr(self.proj, "x", ref, "develop", "melhoria/x") if l.startswith(f"{rel}: {FORA_DO_FORMATO}")]
        self.assertEqual(len(linhas), 1)

    def test_sem_base_nao_confere_o_diff(self):  # o `pr` sem base (o hook) segue como antes: nada de diff a ler
        codigo = self.review_valido()
        rel = "docs/devops/x.md"
        self.com(rel, PARECER.format(tipo="revisao-devops", commit=codigo, extra="revisor: forge:devops-engineer\n") + NENHUM)
        linhas = fc.cmd_pr(self.proj, "x", None, None, "melhoria/x")
        self.assertEqual([l for l in linhas if l.startswith(f"{rel}: ") or l.startswith("docs: o diff contra")], [])

    def test_sem_frontmatter_no_diff_nao_e_parecer(self):  # a nota solta na pasta fica com o `docs`, como na busca do pedido
        self.review_valido()
        self.com("docs/reviews/LEIAME.md", "notas\n")
        self.assertEqual([l for l in fc.cmd_pr(self.proj, "x", None, "develop", "melhoria/x") if "LEIAME" in l], [])

    def test_hook_sem_branch_nem_status_nao_confere_o_diff(self):  # o hook `parecer` decide pelo resultado gravado do `pr`
        codigo = self.review_valido()
        rel = "docs/devops/x.md"
        self.com(rel, PARECER.format(tipo="revisao-devops", commit=codigo, extra="revisor: forge:devops-engineer\n") + NENHUM)
        self.assertEqual([l for l in fc.cmd_pr(self.proj, "x", None, "develop") if l.startswith(f"{rel}: ")], [])

    def test_pela_cli_confere_o_diff(self):  # o `pr_da_cli` não passa a branch, e passa `pelo_status`
        codigo = self.review_valido()
        rel = "docs/devops/x.md"
        self.com(rel, PARECER.format(tipo="revisao-devops", commit=codigo, extra="revisor: forge:devops-engineer\n") + NENHUM)
        linhas = fc.cmd_pr(self.proj, "x", None, "develop", pelo_status=True)
        self.assertEqual(len([l for l in linhas if l.startswith(f"{rel}: {FORA_DO_FORMATO}")]), 1, linhas)

    def test_pr_nao_confere_o_pedido_do_diff_no_registro(self):  # no `pr`, o `pedido:` escolhe; o registro fica com o `docs`
        codigo = self.review_valido()
        rel = "docs/devops/x.md"  # `pedido: x`, o nome da branch: o `docs` acusa, o `pr` não
        self.com(rel, PARECER.format(tipo="revisao-devops", commit=codigo, extra="revisor: forge:devops-engineer\n"))
        self.assertEqual([l for l in fc.cmd_pr(self.proj, "x", None, "develop", "melhoria/x") if l.startswith(f"{rel}: pedido:")], [])

    def test_diff_ilegivel_reprova(self):  # falha fechada, como o `docs --base`
        self.review_valido()
        linhas = fc.cmd_pr(self.proj, "x", None, "nao-existe", "melhoria/x")
        self.assertIn("docs: o diff contra nao-existe não se lê; nada conferido no estrito (CI-ITEM-ACEITA-NENHUM-NO-PARECER)", linhas)

    def test_docs_fora_do_estrito_nao_confere_o_pedido(self):  # a conferência única: o `pedido:` só no estrito, como no `docs` de antes
        codigo = self.review_valido()
        texto = PARECER.format(tipo="review", commit=codigo, extra="revisor: forge:tech-lead\n")  # `pedido: x`, o nome da branch
        fora = fc.conferir_documento(self.proj, "docs/reviews/x.md", texto, False)[0]
        dentro = fc.conferir_documento(self.proj, "docs/reviews/x.md", texto, True)[0]
        self.assertEqual([l for l in fora if ": pedido:" in l], [])
        self.assertEqual(len([l for l in dentro if ": pedido:" in l]), 1, dentro)


ILEGIVEL = f"docs/pedidos: parecer conferido 1111111: o git não lê o commit nem o pai dele; rode git fetch origin {'1' * 40} (VOLTAS-REVISOR-WT)"


class PrevioIgnoraConferidoDeOutroPr(ComParecer):
    """O `parecer conferido` de outro PR do pedido, cujo commit não está na cópia (`forge-copia clone --revisao`, uma branch só)."""

    def pr(self, *extra):
        r = subprocess.run([sys.executable, "-I", volta.FORGE_CHECK, "--raiz", str(self.repo), "pr", "x", "--ref", "melhoria/x", *extra],
                           env=dict(volta.ambiente_limpo(), HOME=str(self.home)), capture_output=True, text=True, timeout=300)
        self.assertNotIn("Traceback", r.stderr)
        return r.stdout.splitlines(), r.stderr.splitlines()

    def test_previo_avisa_e_nao_reprova(self):
        self.historico("1" * 40)
        saida, erro = self.pr("--previo")
        self.assertNotIn(ILEGIVEL, saida)
        self.assertIn(f"aviso: {ILEGIVEL}; o pré-voo segue (--previo)", erro)

    def test_sem_previo_segue_reprovando(self):
        self.historico("1" * 40)
        saida, erro = self.pr()
        self.assertIn(ILEGIVEL, saida)
        self.assertNotIn(f"aviso: {ILEGIVEL}; o pré-voo segue (--previo)", erro)


class SlugViraOPedidoDosPareceres(Base):
    """FORGE-CHECK-PR-SLUG-SEM-PARECER: na branch `melhoria/x`, o slug `x` vale como o `pedido:` dos pareceres dela (`exemplo`)."""

    def parecer(self, rel, pedido, branch="melhoria/x"):
        texto = PARECER.format(tipo="review", commit=self.git("rev-parse", "HEAD"), extra="revisor: forge:tech-lead\n")
        self.gravar(rel, texto.replace("pedido: x\n", f"pedido: {pedido}\n").replace("branch: melhoria/x\n", f"branch: {branch}\n"))
        self.git("add", rel)
        self.commit("docs(review): parecer")

    def rodar(self, *args):  # Python com -I e o ambiente limpo do Repositorio (sem GIT_ nem FORGE_ herdados)
        r = subprocess.run([sys.executable, "-I", str(FORGE_CHECK), "--raiz", str(self.proj), *map(str, args)], capture_output=True,
                           text=True, env=self.env, timeout=300)
        return r.returncode, r.stdout + r.stderr

    def pedido(self, argumento):  # a linha `pr: slug ... -> pedido ...` vai ao stderr; aqui só o valor
        with contextlib.redirect_stderr(io.StringIO()):
            return fc.pedido_do_pr(self.proj, argumento)

    def test_slug_da_branch_vira_o_pedido_dos_pareceres(self):
        self.entregar()
        self.parecer("docs/reviews/x.md", "exemplo")
        self.assertEqual(self.pedido("x"), "exemplo")
        _, saida = self.rodar("pr", "x", "--base", "develop")
        self.assertIn("pr: slug", saida)
        self.assertNotIn("review: sem parecer para o pedido `x`", saida)
        self.assertNotIn("review: sem parecer para o pedido `exemplo`", saida)

    def test_o_comando_que_o_selar_imprime_acha_os_pareceres_do_pedido(self):
        """SELAR-PR-NOME-PEDIDO (v052 E900.1243): o `brief selar` imprime o slug da branch; rodado como saiu, lê os pareceres do pedido."""
        self.entregar()
        self.parecer("docs/reviews/x.md", "exemplo")
        self.git("push", "-q", "origin", "melhoria/x")
        cabecalho = f"Pedido: exemplo\nBranch: melhoria/x   Base: develop   Base-sha: {'a' * 40}\nEtapa: pr\n\n## Objetivo\nX.\n"
        [(linha, reprova)] = fc.linha_do_comando_pr(cabecalho)
        self.assertFalse(reprova)
        _, saida = self.rodar(*linha.removeprefix("etapa: comando forge-check ").split())
        self.assertIn('pr: slug "x" -> pedido "exemplo"', saida)
        self.assertNotIn("review: sem parecer", saida)

    def test_ajuda_diz_que_o_slug_vale(self):
        rc, saida = self.rodar("pr", "--help")
        self.assertEqual(rc, 0, saida)
        self.assertIn("o <slug> também vale", " ".join(saida.split()))

    def test_parecer_com_pedido_igual_ao_slug_mantem_o_slug(self):
        self.entregar()
        self.parecer("docs/reviews/x.md", "exemplo")
        self.parecer("docs/reviews/x-2.md", "x", branch="melhoria/outra")  # o da branch dá um pedido só; o `pedido: x` decide
        self.assertEqual(self.pedido("x"), "x")

    def test_dois_pedidos_na_branch_mantem_o_slug(self):  # ambíguo: nunca um pedido escolhido entre dois
        self.entregar()
        self.parecer("docs/reviews/x.md", "exemplo")
        self.parecer("docs/reviews/x-2.md", "outro")
        self.assertEqual(self.pedido("x"), "x")

    def test_parecer_de_outra_branch_nao_conta(self):
        self.entregar()
        self.parecer("docs/reviews/x.md", "exemplo", branch="melhoria/outra")
        self.assertEqual(self.pedido("x"), "x")

    def test_argumento_que_nao_e_o_slug_da_branch_nao_muda(self):
        self.entregar()
        self.parecer("docs/reviews/x.md", "exemplo")
        self.assertEqual(self.pedido("y"), "y")


if __name__ == "__main__":
    import unittest
    unittest.main()
