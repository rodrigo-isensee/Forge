"""v052 E900.1076: a guarda da decisão do dono (`acrescenta_decisao`, hook `conformidade`) confere o Edit e o MultiEdit de
`new_string` vazio também com a leitura que leva a quebra de linha seguinte (`edicoes_em_ordem`, v052 E900.1075)."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "hooks"))
import conformidade  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from test_decisao_a_mao_recusada import DECISAO, MOTIVO, P1, dados, executar  # noqa: E402
from test_historico_sem_remover_selo import troca  # noqa: E402

PEDIDO = "# Pedido p1\n\n## Escopo\nitem um com aviso\nDECISÃO DO nota\n DONO: texto\n\n## Histórico\n- aberto\n"
COM_DECISAO = PEDIDO + DECISAO + "\n"


class DecisaoPorJuncao(unittest.TestCase):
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

    def test_a_edicao_que_forma_a_decisao_recusa(self):
        self.conferir({
            "uma-ocorrencia": (PEDIDO, troca(" nota", "")),
            "com-aspas-de-outra-forma": (PEDIDO.replace("nota", "\u201cnota\u201d"), troca(' "nota"', "")),
            "todas-as-ocorrencias": (PEDIDO.replace("um com", "um nota com"), troca(" nota", "", replace_all=True)),
            "segunda-da-lista": (PEDIDO, {"edits": [troca("aberto", "aberto hoje"), troca(" nota", "")]}),
            "edicao-seguinte-usa-a-linha-formada": (PEDIDO, {"edits": [troca(" nota", ""), troca("DO DONO: texto", "DO DONO: x")]}),
            "pedido-que-ja-tem-decisao": (COM_DECISAO, troca(" nota", "")),
        }, 2)

    def test_o_que_ja_recusava_segue_recusando(self):
        """A leitura com a quebra se soma: o que a de antes recusa segue recusado, ainda que ela não veja a decisão."""
        self.conferir({
            "so-na-leitura-de-antes": ("item x: \nx: DECISÃO DO DONO: texto\n", troca("x: ", "", replace_all=True)),
            "trecho-com-a-quebra": (PEDIDO, troca(" nota\n", "")),
        }, 2)

    def test_pedido_com_quebra_dupla_recusa(self):
        """v052 E900.1181: no arquivo de quebra CRLF, vale a leitura com a quebra simples somada à do texto como está."""
        pedido = PEDIDO.replace("\n", "\r\n")
        self.conferir({
            "uma-ocorrencia": (pedido, troca(" nota", "")),
            "trecho-de-duas-linhas": (pedido, troca("DO nota\n DONO", "DO DONO")),
            "segunda-da-lista": (pedido, {"edits": [troca("aberto", "aberto hoje"), troca(" nota", "")]}),
            "so-no-texto-como-esta": (pedido, troca("nota\r\n DONO", "DONO")),
        }, 2)

    def test_edicao_em_pedido_com_quebra_dupla_segue_livre(self):
        pedido = PEDIDO.replace("\n", "\r\n")
        self.conferir({
            "fim-de-linha": (pedido, troca(" aviso", "")),
            "duas-linhas-comuns": (pedido, troca(" aviso\nDECISÃO", " x\nDECISÃO")),
            "longe-da-decisao-que-ja-existe": (COM_DECISAO.replace("\n", "\r\n"), troca(" aviso", "")),
        }, 0)

    def test_o_write_do_pedido_com_quebra_dupla_segue_como_antes(self):
        """O Write grava o `content` como veio: o mesmo texto de quebra CRLF não conta decisão nova."""
        pasta = Path(tempfile.mkdtemp(prefix="forge-juncao-"))
        self.addCleanup(shutil.rmtree, pasta, True)
        pedido = pasta / "docs" / "pedidos" / "p1.md"
        pedido.parent.mkdir(parents=True)
        texto = COM_DECISAO.replace("\n", "\r\n")
        pedido.write_bytes(texto.encode("utf-8"))
        self.assertFalse(conformidade.acrescenta_decisao(str(pedido), {"content": texto}))

    def test_apagar_sem_formar_decisao_segue_livre(self):
        self.conferir({
            "fim-de-linha": (PEDIDO, troca(" aviso", "")),
            "meio-de-linha": (PEDIDO, troca(" com", "")),
            "linha-inteira": (PEDIDO, troca("DECISÃO DO nota", "")),
            "linha-em-branco-depois": (PEDIDO.replace("nota\n", "nota\n\n"), troca(" nota", "")),
            "longe-da-decisao-que-ja-existe": (COM_DECISAO, troca(" aviso", "")),
            "lista-longe-da-decisao": (COM_DECISAO, {"edits": [troca(" aviso", ""), troca("aberto", "aberto hoje")]}),
        }, 0)

    def test_sem_texto_vazio_valem_so_as_leituras_de_antes(self):
        """A edição que só acrescenta depois da decisão, com aspas das duas formas na linha, segue como antes nesta guarda."""
        pasta = Path(tempfile.mkdtemp(prefix="forge-juncao-"))
        self.addCleanup(shutil.rmtree, pasta, True)
        pedido = pasta / "docs" / "pedidos" / "p1.md"
        pedido.parent.mkdir(parents=True)
        pedido.write_text('DECISÃO DO DONO: \u201ca\u201d e "b"\nfim\n', encoding="utf-8")
        velho = 'DECISÃO DO DONO: "a" e "b"\nfim'
        self.assertFalse(conformidade.acrescenta_decisao(str(pedido), troca(velho, velho + " novo")))


if __name__ == "__main__":
    unittest.main()
