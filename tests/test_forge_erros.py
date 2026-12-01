"""E14.856, P1 do desenho docs/arquitetura/erros-pela-ferramenta.md: bin/forge_erros.py (regras 1 e 4). Cada teste monta a pasta de
controle num diretório temporário (pedidos, retros e o historico.md do quadro) e chama as funções do módulo; nada lê a pasta real."""
import datetime
import hashlib
import importlib.util
import os
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
_SPEC = importlib.util.spec_from_file_location("forge_erros", RAIZ / "bin" / "forge_erros.py")
fe = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(fe)


def linha_de_erro(quando, classe="estado", autor="JARVIS", texto="afirmei sem conferir"):
    return f"- {quando}: ERRO-{autor}: {classe}: {texto}. Prevenção: conferir antes"


def chave(pedido, linha):
    return f"{pedido}@{linha[2:18]}#{hashlib.sha256(linha.encode()).hexdigest()[:8]}"


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self._tmp.name)
        for pasta in ("docs/pedidos", "docs/retrospectivas", "docs/kanban"):
            (self.raiz / pasta).mkdir(parents=True)
        self._agora, fe.agora = fe.agora, lambda: datetime.datetime(2027, 1, 1, 0, 0)  # relógio fixo: o teste não depende da hora

    def tearDown(self):
        fe.agora = self._agora
        self._tmp.cleanup()

    def pedido(self, nome, *historico, antes=()):
        texto = "# Pedido\n\n## Escopo\n" + "".join(f"{l}\n" for l in antes) + "\n## Histórico\n" + "".join(f"{l}\n" for l in historico)
        (self.raiz / "docs" / "pedidos" / f"{nome}.md").write_text(texto + "\n## Outra\n", encoding="utf-8")

    def retro(self, versao, janela, linhas=(), autor="Autor: forge:agile-coach"):
        corpo = [autor, f"Janela: {janela}", "", "| chave | classe | autor | repetido | cartão |", "|---|---|---|---|---|"]
        corpo += [f"| {c} | {classe} | jarvis | — | — |" for c, classe in linhas]
        (self.raiz / "docs" / "retrospectivas" / f"erros-{versao}.md").write_text("\n".join(corpo) + "\n", encoding="utf-8")


