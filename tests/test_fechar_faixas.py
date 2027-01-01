"""N-FECHAR-a, A3: teto e piso das esperas de `bin/forge-fechar`, recusados antes do passo 1.

Reaproveita o ambiente de `test_fechar.Fechar` (repositório temporário, `gh` e `forge-check` falsos) sem herdar os testes dele.
"""
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)
from apoio_locale import exigir_locale  # noqa: E402

# O locale em que o `[0-9]` do bash casa dígito de outra escrita (en_US.UTF-8) e o C, em que não casa (E1.646).
LOCALES = ("en_US.UTF-8", "C")


class FecharFaixas(unittest.TestCase):
    setUp = base.Fechar.setUp
    tearDown = base.Fechar.tearDown
    git = base.Fechar.git
    fechar = base.Fechar.fechar
    chamadas = base.Fechar.chamadas

    # ---- N-FECHAR-a, A3: teto e piso das esperas, antes de qualquer passo ----
    def recusada_antes_do_passo_1(self, r, trecho):
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn(trecho, r.stderr)
        self.assertEqual(self.chamadas(), [])

    def test_pausa_acima_do_teto_e_recusada_antes_do_passo_1(self):
        for valor in ("31", "99999999999999999999"):
            r = self.fechar("p1", "--ref", "melhoria/x", FORGE_FECHAR_PAUSA=valor)
            self.recusada_antes_do_passo_1(r, "FORGE_FECHAR_PAUSA")
            self.assertIn("a 30", r.stderr)
        r = self.fechar("p1", "--ref", "melhoria/x", FORGE_FECHAR_PAUSA="31", FORGE_FECHAR_INTERVALO="30", FORGE_FECHAR_TESTE="")
        self.assertIn("de 1 a 30", r.stderr)  # a faixa de produção, sem o modo de teste

    def test_intervalo_nao_numerico_e_recusado_antes_do_passo_1(self):
        for valor in ("abc", " 5", "5 ", "\u0663", "5\nabc", "-1", "1000"):
            r = self.fechar("p1", "--ref", "melhoria/x", FORGE_FECHAR_INTERVALO=valor)
            self.recusada_antes_do_passo_1(r, "FORGE_FECHAR_INTERVALO")

    # ---- E1.646: a conferência de número não depende do locale (no en_US.UTF-8 o `[0-9]` do bash casa dígito de outra escrita) ----
    def recusado_em_cada_locale(self, valor):
        exigir_locale(self, LOCALES[0])
        for loc in LOCALES:
            with self.subTest(locale=loc, valor=valor):
                self.registro.write_text("")  # cada locale lê só as chamadas dele
                r = self.fechar("p1", "--ref", "melhoria/x", FORGE_FECHAR_INTERVALO=valor, LANG=loc, LC_ALL=loc)
                self.recusada_antes_do_passo_1(r, "FORGE_FECHAR_INTERVALO pede um número inteiro")

    def test_digito_arabe_indico_e_recusado_em_qualquer_locale(self):
        self.recusado_em_cada_locale("\u0663\u0660")  # três e zero árabe-índicos

    def test_digito_de_largura_cheia_e_recusado_em_qualquer_locale(self):
        self.recusado_em_cada_locale("\uff13\uff10")  # três e zero de largura cheia

    def test_numero_com_sinal_ou_espaco_e_recusado_em_qualquer_locale(self):
        for valor in ("+30", "-30", " 30", "30 "):
            self.recusado_em_cada_locale(valor)

    def test_intervalo_zero_e_pausa_zero_sem_modo_de_teste_sao_recusados(self):
        sem_teste = {"FORGE_FECHAR_TESTE": ""}  # vazio: a trava só vale com 1
        r = self.fechar("p1", "--ref", "melhoria/x", FORGE_FECHAR_INTERVALO="0", FORGE_FECHAR_PAUSA="3", **sem_teste)
        self.recusada_antes_do_passo_1(r, "FORGE_FECHAR_INTERVALO")
        self.assertIn("5 a 120", r.stderr)
        r = self.fechar("p1", "--ref", "melhoria/x", FORGE_FECHAR_INTERVALO="30", FORGE_FECHAR_PAUSA="0", **sem_teste)
        self.recusada_antes_do_passo_1(r, "FORGE_FECHAR_PAUSA")

    def test_teto_vale_tambem_com_o_modo_de_teste_e_zero_so_la(self):
        r = self.fechar("p1", "--ref", "melhoria/x", FORGE_FECHAR_PAUSA="31")
        self.recusada_antes_do_passo_1(r, "FORGE_FECHAR_PAUSA")
        r = self.fechar("p1", "--ref", "melhoria/x", FORGE_FECHAR_INTERVALO="121")
        self.recusada_antes_do_passo_1(r, "FORGE_FECHAR_INTERVALO")
        # com o modo de teste, 0 passa (é o que a suíte usa) e `08` vale 8, sem o erro de base do bash
        r = self.fechar("p1", "--ref", "melhoria/x", FORGE_FECHAR_INTERVALO="08", FORGE_FECHAR_PAUSA="03")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertNotIn("value too great", r.stderr)

    def test_espera_acima_do_teto_ou_enorme_e_recusada_antes_do_laco(self):
        for valor in ("7201", "100000", "99999999999999999999", "abc", "-1"):
            r = self.fechar("p1", "--ref", "melhoria/x", "--espera", valor)
            self.recusada_antes_do_passo_1(r, "--espera")
        r = self.fechar("p1", "--ref", "melhoria/x", "--espera", "99999999999999999999")
        self.assertIn("0 a 7200", r.stderr)
        self.assertEqual(self.fechar("p1", "--ref", "melhoria/x", "--espera", "07200").returncode, 0)


class LocaleExigido(unittest.TestCase):
    """I2312-0576: o locale ausente reprova no CI e avisa fora dele, sem pular o teste."""
    AUSENTE = "xx_YY.UTF-8"

    def test_ausente_no_ci_reprova(self):
        with mock.patch.dict(os.environ, {"CI": "true"}), self.assertRaisesRegex(self.failureException, self.AUSENTE):
            exigir_locale(self, self.AUSENTE)

    def test_ausente_fora_do_ci_avisa_e_segue(self):
        with mock.patch.dict(os.environ, {"CI": ""}), self.assertWarnsRegex(UserWarning, self.AUSENTE):
            exigir_locale(self, self.AUSENTE)


if __name__ == "__main__":
    unittest.main()
