"""O7-SEMAFORO-PESADO (PR1): `pesado.livre` admite pela carga e pela memória, ou quando não há vez viva."""
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "hooks"))
import pesado  # noqa: E402

GB_KB = 1024 * 1024


class Livre(unittest.TestCase):
    def proc(self, carga, gb):
        pasta = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, pasta, True)
        if carga is not None:
            (pasta / "loadavg").write_text(f"{carga} 0.5 0.5 1/100 1\n", encoding="utf-8")
        if gb is not None:
            kb = int(gb * GB_KB)
            (pasta / "meminfo").write_text(f"MemTotal: {32 * GB_KB} kB\nMemAvailable: {kb} kB\n", encoding="utf-8")
        return pasta

    def test_sem_vez_viva_admite_mesmo_com_a_maquina_cheia(self):
        self.assertTrue(pesado.livre(self.proc(40.0, 0.5), vivas=0, nproc=12))

    def test_sem_medida_e_sem_vez_viva_admite(self):
        self.assertTrue(pesado.livre(self.proc(None, None), vivas=0, nproc=12))

    def test_ociosa_com_vez_viva_admite(self):
        self.assertTrue(pesado.livre(self.proc(2.83, 18.0), vivas=2, nproc=12))

    def test_carga_no_limite_espera(self):
        self.assertFalse(pesado.livre(self.proc(9.0, 18.0), vivas=1, nproc=12))  # 9/12 = 0.75, não abaixo
        self.assertTrue(pesado.livre(self.proc(8.99, 18.0), vivas=1, nproc=12))

    def test_memoria_no_piso_mais_folga_admite_e_abaixo_espera(self):
        self.assertTrue(pesado.livre(self.proc(1.0, 4.1), vivas=1, nproc=12))  # E1.590 (decisão 05/12 18:26): 4 GB livres no total, não somados ao piso
        self.assertFalse(pesado.livre(self.proc(1.0, 3.9), vivas=1, nproc=12))

    def test_piso_do_projeto_maior_que_a_folga_continua_valendo(self):
        self.assertFalse(pesado.livre(self.proc(1.0, 4.9), vivas=1, nproc=12, piso=5))
        self.assertTrue(pesado.livre(self.proc(1.0, 5.1), vivas=1, nproc=12, piso=5))

    def test_carga_alta_com_memoria_sobrando_espera(self):
        self.assertFalse(pesado.livre(self.proc(37.0, 18.0), vivas=1, nproc=12))

    def test_a_carga_e_por_nucleo(self):
        self.assertTrue(pesado.livre(self.proc(10.0, 18.0), vivas=1, nproc=16))
        self.assertFalse(pesado.livre(self.proc(10.0, 18.0), vivas=1, nproc=12))

    def test_sem_medida_com_vez_viva_espera(self):
        self.assertFalse(pesado.livre(self.proc(None, 18.0), vivas=1, nproc=12))
        self.assertFalse(pesado.livre(self.proc(1.0, None), vivas=1, nproc=12))
        self.assertFalse(pesado.livre(self.proc(1.0, 18.0), vivas=1, nproc=0))

    def test_nproc_omitido_usa_o_nucleos_do_ambiente(self):
        proc = self.proc(10.0, 18.0)
        with mock.patch.dict(os.environ, {"FORGE_NPROC": "16"}):
            self.assertTrue(pesado.livre(proc, vivas=1))  # 10/16 < 0.75
        with mock.patch.dict(os.environ, {"FORGE_NPROC": "12"}):
            self.assertFalse(pesado.livre(proc, vivas=1))  # 10/12 >= 0.75


if __name__ == "__main__":
    unittest.main()
