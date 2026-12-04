"""E1.272 (O7): `agentes.medir` lê o cgroup v2 do container (cpu.stat, memory.max e memory.current), não o /proc do servidor."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "hooks"))
import agentes  # noqa: E402
import pesado  # noqa: E402

GB = 1024 ** 3


class MedidaDoCgroup(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.cg, self.proc = Path(self.tmp.name, "cg"), Path(self.tmp.name, "proc")
        self.cg.mkdir()
        self.proc.mkdir()
        (self.proc / "loadavg").write_text("99.0 99.0 99.0 1/1 1\n", encoding="utf-8")  # o servidor: nunca deve valer
        (self.proc / "meminfo").write_text("MemTotal: 999999999 kB\nMemAvailable: 999999999 kB\n", encoding="utf-8")
        env = mock.patch.dict(os.environ, {"FORGE_CGROUP": str(self.cg), "FORGE_PROC": str(self.proc)})
        env.start()
        self.addCleanup(env.stop)
        agentes._THROTTLED.clear()

    def cgroup(self, usado_gb=1, limite_gb=8, throttled=0):
        (self.cg / "memory.max").write_text(f"{limite_gb * GB}\n", encoding="utf-8")
        (self.cg / "memory.current").write_text(f"{usado_gb * GB}\n", encoding="utf-8")
        (self.cg / "cpu.max").write_text("200000 100000\n", encoding="utf-8")
        (self.cg / "cpu.stat").write_text(f"usage_usec 1\nnr_periods 9\nnr_throttled {throttled}\n", encoding="utf-8")

    def test_memoria_e_limite_menos_uso_sem_ler_o_servidor(self):
        self.cgroup(usado_gb=3, limite_gb=8)
        carga, memoria, total = agentes.medir()
        self.assertEqual((memoria, total), (5.0, 8.0))
        self.assertEqual(carga, 0.0, "sem leitura anterior de cpu.stat, sem aperto; o load 99 do servidor não vale")

    def test_aperto_e_nr_throttled_subindo_entre_duas_leituras(self):
        self.cgroup(throttled=4)
        agentes.medir()
        self.assertEqual(agentes.medir()[0], 0.0, "mesmo nr_throttled: sem aperto")
        self.cgroup(throttled=9)
        self.assertEqual(agentes.medir()[0], 2.0, "subiu: carga cheia, o limite de 2 núcleos de cpu.max")

    def test_livre_exige_folga_de_3_gb_acima_do_piso(self):
        self.cgroup(usado_gb=3, limite_gb=8)  # 5 GB livres = piso 2 + folga 3
        self.assertTrue(pesado.livre(vivas=1, nproc=2))
        self.cgroup(usado_gb=3.5, limite_gb=8)
        self.assertFalse(pesado.livre(vivas=1, nproc=2))
        self.cgroup(usado_gb=1, limite_gb=8, throttled=1)
        pesado.livre(vivas=1, nproc=2)
        self.cgroup(usado_gb=1, limite_gb=8, throttled=2)
        self.assertFalse(pesado.livre(vivas=1, nproc=2), "estrangulado: espera")

    def test_sem_cgroup_legivel_cai_no_proc(self):
        (self.proc / "loadavg").write_text("1.5 0 0 1/1 1\n", encoding="utf-8")
        (self.proc / "meminfo").write_text("MemTotal: 16777216 kB\nMemAvailable: 8388608 kB\n", encoding="utf-8")
        self.assertEqual(agentes.medir(), (1.5, 8.0, 16.0))

    def test_cgroup_sem_limite_de_memoria_cai_no_proc(self):
        (self.cg / "memory.max").write_text("max\n", encoding="utf-8")
        (self.proc / "loadavg").write_text("2.5 0 0 1/1 1\n", encoding="utf-8")
        self.assertEqual(agentes.medir()[0], 2.5)

    def test_simulado_sem_forge_cgroup_nao_le_o_real(self):
        with mock.patch.dict(os.environ):
            os.environ.pop("FORGE_CGROUP")
            with mock.patch.object(Path, "read_text", return_value="nr_throttled 1\n"):
                agentes.aperto_da_cpu(simulado=True)
                self.assertEqual(agentes._THROTTLED, [], "simulado sem FORGE_CGROUP não lê cgroup nenhum")

    def test_raiz_padrao_e_sys_fs_cgroup(self):
        lidos = []

        def ler(caminho, **_):
            lidos.append(str(caminho))
            return "nr_throttled 1\n"
        with mock.patch.dict(os.environ):
            os.environ.pop("FORGE_CGROUP")
            with mock.patch.object(Path, "read_text", ler):
                agentes.aperto_da_cpu()
        self.assertEqual(lidos, ["/sys/fs/cgroup/cpu.stat"])

    def test_aviso_sem_cgroup_uma_vez(self):
        import contextlib
        import io
        agentes._AVISADO.clear()
        self.addCleanup(agentes._AVISADO.clear)
        err = io.StringIO()
        with mock.patch.object(agentes, "limites_do_cgroup", return_value=(None, None, None)), contextlib.redirect_stderr(err):
            agentes.medir(Path("/proc"))
            agentes.medir(Path("/proc"))
            self.assertEqual(err.getvalue().count("sem cgroup v2 legível"), 1)
            agentes.medir(self.proc)
        self.assertEqual(err.getvalue().count("sem cgroup v2 legível"), 1)


if __name__ == "__main__":
    unittest.main()
