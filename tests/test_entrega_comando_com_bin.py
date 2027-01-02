"""v052 E900.2111 (D24): a conferência da entrega reconhece o próprio comando no PQ com e sem `bin/` na frente, e só ele. Sem rede."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from test_pre_envio_brief import fc  # noqa: E402


class ProvaDaEntregaComESemBin(unittest.TestCase):
    def prova(self, comando):
        brief = f"## Pronto quando\n- PQ-1 (cmd): `{comando}` · espera: rc=0\n"
        return fc.conferir_provas(Path("/nao-existe"), brief, "melhoria/x", "a" * 40, None, so_leitura=True)

    def test_e_esta_conferencia_com_e_sem_bin(self):
        for prefixo in ("", "bin/"):
            with self.subTest(prefixo=prefixo):
                self.assertEqual(self.prova(f"{prefixo}forge-check entrega --pedido p --etapa codigo"),
                                 [("prova: PQ-1 (cmd): ok (é esta conferência)", False)])

    def test_outro_comando_nao_e_esta_conferencia(self):
        for comando in ("bin/forge-check docs", "outra/bin/forge-check entrega p", "/x/bin/forge-check entrega p", "../bin/forge-check entrega p",
                        "xbin/forge-check entrega p", "bin/forge-check entregas", "true; bin/forge-check entrega p"):
            with self.subTest(comando=comando):
                self.assertIn("não reexecutada (--so-leitura", self.prova(comando)[0][0])


if __name__ == "__main__":
    unittest.main()
