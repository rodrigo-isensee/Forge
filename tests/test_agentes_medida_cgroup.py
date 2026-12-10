"""E1.272 (O7): `agentes.medir` lê o cgroup v2 do container (cpu.stat, memory.max e memory.current), não o /proc do servidor."""
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "hooks"))
import agentes  # noqa: E402
import pesado  # noqa: E402

GB = 1024 ** 3


class TempoSoDoAgentes:
    """E1.1341: o `time` visto só por hooks/agentes.py; o sleep é o simulado e o resto delega ao time real.

    Trocar `agentes.time.sleep` trocaria o `time.sleep` do processo inteiro e contaria o sleep de outros testes."""

    def __init__(self, sleep):
        self.sleep = sleep

    def __getattr__(self, nome):
        return getattr(time, nome)


class MedidaDoCgroup(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.cg, self.proc = Path(self.tmp.name, "cg"), Path(self.tmp.name, "proc")
        self.cg.mkdir()
        self.proc.mkdir()
        (self.proc / "loadavg").write_text("99.0 99.0 99.0 1/1 1\n", encoding="utf-8")  # o servidor: nunca deve valer
        (self.proc / "meminfo").write_text("MemTotal: 999999999 kB\nMemAvailable: 999999999 kB\n", encoding="utf-8")
        self.maq = Path(self.tmp.name, "maquina")
        env = mock.patch.dict(os.environ, {"FORGE_CGROUP": str(self.cg), "FORGE_PROC": str(self.proc), "FORGE_MAQUINA": str(self.maq)})
        env.start()
        self.addCleanup(env.stop)
        agentes._THROTTLED.clear()
        self.entre_instantes = lambda: None  # E1.1219: o que acontece no cgroup durante a espera entre os dois instantes
        self.sleep = mock.Mock(side_effect=lambda _s: self.entre_instantes())
        espera = mock.patch.object(agentes, "time", TempoSoDoAgentes(self.sleep))
        espera.start()
        self.addCleanup(espera.stop)

    def cgroup(self, usado_gb=1, limite_gb=8, throttled=0, periodos=1000):
        """Bytes inteiros (review A1): f"{3.5 * GB}" gravaria "3758096384.0" e o int() cairia no /proc."""
        (self.cg / "memory.max").write_text(f"{int(limite_gb * GB)}\n", encoding="utf-8")
        (self.cg / "memory.current").write_text(f"{int(usado_gb * GB)}\n", encoding="utf-8")
        (self.cg / "cpu.max").write_text("200000 100000\n", encoding="utf-8")
        self.cpu_stat(throttled, periodos)

    def cpu_stat(self, throttled=0, periodos=1000):
        (self.cg / "cpu.stat").write_text(f"usage_usec 1\nnr_periods {periodos}\nnr_throttled {throttled}\n", encoding="utf-8")

    def processo_novo(self):
        agentes._THROTTLED.clear()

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

    def test_livre_exige_folga_de_4_gb_no_total(self):
        self.cgroup(usado_gb=4, limite_gb=8)  # 4 GB livres no total (E1.590, decisão 05/12 18:26), não piso 2 + folga 4
        self.assertTrue(pesado.livre(vivas=1, nproc=2))
        self.cgroup(usado_gb=4.1, limite_gb=8)
        self.assertFalse(pesado.livre(vivas=1, nproc=2))
        self.cgroup(usado_gb=1, limite_gb=8, throttled=1)
        pesado.livre(vivas=1, nproc=2)
        self.cgroup(usado_gb=1, limite_gb=8, throttled=2)
        self.assertFalse(pesado.livre(vivas=1, nproc=2), "estrangulado: espera")

    def test_fronteira_da_folga_3_gb_livres_com_bytes_inteiros(self):  # nome da folga antiga mantido (catraca); a folga é 4 GB (E1.590)
        self.cgroup(usado_gb=3.9, limite_gb=8)  # 4,1 GB livres
        self.assertAlmostEqual(agentes.medir()[1], 4.1, places=3, msg="lê o cgroup, não cai no /proc")
        self.assertTrue(pesado.livre(vivas=1, nproc=2))
        self.cgroup(usado_gb=4.1, limite_gb=8)  # 3,9 GB livres
        self.assertFalse(pesado.livre(vivas=1, nproc=2))

    def test_com_4_5_gb_livres_a_folga_e_4_e_nao_6(self):
        self.cgroup(usado_gb=3.5, limite_gb=8)  # review A1: 4,5 GB livres; piso 2 + folga 4 somados esperariam
        self.assertEqual(agentes.medir(), (0.0, 4.5, 8.0), "o load 99 do servidor não vale")
        self.assertTrue(pesado.livre(vivas=1, nproc=2))

    def test_fronteira_exata_3_gb_e_piso_exato_admitem(self):  # nome da folga antiga mantido (catraca); a folga é 4 GB (E1.590)
        self.cgroup(usado_gb=4, limite_gb=8)  # 4,0 GB livres: >= admite (QA A1)
        self.assertTrue(pesado.livre(vivas=1, nproc=2))
        self.cgroup(usado_gb=3, limite_gb=8)  # 5,0 GB livres com piso 5
        self.assertTrue(pesado.livre(vivas=1, nproc=2, piso=5))

    def test_aperto_no_mesmo_processo_nao_depende_do_arquivo(self):
        self.cgroup(throttled=4)
        agentes.medir()
        for f in self.maq.glob("cpu-anterior.json"):
            f.unlink()
        self.cgroup(throttled=9)
        self.assertEqual(agentes.medir()[0], 2.0)

    def test_aperto_vale_em_processo_novo_pela_leitura_gravada(self):
        self.cgroup(usado_gb=1, limite_gb=12, throttled=5)
        agentes.medir()
        self.processo_novo()
        self.cgroup(usado_gb=1, limite_gb=12, throttled=90)
        self.assertEqual(agentes.medir()[0], 2.0)
        self.processo_novo()
        self.cgroup(usado_gb=1, limite_gb=12, throttled=200)
        self.assertFalse(pesado.livre(vivas=1, nproc=2), "processo novo, nr_throttled subiu desde o gravado")

    def test_leitura_gravada_velha_nao_serve_de_base(self):
        self.cgroup(usado_gb=1, limite_gb=12, throttled=5)
        agentes.medir()
        self.processo_novo()
        self.cgroup(usado_gb=1, limite_gb=12, throttled=90)
        with mock.patch.object(agentes.time, "time", return_value=agentes.time.time() + agentes.CPU_VALIDADE_S + 1):
            self.assertEqual(agentes.medir()[0], 0.0, "base velha: dois instantes no processo, sem subida")

    def test_sem_base_a_razao_de_estrangulamento_pesa(self):
        self.cgroup(usado_gb=2, limite_gb=12, throttled=999, periodos=1000)  # processo novo, nada gravado
        (self.cg / "cpu.max").write_text("400000 100000\n", encoding="utf-8")  # 4 núcleos (S2 do review)
        self.entre_instantes = lambda: self.cpu_stat(throttled=1005, periodos=1010)
        self.assertEqual(agentes.medir()[0], 4.0, "E1.1219: carga real (subiu entre os dois instantes) segue estrangulada")
        self.processo_novo()
        (self.maq / "cpu-anterior.json").unlink()
        self.entre_instantes = lambda: self.cpu_stat(throttled=1010, periodos=1020)
        self.assertFalse(pesado.livre(vivas=1, nproc=4), "S2 do review: a CPU pesa na decisão")

    def test_sem_base_a_razao_acumulada_alta_sem_subida_nao_estrangula(self):
        """E1.1219 (DEFEITO-MUTANTE-CARGA-ACUMULADA): 620/1000 acumulado desde o início do cgroup, máquina parada agora."""
        self.cgroup(usado_gb=2, limite_gb=12, throttled=620, periodos=1000)
        self.entre_instantes = lambda: self.cpu_stat(throttled=620, periodos=1010)  # os períodos andam; o aperto, não
        self.assertEqual(agentes.medir()[0], 0.0, "a razão acumulada não prende em estrangulado")
        self.assertEqual(len(self.sleep.call_args_list), 1, "sem base: um segundo instante no próprio processo")
        self.assertTrue(0.5 <= self.sleep.call_args.args[0] <= 2, "cerca de 1 s entre os instantes")

    def test_sleep_de_outro_lugar_no_processo_nao_conta(self):
        """E1.1341: um time.sleep real fora de hooks/agentes.py, antes e durante a medida, não entra na contagem."""
        time.sleep(0)
        self.sleep.assert_not_called()
        self.cgroup(usado_gb=2, limite_gb=12, throttled=620, periodos=1000)
        self.entre_instantes = lambda: (time.sleep(0), self.cpu_stat(throttled=620, periodos=1010))
        agentes.medir()
        self.assertEqual(len(self.sleep.call_args_list), 1, "só o sleep de agentes.medir conta")

    def test_sem_base_cpu_stat_ilegivel_no_segundo_instante_nao_mede(self):
        self.cgroup(usado_gb=1, limite_gb=12, throttled=5)
        self.entre_instantes = lambda: (self.cg / "cpu.stat").unlink()
        with mock.patch.object(agentes, "_AVISADO", [1]):
            self.assertEqual(agentes.medir(), (None, 11.0, 12.0), "carga não medida, nunca 0")

    def test_com_base_valida_nao_espera_o_segundo_instante(self):
        self.cgroup(usado_gb=1, limite_gb=12, throttled=5)
        agentes.medir()
        self.sleep.reset_mock()
        self.processo_novo()
        self.assertEqual(agentes.medir()[0], 0.0)
        self.sleep.assert_not_called()

    def test_sem_nr_throttled_avisa_uma_linha_e_nao_mede_a_carga(self):
        import contextlib
        import io
        agentes._AVISADO.clear()
        self.addCleanup(agentes._AVISADO.clear)
        self.cgroup(usado_gb=1, limite_gb=12)
        (self.cg / "cpu.stat").unlink()
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertEqual(agentes.medir(), (None, 11.0, 12.0), "carga não medida, nunca 0")
            self.assertFalse(pesado.livre(vivas=1, nproc=2), "recusa")
        self.assertEqual(len(err.getvalue().strip().splitlines()), 1)
        self.assertIn("nr_throttled", err.getvalue())

    def test_forge_cgroup_so_aperta_a_memoria(self):
        (self.proc / "meminfo").write_text("MemTotal: 16777216 kB\nMemAvailable: 2097152 kB\n", encoding="utf-8")  # o nó: 2 GB
        self.cgroup(usado_gb=1, limite_gb=12)  # o container diria 11 GB
        self.assertEqual(agentes.medir()[1], 2.0)

    def test_forge_cgroup_entra_na_lista_de_escapes(self):
        texto = (RAIZ / "hooks" / "agentes.py").read_text(encoding="utf-8")
        self.assertIn('("FORGE_NPROC", "FORGE_PROC", "FORGE_CGROUP")', texto)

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
        self.assertEqual(set(lidos), {"/sys/fs/cgroup/cpu.stat"})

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