class LeituraDosErros(Base):
    def test_linha_no_formato_tem_classe_e_a_antiga_fica_sem(self):
        nova, antiga = linha_de_erro("2026-11-01 10:00"), "- 2026-11-01 11:00: ESCAPE: prova de outro pedido"
        self.pedido("p1", nova, antiga)
        erros, motivos = fe.erros_dos_pedidos(self.raiz)
        self.assertEqual(motivos, [])
        self.assertEqual([(e["chave"], e["classe"]) for e in erros], [(chave("p1", nova), "estado"), (chave("p1", antiga), None)])
        self.assertEqual(erros[0]["quando"], datetime.datetime(2026, 11, 1, 10, 0))

    def test_fora_do_historico_sem_marca_sem_data_ou_modelo_nao_contam(self):
        self.pedido("p1", "- 2026-11-01 10:00: entregue sem erro", "- ERRO-JARVIS: estado: sem data. Prevenção: x",
                    "- 2026-13-01 10:00: ERRO-JARVIS: estado: mês 13. Prevenção: x", antes=(linha_de_erro("2026-11-01 09:00"),))
        self.pedido("_modelo", linha_de_erro("2026-11-01 10:00"))
        self.assertEqual(fe.erros_dos_pedidos(self.raiz), ([], []))

    def test_autor_ou_classe_fora_do_catalogo_e_outra_ficam_sem_classe(self):
        self.pedido("p1", linha_de_erro("2026-11-01 10:00", autor="DONO"), linha_de_erro("2026-11-01 10:01", classe="inventada"),
                    linha_de_erro("2026-11-01 10:02", classe="outra"))
        self.assertEqual([e["classe"] for e in fe.erros_dos_pedidos(self.raiz)[0]], [None, None, None])

    def test_anotacao_dupla_conta_uma_vez(self):
        """Review ae127a8, A2: a mesma linha duas vezes no mesmo minuto dá a mesma chave e conta um erro só."""
        linha = linha_de_erro("2026-11-01 10:00")
        self.pedido("p1", linha, linha)
        self.assertEqual([e["chave"] for e in fe.erros_dos_pedidos(self.raiz)[0]], [chave("p1", linha)])

    def test_nome_do_pedido_com_controle_sai_saneado_na_chave(self):
        """Segurança ae127a8, A2: o caractere de controle do nome vira `?` na chave, que então não casa com a retro e falha fechado."""
        self.pedido("a\x1b[2Jb", linha_de_erro("2026-11-01 10:00"))
        self.assertEqual([e["chave"][:7] for e in fe.erros_dos_pedidos(self.raiz)[0]], ["a??2Jb@"])

    def test_pedido_de_nome_acentuado_casa_com_a_retro(self):
        """Sonda S1 do review (ae127a8, A1): a chave do pedido `revisão` volta a ser lida da retro."""
        linha = "- 2026-11-10 10:00: ERRO-JARVIS: estado: x. Prevenção: y"
        self.pedido("revisão", linha)
        self.assertEqual(chave("revisão", linha), "revisão@2026-11-10 10:00#e8863711")
        self.retro("1.0.0", "2026-11-10 00:00 a 2026-11-10 23:59", [("revisão@2026-11-10 10:00#e8863711", "estado")])
        self.assertEqual(fe.falta_na_retro(self.raiz, "1.0.0"), [])

    def test_pedido_como_link_vira_motivo(self):
        alvo = self.raiz / "fora.md"
        alvo.write_text("## Histórico\n" + linha_de_erro("2026-11-01 10:00") + "\n", encoding="utf-8")
        os.symlink(alvo, self.raiz / "docs" / "pedidos" / "p1.md")
        erros, motivos = fe.erros_dos_pedidos(self.raiz)
        self.assertEqual(erros, [])
        self.assertEqual(len(motivos), 1)
        self.assertIn("pedido p1.md: ilegível", motivos[0])

    def test_ler_recusa_pasta_e_arquivo_acima_do_teto(self):
        grande = self.raiz / "grande.md"
        grande.write_text("x" * 11, encoding="utf-8")
        self.assertIsNone(fe.ler(self.raiz / "docs"))
        self.assertIsNone(fe.ler(grande, teto=10))
        self.assertEqual(fe.ler(grande, teto=11), "x" * 11)


