"""v052 E900.1075: com o `new_string` vazio, o Edit leva junto a quebra de linha que segue o trecho; o hook `conformidade`
confere as linhas protegidas do pedido também com essa leitura, e o texto com as aspas retas é convertido uma vez por
leitura, não a cada edição da lista."""
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "hooks"))
import conformidade  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from test_historico_sem_remover_selo import MOTIVO, P1, dados, executar, troca  # noqa: E402

SELO = "- 2026-11-09 10:00: brief selado docs/briefs/p1-dev-1.md " + "a" * 64
PEDIDO = f"# Pedido p1\n\n## Escopo\nitem um com nota\nitem dois\n\n## Histórico\n- aberto \u201choje\u201d\n{SELO}\n- fim da lista\n"


class EdicaoTextoVazio(unittest.TestCase):
    def conferir(self, casos, espera):
        """Cada caso é a entrada do Edit ou do MultiEdit sobre o `PEDIDO`, ou (pedido, entrada); `espera`, a saída do hook."""
        for nome, caso in casos.items():
            pedido, entrada = caso if isinstance(caso, tuple) else (PEDIDO, caso)
            pronto = dados("MultiEdit" if "edits" in entrada else "Edit", {"file_path": P1, **entrada})
            pronto["arquivos"]["docs/pedidos/p1.md"] = pedido
            with self.subTest(caso=nome):
                codigo, erro = executar(pronto)
                self.assertEqual(codigo, espera, erro)
                if espera:
                    self.assertIn(MOTIVO, erro)

    def test_a_linha_protegida_junta_a_de_cima_recusa(self):
        self.conferir({
            "fim-da-linha-de-cima": troca(" \u201choje\u201d", ""),
            "com-aspas-de-outra-forma": troca(' "hoje"', ""),
            "todas-as-ocorrencias": (PEDIDO.replace("com nota", "\u201choje\u201d com nota"),
                                     troca(" \u201choje\u201d", "", replace_all=True)),
            "segunda-da-lista": {"edits": [troca("item dois", "item 2"), troca(" \u201choje\u201d", "")]},
        }, 2)

    def test_as_leituras_de_antes_seguem_recusando(self):
        """A leitura com a quebra se soma às outras duas: o que a literal e a das aspas recusavam segue recusado."""
        pedido = PEDIDO.replace("com nota", "\u201cx\u201d").replace(SELO, SELO + " \u201cx\u201d no meio")
        self.conferir({
            "literal": (pedido, troca(" \u201cx\u201d", "", replace_all=True)),
            "das-aspas": (pedido, troca(' "x"', "", replace_all=True)),
        }, 2)

    def test_pedido_com_quebra_dupla_recusa(self):
        """v052 E900.1181: no arquivo de quebra CRLF, vale a leitura com a quebra simples somada à do texto como está."""
        pedido = PEDIDO.replace("\n", "\r\n")
        self.conferir({
            "junta-a-linha-de-cima": (pedido, troca(" \u201choje\u201d", "")),
            "trecho-de-duas-linhas": (pedido, troca("\u201choje\u201d\n- 2026", "\u201choje\u201d 2026")),
            "segunda-da-lista": (pedido, {"edits": [troca("item dois", "item 2"), troca(" \u201choje\u201d", "")]}),
            "so-no-texto-como-esta": (pedido, troca("a\r\n- fim", "b\r\n- fim")),
        }, 2)

    def test_edicao_em_pedido_com_quebra_dupla_segue_livre(self):
        pedido = PEDIDO.replace("\n", "\r\n")
        self.conferir({
            "fim-de-linha-comum": (pedido, troca(" com nota", "")),
            "duas-linhas-comuns": (pedido, troca(" com nota\nitem dois", "")),
            "texto-novo-na-linha-de-cima": (pedido, troca(" \u201choje\u201d", " ontem")),
            "linha-nova-no-fim": (pedido, troca("- fim da lista", "- fim da lista\n- nota")),
        }, 0)

    def test_apagar_longe_da_linha_protegida_segue_livre(self):
        self.conferir({
            "fim-de-linha-comum": troca(" com nota", ""),
            "meio-de-linha-comum": troca(" com", ""),
            "meio-da-linha-de-cima": troca("aberto ", ""),
            "linha-inteira-de-cima": troca("- aberto \u201choje\u201d", ""),
            "linha-inteira-com-a-quebra": troca("- aberto \u201choje\u201d\n", ""),
            "quebra-dupla-antes-da-linha": (PEDIDO.replace(SELO, "\n" + SELO), troca(" \u201choje\u201d\n", "")),
            "texto-novo-no-fim-da-linha-de-cima": troca(" \u201choje\u201d", " ontem"),
            "linha-de-baixo": troca(" da lista", ""),
            "lista-de-edicoes": {"edits": [troca(" com nota", ""), troca(' "hoje"', " ontem"), troca("- fim da lista", "")]},
        }, 0)

    def test_o_texto_previsto_e_o_que_o_edit_grava(self):
        """Os casos medidos com a ferramenta Edit num arquivo de rascunho: o texto antes, a edição e o que ela gravou."""
        for antes, edicao, gravado in (
            ("a FIM\nb\n", troca(" FIM", ""), "ab\n"),
            ("a MEIO c\nb\n", troca(" MEIO", ""), "a c\nb\n"),
            ("a\nINTEIRA\nb\n", troca("INTEIRA", ""), "a\nb\n"),
            ("a X m\nb X\nc\nd X\ne\n", troca(" X", "", replace_all=True), "a X m\nbc\nde\n"),
            ("a X m\nb X", troca(" X", "", replace_all=True), "a m\nb"),
            ("a\nb FIM\n", troca(" FIM", ""), "a\nb"),
            ("a FIM\n\nb\n", troca(" FIM\n", ""), "a\nb\n"),
            ("a \u201cX\u201d\nb\nc \u201cX\u201d d\n", troca(' "X"', "", replace_all=True), "ab\nc \u201cX\u201d d\n"),
            ("a \u201cX\u201d m\nb \"X\"\nc\n", troca(' \u201cX"', ""), "a m\nb \"X\"\nc\n"),
        ):
            with self.subTest(antes=antes, edicao=edicao):
                self.assertEqual(conformidade.edicoes_em_ordem(antes, edicao, aspas=True, quebra=True), gravado)

    def test_o_texto_e_convertido_uma_vez_e_acompanha_as_trocas(self):
        """A lista dá o mesmo que uma edição por vez (que converte do zero), com uma conversão do texto só."""
        antes = "".join(f"n{i} \u201cum\u201d \u2018dois\u2019 \"tres\" fim{i}\n" for i in range(40))
        edicoes = [troca('n1 "um"', 'n1 "a" b'), troca("\u201cum\u201d", "\u201cz\u201d w", replace_all=True),
                   troca("nada disso", "x"), troca("'dois' \"tres\" fim3\n", ""), troca(' "z" w \'dois\'', "", replace_all=True),
                   troca('n9 \u2018"', "x"), troca("\u201ctres\u201d fim7", ""), troca("\u201ctres\u201d fim30", "'q'")]
        esperado = antes
        for edicao in edicoes:
            esperado = conformidade.edicoes_em_ordem(esperado, edicao, aspas=True, quebra=True)
        with mock.patch.object(conformidade, "aspas_retas", wraps=conformidade.aspas_retas) as conversor:
            obtido = conformidade.edicoes_em_ordem(antes, {"edits": edicoes}, aspas=True, quebra=True)
        self.assertEqual(obtido, esperado)
        self.assertEqual(len([c for c in conversor.call_args_list if len(c.args[0]) > 200]), 1)

    def test_vazio_e_muitas_trocas_convertem_de_novo(self):
        texto = "a" * conformidade.TROCAS_NAS_RETAS
        self.assertIsNone(conformidade.retas_depois_da_troca(texto, texto, "a", "b", True))
        self.assertEqual(conformidade.retas_depois_da_troca(texto[1:], texto[1:], "a", "b", True), "b" * (len(texto) - 1))
        self.assertIsNone(conformidade.retas_depois_da_troca(texto, texto, "", "b", False))
        self.assertEqual(conformidade.retas_depois_da_troca("aa", "aa", "a", "b", False), "ba")


if __name__ == "__main__":
    unittest.main()
