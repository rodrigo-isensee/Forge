"""E1.838 (APOIO-TESTES-CPU-MAX-PERIODO-ZERO): `limites_do_cgroup` de bin/forge_apoio_testes.py lê os núcleos de cpu.max
("<cota> <período>") só com os dois campos inteiros e positivos; período 0 (ZeroDivisionError antes), negativo, cota 0,
cota negativa (-1 é "sem limite" no cgroup v1), cota max, arquivo vazio ou com um campo só dão None, e o chamador cai nos
núcleos do nó, sem exceção. O caso normal 200000 100000 segue dando 2."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def carregar():
    spec = importlib.util.spec_from_file_location("apoio_cgroup", RAIZ / "bin" / "forge_apoio_testes.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class CpuMaxMalformado(unittest.TestCase):
    def setUp(self):
        self.apoio = carregar()
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.cg = Path(pasta.name)

    def cpus(self, cpu_max):
        (self.cg / "cpu.max").write_text(cpu_max, encoding="utf-8")
        return self.apoio.limites_do_cgroup(self.cg)[2]

    def test_caso_normal_da_dois_nucleos(self):
        self.assertEqual(self.cpus("200000 100000\n"), 2)

    def test_cota_menor_que_o_periodo_da_um_nucleo(self):
        self.assertEqual(self.cpus("50000 100000\n"), 1)

    def test_periodo_zero_nao_cai(self):
        self.assertIsNone(self.cpus("200000 0\n"))

    def test_periodo_negativo_da_none(self):
        self.assertIsNone(self.cpus("200000 -100000\n"))

    def test_cota_zero_da_none(self):
        self.assertIsNone(self.cpus("0 100000\n"))

    def test_cota_negativa_da_none(self):
        self.assertIsNone(self.cpus("-1 100000\n"))

    def test_cota_max_vazio_e_um_campo_dao_none(self):
        for texto in ("max 100000\n", "", "\n", "200000\n"):
            with self.subTest(cpu_max=texto):
                self.assertIsNone(self.cpus(texto))

    def test_sem_arquivo_da_none(self):
        self.assertIsNone(self.apoio.limites_do_cgroup(self.cg)[2])


if __name__ == "__main__":
    unittest.main()