class RetroDaPromocao(Base):
    def setUp(self):
        super().setUp()
        self.l1 = linha_de_erro("2026-11-10 10:00")
        self.l2 = "- 2026-11-12 09:00: ERRO DE FERRAMENTA: o selo recusa a sonda"
        self.pedido("p1", self.l1, self.l2)

    def test_retro_completa_passa(self):
        self.retro("1.2.0", "2026-11-01 00:00 a 2026-11-30 23:59", [(chave("p1", self.l1), "estado"), (chave("p1", self.l2), "ambiente")])
        self.assertEqual(fe.falta_na_retro(self.raiz, "1.2.0"), [])

    def test_erro_da_janela_fora_da_retro_recusa(self):
        self.retro("1.2.0", "2026-11-01 00:00 a 2026-11-30 23:59", [(chave("p1", self.l1), "estado")])
        self.assertEqual(fe.falta_na_retro(self.raiz, "1.2.0"), [f"erro {chave('p1', self.l2)}: fora da retro (1.2.0)"])

    def test_classe_fora_do_catalogo_na_retro_recusa(self):
        self.retro("1.2.0", "2026-11-01 00:00 a 2026-11-30 23:59", [(chave("p1", self.l1), "estado"), (chave("p1", self.l2), "inventada")])
        self.assertEqual(fe.falta_na_retro(self.raiz, "1.2.0"), [f"erro {chave('p1', self.l2)}: classe fora do catálogo (1.2.0)"])

    def test_autor_que_nao_e_o_agile_coach_recusa(self):
        self.retro("1.2.0", "2026-11-01 00:00 a 2026-11-30 23:59", [(chave("p1", self.l1), "estado"), (chave("p1", self.l2), "ambiente")],
                   autor="Autor: forge:tech-lead")
        self.assertEqual(fe.falta_na_retro(self.raiz, "1.2.0"),
                         ["docs/retrospectivas/erros-1.2.0.md: a 1ª linha não é `Autor: forge:agile-coach`"])

    def test_retro_ausente_como_link_ou_versao_fora_da_forma_recusa(self):
        self.assertIn("ausente ou ilegível", fe.falta_na_retro(self.raiz, "1.2.0")[0])
        alvo = self.raiz / "retro.md"
        alvo.write_text("Autor: forge:agile-coach\nJanela: 2026-11-01 00:00 a 2026-11-30 23:59\n", encoding="utf-8")
        os.symlink(alvo, self.raiz / "docs" / "retrospectivas" / "erros-1.2.0.md")
        self.assertIn("ausente ou ilegível", fe.falta_na_retro(self.raiz, "1.2.0")[0])
        self.assertEqual(fe.falta_na_retro(self.raiz, "../../x"), ["versão '../../x' fora da forma <n>.<n>.<n>"])

    def test_janela_mal_formada_ou_invertida_recusa(self):
        for janela in ("2026-11-01 a 2026-11-30", "2026-11-30 00:00 a 2026-11-01 00:00", "2026-11-01 00:00 a 2026-11-31 00:00"):
            with self.subTest(janela=janela):
                self.retro("1.2.0", janela)
                self.assertIn("a 2ª linha não é `Janela:", fe.falta_na_retro(self.raiz, "1.2.0")[0])

    def test_primeira_retro_vale_do_inicio_declarado_inclusive(self):
        self.retro("1.2.0", "2026-11-10 10:00 a 2026-11-12 08:59")
        self.assertEqual(fe.falta_na_retro(self.raiz, "1.2.0"), [f"erro {chave('p1', self.l2)}: depois do fim da janela (1.2.0)",
                                                                 f"erro {chave('p1', self.l1)}: fora da retro (1.2.0)"])
        self.retro("1.2.0", "2026-11-10 10:01 a 2026-11-12 09:00")
        self.assertEqual(fe.falta_na_retro(self.raiz, "1.2.0"), [f"erro {chave('p1', self.l2)}: fora da retro (1.2.0)"])

    def test_janela_comeca_depois_do_fim_da_anterior(self):
        self.retro("1.1.0", "2026-10-01 00:00 a 2026-11-10 10:00")
        self.retro("1.2.0", "2026-11-11 00:00 a 2026-11-30 23:59", [(chave("p1", self.l2), "ambiente")])
        self.assertEqual(fe.falta_na_retro(self.raiz, "1.2.0"), [])

    def test_anterior_e_a_maior_versao_menor_e_ilegivel_recusa(self):
        self.retro("1.1.0", "2026-10-01 00:00 a 2026-11-10 10:00")
        self.retro("1.3.0", "2026-12-01 00:00 a 2026-12-30 23:59")
        (self.raiz / "docs" / "retrospectivas" / "erros-0.9.0.md").write_text("sem autor\n", encoding="utf-8")
        (self.raiz / "docs" / "retrospectivas" / "erros-x.md").write_text("fora da forma\n", encoding="utf-8")
        (self.raiz / "docs" / "retrospectivas" / "erros-1.1.5.bak.md").write_text("cópia velha\n", encoding="utf-8")
        self.assertEqual(fe.anterior(self.raiz, "1.2.0"), "1.1.0")
        self.assertIsNone(fe.anterior(self.raiz, "0.9.0"))
        self.retro("1.2.0", "2026-11-11 00:00 a 2026-11-30 23:59", [(chave("p1", self.l2), "ambiente")])
        (self.raiz / "docs" / "retrospectivas" / "erros-1.1.0.md").write_text("sem autor\n", encoding="utf-8")
        self.assertEqual(fe.falta_na_retro(self.raiz, "1.2.0"), ["docs/retrospectivas/erros-1.1.0.md: a 1ª linha não é `Autor: forge:agile-coach`"])

    def test_fim_da_janela_no_futuro_recusa_aqui_e_na_anterior(self):
        """Sondas S1 e S2 da segurança (ae127a8, A1): o fim em 2099 recusa, e a retro seguinte vazia não passa por cima dela."""
        l3, l4 = linha_de_erro("2026-11-30 10:00"), linha_de_erro("2026-12-05 10:00")
        self.pedido("p2", l3, l4)
        self.retro("0.48.5", "2026-11-01 00:00 a 2099-12-31 23:59", [(chave("p1", self.l1), "estado"), (chave("p1", self.l2), "ambiente"),
                                                                    (chave("p2", l3), "estado")])
        futuro = fe.falta_na_retro(self.raiz, "0.48.5")
        self.assertEqual(len(futuro), 1)
        self.assertRegex(futuro[0], r"erros-0\.48\.5\.md: a 2ª linha .* e não no futuro$")
        self.retro("0.48.6", "2026-12-01 00:00 a 2026-12-31 23:59")
        self.assertEqual(fe.falta_na_retro(self.raiz, "0.48.6"), futuro)
        self.retro("0.48.5", "2026-11-01 00:00 a 2026-11-30 23:59", [(chave("p1", self.l1), "estado"), (chave("p1", self.l2), "ambiente"),
                                                                    (chave("p2", l3), "estado")])
        self.assertEqual(fe.falta_na_retro(self.raiz, "0.48.6"), [f"erro {chave('p2', l4)}: fora da retro (0.48.6)"])

    def test_erro_depois_do_fim_e_ate_agora_recusa(self):
        """Sonda S3 da segurança (20ff1e3, A3): a cadeia de retros com o fim atrás do erro não o tira de toda janela."""
        l4 = linha_de_erro("2026-12-05 10:00")
        self.pedido("p2", l4)
        self.retro("0.48.5", "2026-11-01 00:00 a 2026-11-30 00:00", [(chave("p1", self.l1), "estado"), (chave("p1", self.l2), "ambiente")])
        self.retro("0.48.6", "2026-11-30 23:59 a 2026-12-01 00:00")
        self.retro("0.48.7", "2026-12-01 00:00 a 2026-12-01 00:01")
        for versao in ("0.48.6", "0.48.7"):
            with self.subTest(versao=versao):
                self.assertEqual(fe.falta_na_retro(self.raiz, versao), [f"erro {chave('p2', l4)}: depois do fim da janela ({versao})"])
        self.retro("0.48.6", "2026-11-01 00:00 a 2026-11-29 00:00")  # variante: o fim antes do fim da anterior
        self.assertIn(f"erro {chave('p2', l4)}: depois do fim da janela (0.48.6)", fe.falta_na_retro(self.raiz, "0.48.6"))
        fe.agora = lambda: datetime.datetime(2026, 12, 5, 9, 59)  # o erro depois de agora() não conta
        self.assertEqual(fe.falta_na_retro(self.raiz, "0.48.7"), [])

    def test_pedido_ilegivel_recusa_a_promocao(self):
        self.retro("1.2.0", "2026-11-01 00:00 a 2026-11-30 23:59", [(chave("p1", self.l1), "estado"), (chave("p1", self.l2), "ambiente")])
        (self.raiz / "docs" / "pedidos" / "p2.md").mkdir()
        self.assertEqual(len(fe.falta_na_retro(self.raiz, "1.2.0")), 1)


