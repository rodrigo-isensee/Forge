"""v052 E900.2099 (BRIEF-GERAR-DEFEITOS, D13): o brief gerado cita o pedido no caminho absoluto, que abre de qualquer pasta, também da
cópia do código. Sem rede."""
import re
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from test_forge import ambiente_limpo  # noqa: E402
from test_forge_copia import BriefComum  # noqa: E402

PARECERES = ("review", "seguranca", "qa")


class BriefComComandosCertos(BriefComum, unittest.TestCase):
    def setUp(self):
        super().setUp()
        subprocess.run(["git", "-C", str(self.raiz), "init", "-q"], check=True, capture_output=True, env=ambiente_limpo())

    def brief(self, etapa="codigo"):
        saida, rc, erros = self.gerar(etapa=etapa)
        self.assertEqual(rc, 0, erros)
        return saida

    def test_o_pedido_sai_no_caminho_que_abre_de_qualquer_pasta(self):
        for etapa in ("codigo", *PARECERES):
            with self.subTest(etapa):
                (caminho,) = re.findall(r"^- (\S+): só `## Escopo`", self.brief(etapa), re.M)
                self.assertEqual(caminho, str(self.raiz / "docs" / "pedidos" / "p.md"))
                self.assertTrue(Path(caminho).is_absolute() and Path(caminho).is_file())

    def test_o_caminho_do_pedido_sai_sem_caractere_de_controle(self):
        pasta = self.tmp / "re\npo"
        (pasta / "docs" / "pedidos").mkdir(parents=True)
        with mock.patch.object(self, "raiz", pasta):
            self.assertIn(f"\n- {self.tmp}/re po/docs/pedidos/p.md: só `## Escopo`", self.brief())


if __name__ == "__main__":
    unittest.main()
