"""E1.590 (PESADO-LIMIAR-DIVERGE-DA-DECISAO): `pesado.livre` usa os limiares da DECISÃO DO DONO de 05/12 18:26
(docs/pedidos/v049.md, resposta 1c à pergunta de 18:18): espera com memória livre abaixo de 4 GB e a carga medida como
hoje (aperto de CPU no cgroup, sem o loadavg do servidor; no /proc sem cgroup, load1/nproc abaixo de CARGA_MAXIMA)."""
import os
import shutil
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
GB_KB = 1024 * 1024


class LimiarDaDecisaoNoProc(unittest.TestCase):
    """Sem cgroup (FORGE_CGROUP vazio): a medida do /proc simulado."""

    def setUp(self):
        env = mock.patch.dict(os.environ, {"FORGE_CGROUP": ""})
        env.start()
        self.addCleanup(env.stop)

    def proc(self, carga, gb):
        pasta = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, pasta, True)
        (pasta / "loadavg").write_text(f"{carga} 0.5 0.5 1/100 1\n", encoding="utf-8")
        (pasta / "meminfo").write_text(f"MemTotal: {32 * GB_KB} kB\nMemAvailable: {int(gb * GB_KB)} kB\n", encoding="utf-8")
        return pasta

    def test_a_folga_e_4_gb(self):
        self.assertEqual(pesado.FOLGA_GB, 4.0)

    def test_abaixo_de_4_gb_espera(self):
        self.assertFalse(pesado.livre(self.proc(1.0, 3.9), vivas=1, nproc=12))
        self.assertFalse(pesado.livre(self.proc(1.0, 3.0), vivas=1, nproc=12), "os 3 GB de antes não bastam mais")

    def test_4_gb_exatos_admitem(self):
        self.assertTrue(pesado.livre(self.proc(1.0, 4.0), vivas=1, nproc=12))

    def test_piso_do_projeto_maior_que_4_gb_continua_valendo(self):
        self.assertFalse(pesado.livre(self.proc(1.0, 4.9), vivas=1, nproc=12, piso=5))
        self.assertTrue(pesado.livre(self.proc(1.0, 5.0), vivas=1, nproc=12, piso=5))

    def test_a_carga_fica_como_hoje(self):
        self.assertEqual(pesado.CARGA_MAXIMA, 0.75)
        self.assertFalse(pesado.livre(self.proc(9.0, 18.0), vivas=1, nproc=12))  # 9/12 = 0,75, não abaixo
        self.assertTrue(pesado.livre(self.proc(8.99, 18.0), vivas=1, nproc=12))


class LimiarDaDecisaoNoCgroup(unittest.TestCase):
    """No container (cgroup v2): memória é memory.max menos memory.current; carga é o aperto de cpu.stat."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.cg, proc = Path(tmp.name, "cg"), Path(tmp.name, "proc")
        self.cg.mkdir()
        proc.mkdir()
        (proc / "loadavg").write_text("99.0 99.0 99.0 1/1 1\n", encoding="utf-8")  # o servidor: nunca vale
        (proc / "meminfo").write_text("MemTotal: 999999999 kB\nMemAvailable: 999999999 kB\n", encoding="utf-8")
        env = mock.patch.dict(os.environ, {"FORGE_CGROUP": str(self.cg), "FORGE_PROC": str(proc),
                                           "FORGE_MAQUINA": str(Path(tmp.name, "maquina"))})
        env.start()
        self.addCleanup(env.stop)
        agentes._THROTTLED.clear()

    def cgroup(self, usado_gb, throttled=0):
        (self.cg / "memory.max").write_text(f"{8 * GB}\n", encoding="utf-8")
        (self.cg / "memory.current").write_text(f"{int(usado_gb * GB)}\n", encoding="utf-8")
        (self.cg / "cpu.max").write_text("200000 100000\n", encoding="utf-8")
        (self.cg / "cpu.stat").write_text(f"usage_usec 1\nnr_periods 1000\nnr_throttled {throttled}\n", encoding="utf-8")

    def test_3_5_gb_livres_esperam_e_4_gb_admitem(self):
        self.cgroup(usado_gb=4.5)  # 3,5 GB livres
        self.assertFalse(pesado.livre(vivas=1, nproc=2))
        self.cgroup(usado_gb=4)  # 4,0 GB livres
        self.assertTrue(pesado.livre(vivas=1, nproc=2), "o load 99 do servidor não vale")

    def test_aperto_de_cpu_espera_com_memoria_sobrando(self):
        self.cgroup(usado_gb=1, throttled=1)
        pesado.livre(vivas=1, nproc=2)
        self.cgroup(usado_gb=1, throttled=2)
        self.assertFalse(pesado.livre(vivas=1, nproc=2), "estrangulado: espera")


if __name__ == "__main__":
    unittest.main()