class Repetidos(Base):
    def erro(self, dia, classe="estado"):
        return {"chave": f"p@{dia}", "quando": datetime.datetime(2026, 11, dia, 10, 0), "classe": classe}

    def test_tres_da_mesma_classe_dao_dois_repetidos(self):
        self.assertEqual(fe.repetidos([self.erro(1), self.erro(2), self.erro(3), self.erro(4, "hora")], []), {"p@2", "p@3"})

    def test_conserto_entre_eles_zera_a_contagem_e_vem_antes_na_mesma_hora(self):
        conserto = [("estado", datetime.datetime(2026, 11, 3, 10, 0)), ("hora", datetime.datetime(2026, 11, 2, 0, 0)), ("estado", None)]
        self.assertEqual(fe.repetidos([self.erro(1), self.erro(2), self.erro(3), self.erro(4)], conserto), {"p@2", "p@4"})

    def test_sem_classe_ou_outra_nao_contam(self):
        self.assertEqual(fe.repetidos([self.erro(1, None), self.erro(2, None), self.erro(3, "outra"), self.erro(4, "outra")], []), set())

    def test_consertos_so_dos_cartoes_erro_movidos_para_pronto(self):
        (self.raiz / "docs" / "kanban" / "historico.md").write_text(
            "| Data/hora | Cartão | De | Para | Motivo |\n|---|---|---|---|---|\n"
            "| 2026-11-03T10:00:00-03:00 | ERRO-ESTADO-1 | Pronto para fazer | Pronto | conserto: t.py abc |\n"
            "| 2026-11-04T10:00:00-03:00 | ERRO-HORA-1 | Pronto para fazer | Em andamento | — |\n"
            "| 2026-11-05T10:00:00-03:00 | OUTRO-1 | Pronto para fazer | Pronto | — |\n", encoding="utf-8")
        self.assertEqual(fe.consertos(self.raiz), [("estado", datetime.datetime(2026, 11, 3, 10, 0))])


