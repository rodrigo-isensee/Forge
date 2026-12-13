"""v049 E1.1797 (PR A1 de docs/arquitetura/mutante-carga-e-vez.md): `uso_da_cota_de_cpu` de bin/forge_apoio_testes.py mede
o uso da cota de CPU do cgroup v2 numa janela fixa: Δusage_usec de cpu.stat sobre (Δt × min(cota/período, afinidade)).
Sem medida possível devolve None, nunca 0 (falha fechada): cota max, malformada ou não positiva (S2), contador que volta
ou ausente (S3), relógio parado ou voltando (S4). O denominador é o menor entre a cota e os núcleos de afinidade (X10).
Fixtures em pasta temporária; relógio, espera e afinidade injetados; nada lê /sys/fs/cgroup. Exceção da medida e
resultado que não é número viram falha por asserção (`chamar`, `quase`): o mutante morre por asserção, não por erro
(E1.1846)."""
import importlib.util
import os
import tempfile
import unittest
from unittest import mock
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
        self.extra = ""

    def chamar(self, funcao, *args, **kwargs):
        """A chamada sob teste; exceção nela é falha por asserção, nunca erro do teste (E1.1846)."""
        try:
            return funcao(*args, **kwargs)
        except Exception as erro:  # noqa: BLE001 - qualquer exceção da medida é o defeito que o teste prova
            self.fail(f"{funcao.__name__} levantou {type(erro).__name__}: {erro}")

    def quase(self, uso, esperado):
        """Uso numérico perto do esperado; None ou outro tipo falha por asserção antes da conta (E1.1846)."""
        self.assertIsInstance(uso, float)
        self.assertAlmostEqual(uso, esperado)

    def stat(self, usage):
        texto = "nr_periods 10\n" + ("" if usage is None else f"usage_usec {usage}\n") + "nr_throttled 3\n" + self.extra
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
        return self.chamar(self.apoio.uso_da_cota_de_cpu, self.cg, dormir=dormir, relogio=relogio, afinidade=afinidade,
                           **extra)

    # caso normal e cota fracionária (M1)
    def test_meia_cota_de_duas_cpus_da_meio(self):
        self.quase(self.medir("200000 100000\n", 1000, 1000 + 3 * SEGUNDO_US), 0.5)

    def test_cota_fracionaria_nao_arredonda(self):
        # 1.5 CPU, uso de 0.9 × 1.5 CPU em 3 s: com round(1.5) = 2 sairia 0.675
        uso = self.medir("150000 100000\n", 0, int(0.9 * 1.5 * 3 * SEGUNDO_US))
        self.quase(uso, 0.9)

    def test_janela_padrao_e_de_tres_segundos_e_espera_de_verdade(self):
        self.medir("100000 100000\n", 0, SEGUNDO_US)
        self.assertEqual(self.esperas, [3])
        self.assertEqual(self.apoio.JANELA_DA_COTA_S, 3)

    def test_linha_com_outro_formato_no_cpu_stat_nao_tira_a_medida(self):
        self.extra = "campo_novo 1 2\n"
        self.quase(self.medir("200000 100000\n", 0, 3 * SEGUNDO_US), 0.5)

    # raiz: a explícita, senão FORGE_CGROUP, senão /sys/fs/cgroup
    def test_sem_raiz_le_o_forge_cgroup(self):
        (self.cg / "cpu.max").write_text("200000 100000\n", encoding="utf-8")
        self.stat(0)
        relogio = iter((100.0, 103.0)).__next__
        with mock.patch.dict(os.environ, {"FORGE_CGROUP": str(self.cg)}):
            uso = self.chamar(self.apoio.uso_da_cota_de_cpu, dormir=lambda s: self.stat(3 * SEGUNDO_US), relogio=relogio,
                              afinidade=12)
        self.quase(uso, 0.5)

    def test_raiz_explicita_vale_sobre_o_forge_cgroup(self):
        with tempfile.TemporaryDirectory() as vazia, mock.patch.dict(os.environ, {"FORGE_CGROUP": vazia}):
            self.quase(self.medir("200000 100000\n", 0, 3 * SEGUNDO_US), 0.5)

    def test_sem_raiz_nem_forge_cgroup_le_o_cgroup_do_sistema(self):
        (self.cg / "cpu.max").write_text("200000 100000\n", encoding="utf-8")
        self.stat(0)
        vistos, real = [], self.apoio.Path

        def caminho(texto):  # o caminho pedido fica registrado; a leitura vai à fixture, nunca ao cgroup real
            vistos.append(str(texto))
            return real(self.cg)
        relogio = iter((100.0, 103.0)).__next__
        with mock.patch.dict(os.environ), mock.patch.object(self.apoio, "Path", caminho):
            os.environ.pop("FORGE_CGROUP", None)
            uso = self.chamar(self.apoio.uso_da_cota_de_cpu, dormir=lambda s: self.stat(3 * SEGUNDO_US), relogio=relogio,
                              afinidade=12)
        self.assertEqual(vistos, ["/sys/fs/cgroup"])
        self.quase(uso, 0.5)

    # X10: denominador min(cota, afinidade)
    def test_cpuset_de_dois_nucleos_com_cota_de_quatro_cheio_da_um(self):
        uso = self.medir("400000 100000\n", 0, 2 * 3 * SEGUNDO_US, afinidade=2)
        self.quase(uso, 1.0)

    def test_sem_afinidade_injetada_le_a_do_processo(self):
        with mock.patch.object(self.apoio.os, "sched_getaffinity", return_value={0, 1}, create=True):
            uso = self.medir("400000 100000\n", 0, 2 * 3 * SEGUNDO_US, afinidade=None)
        self.quase(uso, 1.0)

    def test_afinidade_maior_que_a_cota_nao_muda_a_conta(self):
        uso = self.medir("400000 100000\n", 0, 2 * 3 * SEGUNDO_US, afinidade=12)
        self.quase(uso, 0.5)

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
        uso = self.chamar(self.apoio.uso_da_cota_de_cpu, self.cg, dormir=lambda s: None, relogio=relogio, afinidade=12)
        self.assertIsNone(uso)

    def test_cpu_stat_ilegivel_da_none(self):
        (self.cg / "cpu.max").write_text("200000 100000\n", encoding="utf-8")
        (self.cg / "cpu.stat").mkdir()
        relogio = iter((100.0, 103.0)).__next__
        uso = self.chamar(self.apoio.uso_da_cota_de_cpu, self.cg, dormir=lambda s: None, relogio=relogio, afinidade=12)
        self.assertIsNone(uso)

    # limites_do_cgroup: sem cota numérica positiva, os núcleos ficam None (o chamador cai no nó)
    def test_limites_sem_cota_da_nucleos_none(self):
        for texto in ("max 100000\n", "", "200000\n", "0 100000\n", None):
            with self.subTest(cpu_max=texto):
                (self.cg / "cpu.max").unlink(missing_ok=True)
                if texto is not None:
                    (self.cg / "cpu.max").write_text(texto, encoding="utf-8")
                self.assertIsNone(self.chamar(self.apoio.limites_do_cgroup, self.cg)[2])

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

    # E1.1864: valores fora da faixa do kernel (só um FORGE_CGROUP forjado chega lá) dão None, nunca exceção
    def test_periodo_enorme_da_none(self):
        """S1 · cpu.max "1 1" seguido de 400 zeros, cpu.stat 0 e 3000000, afinidade 4 · espera: None"""
        cpu_max = "1 1" + "0" * 400 + "\n"
        self.assertIsNone(self.medir(cpu_max, 0, 3000000, afinidade=4))
        (self.cg / "cpu.max").write_text(cpu_max, encoding="utf-8")
        self.assertIsNone(self.chamar(self.apoio.limites_do_cgroup, self.cg)[2])

    def test_cota_enorme_da_none_nas_duas_funcoes(self):
        """S2 · cpu.max "1" seguido de 400 zeros e " 1", mesmo cpu.stat · espera: None nas duas funções"""
        cpu_max = "1" + "0" * 400 + " 1\n"
        self.assertIsNone(self.medir(cpu_max, 0, 3000000, afinidade=4))
        (self.cg / "cpu.max").write_text(cpu_max, encoding="utf-8")
        self.assertIsNone(self.chamar(self.apoio.limites_do_cgroup, self.cg)[2])

    def test_usage_enorme_da_none(self):
        """S3 · cpu.max "200000 100000", cpu.stat usage_usec 0 e depois "1" seguido de 400 zeros · espera: None"""
        self.assertIsNone(self.medir("200000 100000\n", 0, "1" + "0" * 400))


if __name__ == "__main__":
    unittest.main()
