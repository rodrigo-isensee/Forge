"""O plano do forge-testes leva o teste que cobre o arquivo mudado (v052 E900.1093: SIMPLIFICA-MUTANTES e SIMPLIFICA-CI)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from test_testes_tocados import RAIZ, carregar, na_raiz  # noqa: E402

PLACAR = "scripts/placar-mutacao.py"
PENDENTES = "tests/fixtures/mutantes-pendentes.txt"
FECHAR = "bin/forge-fechar"
SPEC = "tests/mutantes/v052-plano-roda-o-teste-certo.json"
EVALS = "tests/evals/test_placar.py"


class PlanoRodaOTesteCerto(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.f = na_raiz(carregar())

    def pedido(self, caminho):
        """O plano de `forge-testes CAMINHO`: (modo, módulos, os caminhos sem mapa)."""
        sem_mapa = []
        modo, modulos = self.f.planejar([caminho], RAIZ, sem_mapa)
        return modo, set(modulos), sem_mapa

    def planos(self, caminho):
        """Os três planos que rodam no computador: o do caminho pedido, o `--afetados` e o corte do plano grande."""
        return {"pedido": self.pedido(caminho)[1], "afetados": set(self.f.planejar_afetados([caminho], RAIZ)[0]),
                "corte": set(self.f.corte_local([caminho], (), RAIZ))}

    def test_spec_de_mutante_leva_o_teste_do_id_unico(self):  # MUTANTE-ID-UNICO-MAPA
        for nome, plano in self.planos(SPEC).items():
            with self.subTest(nome):
                self.assertIn("test_mutantes_id_unico.IdUnicoNoPedido", plano)

    def test_lista_de_pendentes_pedida_leva_quem_a_le(self):  # FORGE-TESTES-MAPA-PENDENTES
        modo, modulos, sem_mapa = self.pedido(PENDENTES)
        self.assertEqual((modo, sem_mapa), ("dirigido", []))
        self.assertLessEqual({"test_forge_mutante", "test_suite_partes", "test_diario_mutantes_matriz"}, modulos)

    def test_placar_leva_os_testes_dele_no_pedido_e_no_corte(self):  # I2312-1945
        self.assertEqual(self.pedido(PLACAR)[2], [])
        for nome, plano in self.planos(PLACAR).items():
            with self.subTest(nome):
                self.assertLessEqual({"test_placar_duracao", "test_placar_recusa_folga", "test_forge_mutante",
                                      "test_changelog"}, plano)

    def test_diff_do_arquivo_sem_regra_segue_na_suite_completa(self):  # nenhum teste de hoje sai do plano
        for caminho in (PENDENTES, PLACAR):
            with self.subTest(caminho):
                self.assertEqual(self.f.planejar([caminho], RAIZ), ("completo", [f"{caminho} sem mapa"]))

    def test_fechar_leva_a_trava_por_pr_e_a_conferencia_das_specs(self):  # I2312-1552
        for nome, plano in self.planos(FECHAR).items():
            with self.subTest(nome):
                self.assertLessEqual({"test_fechar_trava_pr", "test_forge_mutante.ConferirTodas"}, plano)
                self.assertNotIn("test_forge_mutante.SpecsDoForge", plano)  # só a que confere o trecho na fonte

    def test_a_trava_por_pr_nao_tira_do_corte_quem_declara_o_fechar(self):  # os dois do COBRE, os últimos a entrar
        corte = set(self.f.corte_local([FECHAR], (), RAIZ))
        self.assertLessEqual({"test_fechar_dryrun_pedido", "test_fechar_ensaio_igual"}, corte)

    def test_outro_comando_nao_leva_a_conferencia_das_specs(self):
        self.assertNotIn("test_forge_mutante.ConferirTodas", self.pedido("bin/forge-sugerir")[1])

    def test_teste_de_subpasta_leva_as_varreduras(self):  # I2312-1729
        for nome, plano in self.planos(EVALS).items():
            with self.subTest(nome):
                self.assertIn("test_reval_delta.Guarda", plano)


if __name__ == "__main__":
    unittest.main()
