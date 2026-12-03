"""E14.1478 (CONTAINER-CAI): o piso de memória e o núcleo contado leem o limite do container (cgroup v2), com o nó de reserva."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "hooks"))
sys.path.insert(0, str(RAIZ / "tests"))
import agentes  # noqa: E402
from test_agentes_clone import montar_proc  # noqa: E402

GIB = 1024 ** 3


def cgroup(pasta, maximo=str(12 * GIB), atual=str(11 * GIB), cpu="400000 100000", cache=0):
    """cgroup v2 simulado em `pasta`; None num campo não cria o arquivo."""
    pasta.mkdir(parents=True, exist_ok=True)
    for nome, valor in (("memory.max", maximo), ("memory.current", atual), ("cpu.max", cpu),
                        ("memory.stat", f"anon 1\ninactive_file {cache}\n")):
        if valor is not None:
            (pasta / nome).write_text(valor + "\n")
    return pasta


class PisoPeloCgroup(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(mock.patch.stopall)
        self.proc = montar_proc(self.tmp)  # nó: o que o /proc simulado dá (muita memória livre)

    def medir(self, **cg):
        env = {"FORGE_CGROUP": str(cgroup(self.tmp / "cg", **cg))}
        with mock.patch.dict(os.environ, env):
            return agentes.medir(self.proc)

    def test_livre_do_container_vale_quando_menor_que_a_do_no(self):
        _, no, _ = agentes.medir(self.proc)
        _, memoria, total = self.medir()  # 12 GiB de limite, 11 em uso: 1 GiB livre
        self.assertAlmostEqual(memoria, 1.0, places=2)
        self.assertAlmostEqual(total, 12.0, places=2)
        self.assertGreater(no, 2.0)
        self.assertTrue(agentes.carga_alta(None, memoria, total, 4))  # 1 GiB <= piso de 2 GB: trava

    def test_cache_de_arquivo_inativo_nao_conta_como_uso(self):
        _, memoria, _ = self.medir(cache=str(5 * GIB))
        self.assertAlmostEqual(memoria, 6.0, places=2)

    def test_sem_limite_ou_ilegivel_cai_no_no(self):
        no = agentes.medir(self.proc)
        for maximo in ("max", "lixo", None):
            self.assertEqual(self.medir(maximo=maximo), no, maximo)

    def test_cpu_max_limita_os_nucleos_e_max_nao(self):
        env = {"FORGE_PROC": str(self.proc), "FORGE_CGROUP": str(cgroup(self.tmp / "cg"))}
        with mock.patch.dict(os.environ, env), mock.patch.object(os, "sched_getaffinity", return_value=set(range(12))):
            self.assertEqual(agentes.nucleos(), 4)
            cgroup(self.tmp / "cg", cpu="max 100000")
            self.assertEqual(agentes.nucleos(), 12)

    def test_proc_simulado_ignora_o_cgroup_real(self):
        with mock.patch.dict(os.environ, {"FORGE_PROC": str(self.proc)}):
            self.assertEqual(agentes.limites_do_cgroup(True), (None, None, None))

    def test_linha_extra_no_memory_stat_nao_derruba_o_limite(self):
        pasta = cgroup(self.tmp / "cg", cache=str(5 * GIB))
        with (pasta / "memory.stat").open("a") as f:
            f.write("campo com tres\n")
        with mock.patch.dict(os.environ, {"FORGE_CGROUP": str(pasta)}):
            _, memoria, _ = agentes.medir(self.proc)
        self.assertAlmostEqual(memoria, 6.0, places=2)

    def test_medir_com_proc_simulado_pede_cgroup_simulado(self):
        with mock.patch.object(agentes, "limites_do_cgroup", return_value=(None, None, None)) as lim:
            agentes.medir(self.proc)
        lim.assert_called_once_with(True)


class SuiteParalelaPeloCgroup(unittest.TestCase):
    def test_medir_carga_e_nucleos_leem_o_container(self):
        from test_suite_paralela import carregar
        paralela = carregar()
        tmp = Path(tempfile.mkdtemp())
        with mock.patch.dict(os.environ, {"FORGE_CGROUP": str(cgroup(tmp))}):
            _, memoria, total = paralela.medir_carga()
            with mock.patch.object(os, "cpu_count", return_value=12):
                self.assertEqual(paralela.nucleos(), 4)
        self.assertLessEqual(memoria, 1.01)
        self.assertAlmostEqual(total, 12.0, places=2)

    def test_sem_nucleos_do_no_devolve_none_e_sem_limite_cai_no_no(self):
        from test_suite_paralela import carregar
        paralela = carregar()
        tmp = Path(tempfile.mkdtemp())
        with mock.patch.dict(os.environ, {"FORGE_CGROUP": str(cgroup(tmp, maximo="max"))}):
            with mock.patch.object(os, "cpu_count", return_value=None):
                self.assertIsNone(paralela.nucleos())
            _, memoria, total = paralela.medir_carga()  # sem limite: o nó, sem TypeError
        self.assertGreater(total, 0)


if __name__ == "__main__":
    unittest.main()