class LinhaDoPrMain(Base):
    def test_sem_anterior_e_com_anterior(self):
        ls = [linha_de_erro(f"2026-11-0{d} 10:00") for d in (1, 2, 3)] + ["- 2026-11-04 10:00: ERRO-JARVIS sem forma", linha_de_erro("2026-11-05 10:00")]
        self.pedido("p1", *ls)
        self.retro("1.1.0", "2026-11-01 00:00 a 2026-11-02 23:59")
        self.assertEqual(fe.linha_do_pr_main(self.raiz, "1.1.0"), (
            "Erros da versão 1.1.0: 2 anotados, 1 repetidos (2ª em diante do mesmo tipo sem conserto); versão anterior: sem retro de erros.", []))
        self.retro("1.2.0", "2026-11-03 00:00 a 2026-11-30 23:59", [(chave("p1", ls[3]), "estado")])
        (self.raiz / "docs" / "kanban" / "historico.md").write_text(
            "| 2026-11-04T12:00:00-03:00 | ERRO-ESTADO-1 | Pronto para fazer | Pronto | — |\n", encoding="utf-8")
        self.assertEqual(fe.linha_do_pr_main(self.raiz, "1.2.0"), (
            "Erros da versão 1.2.0: 3 anotados, 2 repetidos (2ª em diante do mesmo tipo sem conserto); versão anterior 1.1.0: 1 repetidos.", []))

    def test_leitura_que_falha_devolve_none_com_o_motivo(self):
        self.pedido("p1", linha_de_erro("2026-11-01 10:00"))
        self.assertIsNone(fe.linha_do_pr_main(self.raiz, "1.1.0")[0])
        self.assertEqual(fe.linha_do_pr_main(self.raiz, "../x"), (None, ["versão '../x' fora da forma <n>.<n>.<n>"]))
        self.retro("1.1.0", "2026-11-01 00:00 a 2026-11-02 23:59")
        (self.raiz / "docs" / "pedidos" / "p2.md").mkdir()
        self.assertEqual(fe.linha_do_pr_main(self.raiz, "1.1.0")[1], ["pedido p2.md: ilegível (link, pasta ou acima de 1000000 bytes)"])
        os.rmdir(self.raiz / "docs" / "pedidos" / "p2.md")
        self.retro("1.2.0", "2026-11-03 00:00 a 2026-11-30 23:59")
        (self.raiz / "docs" / "retrospectivas" / "erros-1.1.0.md").write_text("sem autor\n", encoding="utf-8")
        self.assertEqual(fe.linha_do_pr_main(self.raiz, "1.2.0"), (None, ["docs/retrospectivas/erros-1.1.0.md: a 1ª linha não é `Autor: forge:agile-coach`"]))
        self.retro("1.1.0", "2026-11-01 00:00 a 2026-11-02 23:59")
        (self.raiz / "docs" / "retrospectivas" / "erros-1.0.0.md").write_text("sem autor\n", encoding="utf-8")
        self.assertEqual(fe.linha_do_pr_main(self.raiz, "1.2.0"), (None, ["docs/retrospectivas/erros-1.0.0.md: a 1ª linha não é `Autor: forge:agile-coach`"]))


if __name__ == "__main__":
    unittest.main()
