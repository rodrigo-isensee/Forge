"""v052 E900.1079: a guarda da linha de portão (`acrescenta_linha_de_portao`, hook `conformidade`) confere o Edit e o MultiEdit
também pelo resultado aplicado ao pedido de hoje, com a leitura que dá o texto que o Edit grava (`edicoes_em_ordem`)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from test_decisao_a_mao_recusada import P1, dados, executar  # noqa: E402
from test_historico_sem_remover_selo import troca  # noqa: E402

MOTIVO = "linha `brief selado`, `entrega conferida` ou `Provas arquivadas` escrita à mão no pedido"
SELO = "- 2026-11-09 10:00: brief selado docs/briefs/p1-dev-1.md " + "a" * 64
CONFERIDA = "- 2026-11-09 11:00: entrega conferida " + "b" * 40
QUASE = SELO.replace("brief selado", "brief nota selado")
PARTIDA = SELO.replace("brief selado", "brief nota\n selado")
INICIO = "# Pedido p1\n\n## Escopo\nitem um com aviso\nitem \u201cdois\u201d\n\n## Histórico\n- aberto\n"
COM_PORTAO = f"{INICIO}{SELO}\n{CONFERIDA}\n- fim da lista\n"


class PortaoPeloResultado(unittest.TestCase):
    def conferir(self, casos, espera):
        """Cada caso é (pedido, entrada do Edit ou do MultiEdit); `espera`, a saída do hook."""
        for nome, (pedido, entrada) in casos.items():
            pronto = dados("MultiEdit" if "edits" in entrada else "Edit", {"file_path": P1, **entrada})
            pronto["arquivos"]["docs/pedidos/p1.md"] = pedido
            with self.subTest(caso=nome):
                codigo, erro = executar(pronto)
                self.assertEqual(codigo, espera, erro)
                if espera:
                    self.assertIn(MOTIVO, erro)

    def test_a_linha_que_so_aparece_no_resultado_recusa(self):
        self.conferir({
            "na-propria-linha": (INICIO + QUASE + "\n", troca(" nota", "")),
            "com-texto-novo": (INICIO + QUASE + "\n", troca("nota selado", "selado")),
            "conferida": (INICIO + CONFERIDA.replace("entrega", "entrega nota") + "\n", troca(" nota", "")),
            "com-a-quebra": (INICIO + PARTIDA + "\n", troca(" nota", "")),
            "todas-as-ocorrencias": (INICIO.replace("aviso", "nota") + PARTIDA + "\n", troca(" nota", "", replace_all=True)),
            "com-aspas-de-outra-forma": (INICIO + QUASE.replace("nota", "\u201cnota\u201d") + "\n", troca(' "nota"', "")),
            "segunda-da-lista": (INICIO + QUASE + "\n", {"edits": [troca("aberto", "aberto hoje"), troca(" nota", "")]}),
            "montada-em-duas": (INICIO, {"edits": [troca("- aberto", QUASE), troca(" nota", "")]}),
            "pedido-que-ja-tem-portao": (COM_PORTAO + QUASE + "\n", troca(" nota", "")),
            "repete-a-que-ja-existe": (COM_PORTAO + QUASE + "\n", troca("brief nota", "brief")),
        }, 2)

    def test_pedido_com_quebra_dupla_recusa(self):
        """O Edit casa o trecho de mais de uma linha também no arquivo de quebra CRLF."""
        pedido = (INICIO + SELO.replace("brief selado", "brief x\ny selado") + "\n").replace("\n", "\r\n")
        self.conferir({"trecho-de-duas-linhas": (pedido, troca(" x\ny", ""))}, 2)

    def test_o_que_o_texto_da_edicao_ja_recusava_segue_recusando(self):
        self.conferir({
            "linha-inteira": (INICIO, troca("- aberto", f"- aberto\n{SELO}")),
            "trecho-fora-do-pedido": (INICIO, troca("ausente", SELO)),
        }, 2)

    def test_edicao_que_nao_acrescenta_portao_segue_livre(self):
        self.conferir({
            "outra-linha": (COM_PORTAO, troca("um com aviso", "um")),
            "apaga-em-outra-linha": (COM_PORTAO, troca(" com aviso", "")),
            "aspas-em-outra-linha": (COM_PORTAO, troca(' "dois"', "")),
            "linha-de-cima": (COM_PORTAO, troca("- aberto\n", "- aberto\n- nota\n")),
            "linha-de-baixo": (COM_PORTAO, troca(" da lista", "")),
            "acrescenta-depois-do-portao": (COM_PORTAO, troca(CONFERIDA, f"{CONFERIDA}\n- nota")),
            "todas-as-ocorrencias": (COM_PORTAO, troca("item", "ponto", replace_all=True)),
            "lista": (COM_PORTAO, {"edits": [troca(" com aviso", ""), troca("- fim da lista", "- fim\n- nota")]}),
            "quase-portao-sem-formar": (COM_PORTAO + QUASE + "\n", troca("brief nota", "brief outra nota")),
            "linha-citada-que-o-edit-nao-toca": (f"{INICIO}fim nota:\nnota:{SELO}\n", troca("nota:", "", replace_all=True)),
            "quebra-dupla": (COM_PORTAO.replace("\n", "\r\n"), troca(" com aviso", "")),
        }, 0)


if __name__ == "__main__":
    unittest.main()
