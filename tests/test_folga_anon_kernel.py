"""E1.592 (MUTANTE-SEMAFORO-MEDIDA-NAO-CONFIAVEL): a folga de memória do cgroup é memory.max menos o ocupado de memory.stat,
anon + shmem + (kernel - slab_reclaimable), no mínimo 0; o cache de arquivo, ativo ou não, e o slab recuperável o kernel libera
sozinho, o shmem (tmpfs, memfd) sem swap não (revisao-seguranca b57b302 A1). Sem anon, shmem, kernel ou slab_reclaimable
legíveis, com campo negativo ou com slab_reclaimable maior que kernel, vale a conta antiga (memory.max menos memory.current
menos inactive_file), que nunca dá mais folga sem dado."""
import importlib.util
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
GIB = 1024 ** 3
ZERO = {"shmem": "0", "slab_reclaimable": "0"}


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
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.cg = Path(pasta.name)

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
        self.montar({**ZERO, "anon": gb(2.7), "kernel": gb(3.8), "active_file": gb(3.6), "inactive_file": gb(1.7)})
        self.assertAlmostEqual(self.livre(), 5.5, places=2)

    def test_anon_mais_kernel_perto_do_teto_barra_mesmo_com_current_baixo(self):
        self.montar({**ZERO, "anon": gb(6.5), "kernel": gb(5), "inactive_file": gb(4)}, atual=gb(1))
        self.assertAlmostEqual(self.livre(), 0.5, places=2)

    def test_anon_mais_kernel_acima_do_teto_da_zero(self):
        self.montar({**ZERO, "anon": gb(9), "kernel": gb(4)})
        self.assertEqual(self.livre(), 0.0)

    def test_sem_kernel_vale_a_conta_antiga(self):  # kernel sem o campo kernel no memory.stat
        self.montar({**ZERO, "anon": gb(2.7), "inactive_file": gb(1.7)})
        self.assertAlmostEqual(self.livre(), 1.9, places=2)

    def test_sem_anon_vale_a_conta_antiga(self):
        self.montar({**ZERO, "kernel": gb(3.8), "inactive_file": gb(1.7)})
        self.assertAlmostEqual(self.livre(), 1.9, places=2)

    def test_campo_ilegivel_vale_a_conta_antiga(self):
        for stat in ({"anon": "lixo", "kernel": gb(3.8)}, {"anon": gb(2.7), "kernel": "lixo"}):
            with self.subTest(stat=stat):
                self.montar(dict(ZERO, **stat, inactive_file=gb(1.7)))
                self.assertAlmostEqual(self.livre(), 1.9, places=2)

    def test_sem_shmem_ou_sem_slab_recuperavel_vale_a_conta_antiga(self):
        for falta in ("shmem", "slab_reclaimable"):
            with self.subTest(falta=falta):
                stat = {**ZERO, "anon": gb(2.7), "kernel": gb(3.8), "inactive_file": gb(1.7)}
                del stat[falta]
                self.montar(stat)
                self.assertAlmostEqual(self.livre(), 1.9, places=2)

    # S1 da revisao-seguranca b57b302, rodada à mão (1 GiB de memória pesa demais para a suíte; este teste guarda a conta):
    # na máquina real, 1 GiB escrito num memfd (shmem) e limites_do_cgroup() da base e do head lidos antes e durante · espera: as duas folgas caem cerca de 1 GB
    # obtido em 2026-12-05 no head com shmem: base 7,765 para 6,762; head 10,935 para 9,935
    def test_shmem_ocupa_e_slab_recuperavel_grande_nao(self):  # a ordem de 16h30
        self.montar({"anon": gb(2), "shmem": gb(3), "kernel": gb(5), "slab_reclaimable": gb(4), "inactive_file": "0"})
        self.assertAlmostEqual(self.livre(), 12 - (2 + 3 + 1), places=2)

    def test_slab_recuperavel_maior_que_kernel_vale_a_conta_antiga(self):
        self.montar({"anon": gb(2), "shmem": "0", "kernel": gb(1), "slab_reclaimable": gb(5), "inactive_file": gb(1.7)})
        self.assertAlmostEqual(self.livre(), 1.9, places=2)

    def test_sonda_s2_shmem_nao_vira_folga(self):
        """S2 da revisao-seguranca b57b302: FORGE_CGROUP simulado: memory.max 12 GiB, memory.stat anon 2 GiB, kernel 2 GiB, shmem 4 GiB, file 4 GiB, inactive_file 0 · espera: folga de no máximo 4,0 GB"""
        s2 = {"anon": gb(2), "kernel": gb(2), "shmem": gb(4), "file": gb(4), "inactive_file": "0"}
        self.montar(s2, atual=gb(8))  # sem slab_reclaimable, a conta antiga
        self.assertLessEqual(self.livre(), 4.0 + 1e-9)
        self.montar({**s2, "slab_reclaimable": "0"}, atual=gb(8))  # com ele, a conta nova
        self.assertLessEqual(self.livre(), 4.0 + 1e-9)

    def test_sonda_s3_sem_stat_ou_campo_ilegivel_igual_a_base(self):
        """S3 da revisao-seguranca b57b302: cgroup simulado sem memory.stat; e `anon x` · espera: igual à base"""
        self.montar(None)
        self.assertAlmostEqual(self.livre(), 12 - 11.8, places=2)
        self.montar({**ZERO, "anon": "x", "kernel": gb(2), "inactive_file": gb(1)})
        self.assertAlmostEqual(self.livre(), 12 - (11.8 - 1), places=2)

    def test_sonda_s4_forjado_nao_afrouxa_alem_da_base(self):
        """S4 da revisao-seguranca b57b302: memory.stat forjado anon 0 e kernel 0; anon -20 GiB; só inactive_file 30 GiB · espera: o head não afrouxa além do que a base já deixava"""
        self.montar({"inactive_file": gb(30)})  # a base: inactive_file forjado já dava 30,2
        base = self.livre()
        self.assertAlmostEqual(base, 30.2, places=2)
        self.montar({**ZERO, "anon": "0", "kernel": "0"})
        self.assertLessEqual(self.livre(), 12.0)
        for negativo in ("anon", "shmem", "slab_reclaimable"):  # campo negativo cai na conta antiga
            with self.subTest(negativo=negativo):
                self.montar({**ZERO, "anon": gb(1), "kernel": gb(1), negativo: "-" + gb(20)})
                self.assertAlmostEqual(self.livre(), 12 - 11.8, places=2)

    def test_sonda_s5_medir_nao_passa_do_memavailable(self):
        """S5 da revisao-seguranca b57b302: hook `agentes.medir()` com FORGE_CGROUP forjado (anon -20 GiB, a folga do cgroup
        vira 64 GiB) · espera: não passa do MemAvailable. E1.1419: o /proc é forjado (FORGE_PROC, hooks/agentes.py:180 e :187),
        com MemAvailable de 3 GiB; o real oscilava entre as duas leituras e o teste caía no CI."""
        sys.path.insert(0, str(RAIZ / "hooks"))
        self.addCleanup(sys.path.remove, str(RAIZ / "hooks"))
        import agentes
        self.montar({**ZERO, "anon": "-" + gb(20), "kernel": "0"}, maximo=gb(64), atual="0")
        (self.cg / "cpu.stat").write_text("nr_periods 1\nnr_throttled 0\n", encoding="utf-8")
        proc = self.cg / "proc"
        proc.mkdir()
        (proc / "meminfo").write_text(f"MemTotal: {64 * 1024 ** 2} kB\nMemAvailable: {3 * 1024 ** 2} kB\n", encoding="utf-8")
        with mock.patch.dict(os.environ, {"FORGE_CGROUP": str(self.cg), "FORGE_PROC": str(proc)}):
            self.assertEqual(self.apoio.limites_do_cgroup()[0], 64.0)  # sem o MemAvailable, a folga forjada passaria
            memoria = agentes.medir()[1]
        self.assertEqual(memoria, 3.0)

    def test_sem_memory_stat_vale_a_conta_antiga_sem_desconto(self):
        self.montar(None)
        self.assertAlmostEqual(self.livre(), 0.2, places=2)

    def test_sem_memory_max_nao_ha_folga(self):
        self.montar({"anon": gb(2.7), "kernel": gb(3.8)}, maximo="max")
        self.assertEqual(self.apoio.limites_do_cgroup(self.cg)[:2], (None, None))


if __name__ == "__main__":
    unittest.main()
