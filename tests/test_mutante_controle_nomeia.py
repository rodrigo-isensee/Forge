"""`bin/forge-mutante` (MUTANTE-DEFEITOS-TRIADOS, v049 E1.4302): a linha do controle vermelho diz quais testes caíram, com
teto de quantidade e de largura e sem caractere de controle; veredito e código de saída não mudam. A cópia é uma pasta de
brinquedo, sem git; os testes dela rodam no executor de verdade."""
import importlib.machinery
import importlib.util
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

COBRE = ("bin/forge-mutante",)

FERRAMENTA = Path(__file__).resolve().parent.parent / "bin" / "forge-mutante"
BRINQUEDO = """import unittest


class T(unittest.TestCase):
    def test_a_passa(self):
        pass

    def test_b_falha(self):
        self.fail("x")

    def test_c_erro(self):
        raise KeyError("x")


class Verde(unittest.TestCase):
    def test_valor(self):
        with open("lib.txt", encoding="utf-8") as f:
            self.assertEqual(f.read(), "valor 1")
"""
MODULO = "tests.test_brinquedo"
CAIDOS = f" · caíram no controle: {MODULO}.T.test_b_falha, {MODULO}.T.test_c_erro"


def carregar():
    carregador = importlib.machinery.SourceFileLoader("forge_mutante_controle", str(FERRAMENTA))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader(carregador.name, carregador))
    carregador.exec_module(modulo)
    return modulo


def registro(*ids, res="falha"):
    return [{"id": i, "res": res, "carga": False} for i in ids]


class CaidosDe(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.f = carregar()

    def test_so_falha_e_erro_entram_na_ordem_em_que_rodaram(self):
        lido = (registro("t.z") + registro("t.ok", res="ok") + registro("t.pulado", res="pulado")
                + registro("t.esperada", res="falha esperada") + registro("t.a", res="erro"))
        self.assertEqual(self.f.caidos_de(lido), " · caíram no controle: t.z, t.a")

    def test_sem_nenhum_caido_a_linha_fica_como_era(self):
        self.assertEqual(self.f.caidos_de([]), "")
        self.assertEqual(self.f.caidos_de(registro("t.a", res="ok")), "")

    def test_teto_de_quantidade_diz_quantos_ficaram_de_fora(self):
        self.assertEqual(self.f.caidos_de(registro(*"abcde")), " · caíram no controle: a, b, c, d, e")
        self.assertEqual(self.f.caidos_de(registro(*"abcdefg")), " · caíram no controle: a, b, c, d, e (e mais 2)")

    def test_teto_de_largura_guarda_o_fim_do_id(self):
        no_teto = "t." + "x" * 118
        self.assertEqual(self.f.caidos_de(registro(no_teto)), f" · caíram no controle: {no_teto}")
        cortado = self.f.caidos_de(registro("t." + "x" * 400 + ".test_nome")).removeprefix(" · caíram no controle: ")
        self.assertEqual(len(cortado), 120)
        self.assertTrue(cortado.startswith("…x") and cortado.endswith(".test_nome"), cortado)

    def test_id_sai_sem_caractere_de_controle(self):
        sujo = "t.a\nM9 · morreu · x\r\x1b[31m\u202e\u2028\u2029\x00\x85fim"
        self.assertEqual(self.f.caidos_de(registro(sujo)), " · caíram no controle: t.a?M9 · morreu · x??[31m?????fim")


class LinhaDoControle(unittest.TestCase):
    def setUp(self):
        self.f = carregar()
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.pasta = Path(pasta.name).resolve()
        ambiente = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LANG": "C.UTF-8", "HOME": str(self.pasta),
                    "TMPDIR": str(self.pasta)}
        for falso in (mock.patch.dict(os.environ, ambiente, clear=True),
                      mock.patch.object(self.f, "montar_copia", self.montar),
                      mock.patch.object(self.f, "teste_no_commit", return_value=True)):
            falso.start()
            self.addCleanup(falso.stop)
        self.controles = self.f.Controles()

    @staticmethod
    def montar(raiz, copia, sha):
        (copia / "tests").mkdir(parents=True)
        (copia / "tests" / "test_brinquedo.py").write_text(BRINQUEDO, encoding="utf-8")
        (copia / "lib.txt").write_text("valor 1", encoding="utf-8")

    def provar(self, ident, *testes):
        m = {"id": ident, "guarda": "valor", "arquivo": "lib.txt", "de": "valor 1", "para": "valor 2",
             "testes": [f"{MODULO}.{t}" for t in testes]}
        return self.f.provar(m, "0" * 40, self.pasta, self.pasta, 60, self.controles)

    def test_controle_vermelho_nomeia_os_caidos_e_segue_com_saida_2(self):
        self.assertEqual(self.provar("M1", "T"), (f"M1 · controle vermelho · lib.txt{CAIDOS}", 2, False))

    def test_lista_vem_depois_do_aviso_de_teste_fora_do_commit(self):
        with mock.patch.object(self.f, "teste_no_commit", return_value=False):
            linha = self.provar("M1", "T")[0]
        self.assertTrue(linha.startswith("M1 · controle vermelho · lib.txt · teste fora do commit 000000000000: "), linha)
        self.assertTrue(linha.endswith(f"(commite o teste e rode de novo){CAIDOS}"), linha)

    def test_controle_reusado_mostra_a_mesma_lista_sem_rodar_de_novo(self):
        with mock.patch.object(self.f, "rodar", wraps=self.f.rodar) as rodar:
            linhas = [self.provar(ident, "T")[0] for ident in ("M1", "M2")]
        self.assertEqual(linhas, [f"{i} · controle vermelho · lib.txt{CAIDOS}" for i in ("M1", "M2")])
        self.assertEqual(rodar.call_count, 1)

    def test_controle_verde_nao_traz_a_lista(self):
        self.assertEqual(self.provar("M1", "Verde"), ("M1 · morreu · lib.txt:1", 0, True))

    def test_prazo_e_executor_sem_registro_ficam_como_eram(self):
        for lido, motivo in ((self.f.PRAZO_ESTOURADO, " · prazo de 60 s estourado"), (None, "")):
            with self.subTest(lido=lido), mock.patch.object(self.f, "rodar", return_value=lido):
                self.controles = self.f.Controles()
                self.assertEqual(self.provar(f"M-{lido}", "T"), (f"M-{lido} · sem veredito · lib.txt{motivo}", 2, False))


if __name__ == "__main__":
    unittest.main()
