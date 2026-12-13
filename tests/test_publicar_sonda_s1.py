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


if __name__ == "__main__":
    unittest.main()
