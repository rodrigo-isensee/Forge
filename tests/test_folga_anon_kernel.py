"""E1.592 (MUTANTE-SEMAFORO-MEDIDA-NAO-CONFIAVEL): a folga de memória do cgroup é memory.max menos (anon + kernel) de
memory.stat; o cache de arquivo, ativo ou não, o kernel libera sozinho. Sem anon ou kernel legíveis, vale a conta antiga
(memory.max menos memory.current menos inactive_file), que nunca dá mais folga sem dado."""
import importlib.util
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
GIB = 1024 ** 3


def carregar():
    spec = importlib.util.spec_from_file_location("apoio_folga", RAIZ / "bin" / "forge_apoio_testes.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def gb(valor):
    return str(int(valor * GIB))


class FolgaAnonKernel(unittest.TestCase):
    def setUp(self):
        self.apoio = carregar()
        self.cg = Path(tempfile.mkdtemp())

    def montar(self, stat, maximo=gb(12), atual=gb(11.8)):
        """memory.stat com as linhas de `stat`; None em `maximo` ou `atual` não cria o arquivo."""
        for nome, valor in (("memory.max", maximo), ("memory.current", atual)):
            if valor is not None:
                (self.cg / nome).write_text(valor + "\n", encoding="utf-8")
        if stat is not None:
            (self.cg / "memory.stat").write_text("".join(f"{k} {v}\n" for k, v in stat.items()), encoding="utf-8")

    def livre(self):
        with mock.patch.dict(os.environ, {"FORGE_CGROUP": str(self.cg)}):
            return self.apoio.limites_do_cgroup()[0]

    def test_cache_ativo_grande_nao_ocupa(self):  # a medida de 16h05: a conta antiga via 1,9 GB livres
        self.montar({"anon": gb(2.7), "kernel": gb(3.8), "active_file": gb(3.6), "inactive_file": gb(1.7)})
        self.assertAlmostEqual(self.livre(), 5.5, places=2)

    def test_anon_mais_kernel_perto_do_teto_barra_mesmo_com_current_baixo(self):
        self.montar({"anon": gb(6.5), "kernel": gb(5), "inactive_file": gb(4)}, atual=gb(1))
        self.assertAlmostEqual(self.livre(), 0.5, places=2)

    def test_anon_mais_kernel_acima_do_teto_da_zero(self):
        self.montar({"anon": gb(9), "kernel": gb(4)})
        self.assertEqual(self.livre(), 0.0)

    def test_sem_kernel_vale_a_conta_antiga(self):  # kernel sem o campo kernel no memory.stat
        self.montar({"anon": gb(2.7), "inactive_file": gb(1.7)})
        self.assertAlmostEqual(self.livre(), 1.9, places=2)

    def test_sem_anon_vale_a_conta_antiga(self):
        self.montar({"kernel": gb(3.8), "inactive_file": gb(1.7)})
        self.assertAlmostEqual(self.livre(), 1.9, places=2)

    def test_campo_ilegivel_vale_a_conta_antiga(self):
        for stat in ({"anon": "lixo", "kernel": gb(3.8)}, {"anon": gb(2.7), "kernel": "lixo"}):
            with self.subTest(stat=stat):
                self.montar(dict(stat, inactive_file=gb(1.7)))
                self.assertAlmostEqual(self.livre(), 1.9, places=2)

    def test_sem_memory_stat_vale_a_conta_antiga_sem_desconto(self):
        self.montar(None)
        self.assertAlmostEqual(self.livre(), 0.2, places=2)

    def test_sem_memory_max_nao_ha_folga(self):
        self.montar({"anon": gb(2.7), "kernel": gb(3.8)}, maximo="max")
        self.assertEqual(self.apoio.limites_do_cgroup(self.cg)[:2], (None, None))


if __name__ == "__main__":
    unittest.main()
