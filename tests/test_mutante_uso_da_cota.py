"""v049 E1.1797 (PR A1 de docs/arquitetura/mutante-carga-e-vez.md): `uso_da_cota_de_cpu` de bin/forge_apoio_testes.py mede
o uso da cota de CPU do cgroup v2 numa janela fixa: Δusage_usec de cpu.stat sobre (Δt × min(cota/período, afinidade)).
Sem medida possível devolve None, nunca 0 (falha fechada): cota max, malformada ou não positiva (S2), contador que volta
ou ausente (S3), relógio parado ou voltando (S4). O denominador é o menor entre a cota e os núcleos de afinidade (X10).
Fixtures em pasta temporária; relógio, espera e afinidade injetados; nada lê /sys/fs/cgroup."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SEGUNDO_US = 1_000_000


def carregar():
    spec = importlib.util.spec_from_file_location("apoio_uso_da_cota", RAIZ / "bin" / "forge_apoio_testes.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class UsoDaCota(unittest.TestCase):
    def setUp(self):
        self.apoio = carregar()
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.cg = Path(pasta.name)
        self.esperas = []

    def stat(self, usage):
        texto = "nr_periods 10\n" + ("" if usage is None else f"usage_usec {usage}\n") + "nr_throttled 3\n"
        (self.cg / "cpu.stat").write_text(texto, encoding="utf-8")

    def medir(self, cpu_max, antes, depois, instantes=(100.0, 103.0), afinidade=12, **extra):
        """cpu.max fixo; cpu.stat com `antes` na 1.ª leitura e `depois` na 2.ª (a espera troca o arquivo)."""
        if cpu_max is not None:
            (self.cg / "cpu.max").write_text(cpu_max, encoding="utf-8")
        self.stat(antes)

        def dormir(segundos):
            self.esperas.append(segundos)
            self.stat(depois)
        relogio = iter(instantes).__next__
        return self.apoio.uso_da_cota_de_cpu(self.cg, dormir=dormir, relogio=relogio, afinidade=afinidade, **extra)

    # caso normal e cota fracionária (M1)
    def test_meia_cota_de_duas_cpus_da_meio(self):
        self.assertAlmostEqual(self.medir("200000 100000\n", 1000, 1000 + 3 * SEGUNDO_US), 0.5)

    def test_cota_fracionaria_nao_arredonda(self):
        # 1.5 CPU, uso de 0.9 × 1.5 CPU em 3 s: com round(1.5) = 2 sairia 0.675
        uso = self.medir("150000 100000\n", 0, int(0.9 * 1.5 * 3 * SEGUNDO_US))
        self.assertAlmostEqual(uso, 0.9)

    def test_janela_padrao_e_de_tres_segundos_e_espera_de_verdade(self):
        self.medir("100000 100000\n", 0, SEGUNDO_US)
        self.assertEqual(self.esperas, [3])
        self.assertEqual(self.apoio.JANELA_DA_COTA_S, 3)

    # X10: denominador min(cota, afinidade)
    def test_cpuset_de_dois_nucleos_com_cota_de_quatro_cheio_da_um(self):
        uso = self.medir("400000 100000\n", 0, 2 * 3 * SEGUNDO_US, afinidade=2)
        self.assertAlmostEqual(uso, 1.0)

    def test_afinidade_maior_que_a_cota_nao_muda_a_conta(self):
        uso = self.medir("400000 100000\n", 0, 2 * 3 * SEGUNDO_US, afinidade=12)
        self.assertAlmostEqual(uso, 0.5)

    # S2: sem cota numérica positiva, None (nunca 0.0)
    def test_cota_max_malformada_ou_nao_positiva_da_none(self):
        for texto in ("max 100000\n", "abc\n", "0 100000\n", "100000 0\n", "-1 100000\n", "100000 -1\n", "", "200000\n"):
            with self.subTest(cpu_max=texto):
                self.esperas.clear()
                self.assertIsNone(self.medir(texto, 0, 3 * SEGUNDO_US))

    def test_sem_cpu_max_da_none(self):
        self.assertIsNone(self.medir(None, 0, 3 * SEGUNDO_US))

    def test_sem_cpu_stat_da_none(self):
        (self.cg / "cpu.max").write_text("200000 100000\n", encoding="utf-8")
        relogio = iter((100.0, 103.0)).__next__
        self.assertIsNone(self.apoio.uso_da_cota_de_cpu(self.cg, dormir=lambda s: None, relogio=relogio, afinidade=12))

    def test_cpu_stat_ilegivel_da_none(self):
        (self.cg / "cpu.max").write_text("200000 100000\n", encoding="utf-8")
        (self.cg / "cpu.stat").mkdir()
        relogio = iter((100.0, 103.0)).__next__
        self.assertIsNone(self.apoio.uso_da_cota_de_cpu(self.cg, dormir=lambda s: None, relogio=relogio, afinidade=12))

    # S3: contador que volta, ausente ou negativo
    def test_contador_que_volta_da_none(self):
        self.assertIsNone(self.medir("200000 100000\n", 500, 400))

    def test_usage_ausente_na_primeira_leitura_da_none(self):
        self.assertIsNone(self.medir("200000 100000\n", None, 3 * SEGUNDO_US))

    def test_usage_ausente_na_segunda_leitura_da_none(self):
        self.assertIsNone(self.medir("200000 100000\n", 500, None))

    def test_usage_nao_inteiro_da_none(self):
        self.assertIsNone(self.medir("200000 100000\n", "abc", 3 * SEGUNDO_US))

    def test_usage_negativo_da_none(self):
        self.assertIsNone(self.medir("200000 100000\n", -1, 3 * SEGUNDO_US))

    # S4: relógio parado ou voltando
    def test_relogio_parado_da_none(self):
        self.assertIsNone(self.medir("200000 100000\n", 0, 3 * SEGUNDO_US, instantes=(100.0, 100.0)))

    def test_relogio_voltando_da_none(self):
        self.assertIsNone(self.medir("200000 100000\n", 0, 3 * SEGUNDO_US, instantes=(100.0, 99.0)))


if __name__ == "__main__":
    unittest.main()
