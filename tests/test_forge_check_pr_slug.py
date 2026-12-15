"""FORGE-CHECK-PR-SLUG-SEM-PARECER (v049 E1.2362): o argumento do `forge-check pr` é o id do pedido (o `pedido:` do frontmatter dos
pareceres), não o nome do arquivo de parecer. A ajuda diz isso e, quando o argumento é o nome de um arquivo de parecer, a linha de
"sem parecer" aponta o `pedido:` certo; o rc e a conferência não mudam. Sem rede."""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_selo_e_entrega import FORGE_CHECK, Repositorio  # noqa: E402

PARECER = """---
tipo: review
contrato: 1
pedido: x
branch: melhoria/x
commit: {commit}
parecer: aprovado
revisor: forge:tech-lead
data: 2026-01-01
---
# Parecer

## Achados
"""
DICA = "isto parece o nome de um arquivo de parecer; use o `pedido:` do frontmatter dele: \"x\""


class PrSlug(Repositorio):
    def rodar_isolado(self, *args):
        r = subprocess.run([sys.executable, "-I", str(FORGE_CHECK), "--raiz", str(self.proj), *map(str, args)], capture_output=True,
                           text=True, env=self.env, timeout=300)
        return r.returncode, r.stdout + r.stderr

    def com_parecer(self):
        self.gravar("docs/reviews/x-slug.md", PARECER.format(commit=self.base))
        self.git("add", "docs/reviews/x-slug.md")
        self.commit("docs(review): parecer")

    def test_ajuda_diz_que_o_argumento_e_o_id_do_pedido(self):
        rc, saida = self.rodar_isolado("pr", "--help")
        self.assertEqual(rc, 0, saida)
        self.assertIn("id do pedido", " ".join(saida.split()))

    def test_nome_do_arquivo_de_parecer_aponta_o_pedido_do_frontmatter(self):
        self.com_parecer()
        rc, saida = self.rodar_isolado("pr", "x-slug", "--base", "develop")
        self.assertEqual(rc, 1, saida)
        self.assertIn("docs/reviews: review: sem parecer para o pedido `x-slug`", saida)
        self.assertIn(DICA, saida)

    def test_id_certo_nao_traz_a_dica(self):
        self.com_parecer()
        _, saida = self.rodar_isolado("pr", "x", "--base", "develop")
        self.assertNotIn("isto parece o nome de um arquivo de parecer", saida)
        self.assertNotIn("docs/reviews: review: sem parecer", saida)

    def test_nome_sem_arquivo_mantem_a_mensagem_de_hoje(self):
        self.com_parecer()
        rc, saida = self.rodar_isolado("pr", "nada", "--base", "develop")
        self.assertEqual(rc, 1, saida)
        self.assertIn("docs/reviews: review: sem parecer para o pedido `nada` (R-REVIEW)", saida)
        self.assertNotIn("isto parece o nome de um arquivo de parecer", saida)

    def test_arquivo_sem_pedido_ou_sem_frontmatter_nao_traz_a_dica(self):
        self.gravar("docs/reviews/sem-pedido.md", PARECER.format(commit=self.base).replace("pedido: x\n", ""))
        self.gravar("docs/reviews/sem-fm.md", "# Parecer sem frontmatter\n")
        self.git("add", "docs/reviews")
        self.commit("docs(review): pareceres sem pedido")
        for nome in ("sem-pedido", "sem-fm"):
            with self.subTest(nome=nome):
                rc, saida = self.rodar_isolado("pr", nome, "--base", "develop")
                self.assertEqual(rc, 1, saida)
                self.assertNotIn("Traceback", saida)
                self.assertIn(f"docs/reviews: review: sem parecer para o pedido `{nome}` (R-REVIEW)", saida)
                self.assertNotIn("isto parece o nome de um arquivo de parecer", saida)
