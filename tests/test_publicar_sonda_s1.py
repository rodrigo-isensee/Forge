"""Sonda S1 do review 43fc4cc (v049, PR 1365; PAR-P1, corpus da branch): `pr_aberto(raiz, branch, "4877e92c…")` de
bin/forge_pareceres.py com o `gh` falso devolvendo o PR com headRefOid de outro commit (o parecer de outro portão) · espera:
aceito, o código revisado é o mesmo. O passo 2 de skills/briefs-e-conferencia/envio-de-parecer.md (publicar antes de commitar)
depende disso: com portões em paralelo, o 1.º commit de parecer avança o head e os outros publicam no `commit:` revisado. Sem
rede: a classe `Ancestral` de test_publicar_ancestral.py (gh e git falsos, repositório e HOME temporários)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_publicar_ancestral import Ancestral, BRANCH, fc, fp  # noqa: E402


class SondaS1(Ancestral):
    def test_head_com_parecer_de_outro_portao_aceito(self):
        """O PR está no commit do parecer de outro portão: o `aceito` do publicar passa o head e o `publicar` grava em X."""
        h = self.commita({"docs/security/v9.md": "# seg\n"})
        self.head(h)
        raiz = str(self.repo)
        aceito = fc().aceito_no_publicar(raiz, fp(), self.x, BRANCH)
        self.assertEqual(fp().pr_aberto(raiz, BRANCH, self.x, aceito=aceito)["headRefOid"], h)
        rc, saida = self.publica()
        self.assertEqual(rc, 0, saida)
        self.assertIn(f"parecer publicado: parecer-review aprovado {self.x[:7]}", saida)

    def test_head_com_codigo_depois_recusa(self):
        """O ramo de falha: o head com código depois de X não é o código revisado; recusa e nada fica gravado."""
        ruim = self.commita({"src/codigo.py": "x = 2\n"})
        self.head(ruim)
        self.recusa(ruim)


class ReceitaDaCopiaPorWrite(unittest.TestCase):
    """E1.2039 (F3 da triagem E1.2036): o item 2 da receita manda a cópia que o `publicar` lê nascer pelo Write, nunca
    por `cp` (a M9.1 recusa), e em chamada própria; com 2 Write em lote, a autoria da cópia se perde (E1.1971, E1.2012)."""
    RECEITA = Path(__file__).resolve().parent.parent / "skills" / "briefs-e-conferencia" / "envio-de-parecer.md"

    def item_2(self):
        linhas = [x for x in self.RECEITA.read_text(encoding="utf-8").splitlines() if x.startswith("2. ")]
        self.assertEqual(len(linhas), 1, "a receita perdeu o item 2")
        self.assertIn(".forge/pareceres/<pedido>/<tipo>.md", linhas[0])
        return linhas[0]

    def test_copia_nasce_pelo_write_nunca_por_cp(self):
        self.assertIn("nunca por `cp`, que a M9.1 recusa", self.item_2())

    def test_copia_em_chamada_propria(self):
        self.assertIn("em chamada própria, separada de qualquer outro Write", self.item_2())


if __name__ == "__main__":
    unittest.main()
