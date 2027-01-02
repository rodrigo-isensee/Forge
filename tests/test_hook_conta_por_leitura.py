"""v052 E900.1844: o hook `conformidade` conta as linhas `DECISÃO DO DONO` do pedido em cada leitura do arquivo (a do
`splitlines()` e a do LF), e a conta de uma não completa a da outra. Write, Edit e MultiEdit; as edições que não mudam
a decisão seguem livres, também em arquivo CRLF."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
import test_historico_sem_remover_selo as historico  # noqa: E402  (o módulo: a classe importada rodaria aqui de novo)
from test_historico_sem_remover_selo import DECISAO, MOTIVO, P1, PEDIDO, dados, troca  # noqa: E402
from test_hooks import modulos_dos_hooks  # noqa: E402

COBRE = ("hooks/conformidade.py",)
QUEBRAS = {"cr": "\r", "vt": "\x0b", "ff": "\x0c", "fs": "\x1c", "gs": "\x1d", "rs": "\x1e", "nel": "\x85",
           "ls": "\u2028", "ps": "\u2029"}
FORMAS = {"simples": DECISAO, "numerada": "1. " + DECISAO, "negrito": "**" + DECISAO + "**",
          "data": "- 2026-11-09 09:00: " + DECISAO}


def pelas_ferramentas(nome, pedido, velho, novo):
    """A mesma mudança no `pedido` pelo Write, pelo Edit e pelo MultiEdit (a 2.ª edição dele)."""
    casos = {f"{nome}-write": dados("Write", {"file_path": P1, "content": pedido.replace(velho, novo, 1)}),
             f"{nome}-edit": dados("Edit", {"file_path": P1, **troca(velho, novo)}),
             f"{nome}-multiedit": dados("MultiEdit", {"file_path": P1, "edits": [troca("aberto", "aberto hoje"),
                                                                                  troca(velho, novo)]})}
    for caso in casos.values():
        caso["arquivos"]["docs/pedidos/p1.md"] = pedido
    return casos


class ContaPorLeitura(unittest.TestCase):
    def conferir(self, casos, espera):
        for nome, (codigo, erro) in historico.HistoricoSemRemoverSelo.rodar_todos(self, casos).items():
            with self.subTest(caso=nome):
                self.assertEqual(codigo, espera, erro)
                if espera:
                    self.assertIn(MOTIVO, erro)

    def test_a_decisao_conta_em_cada_leitura(self):
        """Cada quebra do `splitlines()` no lugar do LF, antes ou depois da decisão, em cada forma que o leitor lê."""
        casos = {}
        for nome, quebra in QUEBRAS.items():
            for forma, linha in FORMAS.items():
                pedido = PEDIDO.replace(DECISAO, "nota\n" + linha)
                casos |= pelas_ferramentas(f"{nome}-{forma}-antes", pedido, "nota\n" + linha, "nota" + quebra + linha)
            pedido = PEDIDO.replace(DECISAO, DECISAO + "\nnota")
            casos |= pelas_ferramentas(f"{nome}-depois", pedido, DECISAO + "\nnota", DECISAO + quebra + "nota")
        self.assertEqual(len(casos), 9 * (4 + 1) * 3)
        self.conferir(casos, 2)

    def test_a_decisao_repetida_conta_cada_vez(self):
        """O multiconjunto: das duas linhas iguais, a que muda numa leitura só também falta."""
        linha = FORMAS["numerada"]
        pedido = PEDIDO.replace(DECISAO, f"{linha}\nnota\n{linha}")
        self.conferir(pelas_ferramentas("repetida", pedido, "nota\n" + linha, "nota\x0b" + linha), 2)

    def test_edicao_que_nao_muda_a_decisao_segue_livre(self):
        casos = {}
        for forma, linha in FORMAS.items():
            pedido = PEDIDO.replace(DECISAO, "nota\n\n\n" + linha)
            casos |= pelas_ferramentas(f"{forma}-em-branco", pedido, "nota\n\n\n" + linha, "nota\n" + linha)
            del casos[f"{forma}-em-branco-multiedit"]  # muda também outra linha: fora da exceção das linhas em branco
            casos |= pelas_ferramentas(f"{forma}-texto-antes", pedido, "nota\n", "nota mudada\n")
            casos |= pelas_ferramentas(f"{forma}-linha-depois", pedido, linha + "\n", linha + "\nnota nova\n")
        quebra_no_comum = PEDIDO.replace("pedido curto", "pedido\x0bcurto")
        casos |= pelas_ferramentas("quebra-longe-da-decisao", quebra_no_comum, "pedido\x0bcurto", "pedido curto")
        # o arquivo CRLF: o Edit o lê com a quebra simples; o Write guarda a quebra ou a troca pela simples
        crlf = PEDIDO.replace(DECISAO, FORMAS["numerada"]).replace("\n", "\r\n")
        casos |= pelas_ferramentas("crlf", crlf, "pedido curto", "pedido breve")
        so_numerada = f"# Pedido p1\n\n{FORMAS['numerada']}\n\n## Histórico\n- 2026-10-30: aberto\n"
        casos["crlf-vira-lf"] = dados("Write", {"file_path": P1, "content": so_numerada})
        casos["crlf-vira-lf"]["arquivos"]["docs/pedidos/p1.md"] = so_numerada.replace("\n", "\r\n")
        self.assertEqual(len(casos), 4 * (2 + 3 + 3) + 3 + 3 + 1)
        self.conferir(casos, 0)

    def test_citacao_da_frase_e_texto_ilegivel_nao_contam(self):
        """A frase no meio da linha é citação, não decisão; o que não é str vale vazio (falha fechada na comparação)."""
        ler = modulos_dos_hooks()[1].decisoes_do_lf
        self.assertEqual(ler("nota: " + DECISAO + "\n"), {})
        self.assertEqual(ler(f"{DECISAO}\r\n{DECISAO}\n"), {DECISAO: 2})
        for texto in (None, b"x", 3):
            with self.subTest(texto=texto):
                self.assertEqual(ler(texto), {})


if __name__ == "__main__":
    unittest.main()
