"""v052 E900.893 (SUG-DECISAO-COM-IDS-DE-ITENS): a decisão do dono com `itens: OP2, DC4` entra no brief que trata desses itens.

A função é pura: o pedido de exemplo fica numa pasta temporária e é lido pelo próprio `forge-check` (`decisoes_cobradas`)."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from apoio_carregar import carregar  # noqa: E402

COBRE = ("bin/forge_decisao_ids.py",)
RAIZ = Path(__file__).resolve().parent.parent
fc = carregar("forge_check_decisao_por_ids", RAIZ / "bin" / "forge-check")
ids = carregar("forge_decisao_ids_teste", RAIZ / "bin" / "forge_decisao_ids.py")

DECISOES = [
    'DECISÃO DO DONO (2026-01-01 10:00): "regra geral".',
    'DECISÃO DO DONO (2026-01-01 10:01) itens: OP2, DC4: "use a função f".',
    'DECISÃO DO DONO (2026-01-01 10:02): "na E1.1 use a função g".',
    'DECISÃO DO DONO (2026-01-01 10:03) itens: OP21: "outro item".',
    'DECISÃO DO DONO (2026-01-01 10:04): "o item E1 sai na sexta".',
    'DECISÃO DO DONO (2026-01-01 10:05): "melhoria/x fica em rascunho".',
    'DECISÃO DO DONO (2026-01-01 10:06) itens: OP9: "E1.1 e melhoria/x também".',
    'DECISÃO DO DONO (2026-01-01 10:07): "E1.2 e E2 ficam".',
]
PEDIDO = "---\nid: exemplo\n---\n# Pedido\n\n## Decisões\n" + "\n".join(DECISOES) + "\n"


def entra(campo, texto):
    """True se a decisão com esse trecho entra no brief com esse texto, sem nenhuma já aplicável."""
    return bool(ids.com_itens([("p.md", [(1, f"DECISÃO DO DONO (2026-01-01 10:00) {campo}")])], [], texto))


class NoPedido(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-decisao-ids-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.pedido = self.tmp / "docs" / "pedidos" / "exemplo.md"
        self.pedido.parent.mkdir(parents=True)
        self.pedido.write_text(PEDIDO, encoding="utf-8")
        self.cobradas = fc.decisoes_cobradas(self.tmp, self.pedido, PEDIDO)

    def depois(self, cobre, branch, texto):
        antes = fc.decisoes_aplicaveis(self.cobradas, cobre, branch)
        return antes, ids.com_itens(self.cobradas["fontes"], antes, texto)

    def test_a_decisao_com_itens_entra_no_brief_que_cobre_os_itens(self):
        _, depois = self.depois("E3.1", None, "- corrija OP2 e DC4 (E3.1)")
        self.assertEqual([linha for _, _, linha in depois], [DECISOES[1]])

    def test_nenhuma_que_entrava_deixa_de_entrar(self):
        """Antes e depois, em cada etapa, branch e texto: o que entrava continua, na ordem do pedido e sem repetir."""
        comparadas = 0
        for cobre in (None, "E1.1", "E1.2", "E2.1", "E3.1"):
            for branch in (None, "—", "melhoria/x", "melhoria/y"):
                for texto in ("", "- sem item", "- OP2 (E1.1)", "- OP21, OP9 e DC4"):
                    with self.subTest(cobre=cobre, branch=branch, texto=texto):
                        antes, depois = self.depois(cobre, branch, texto)
                        self.assertEqual([d for d in antes if d not in depois], [])
                        self.assertEqual(depois, sorted(set(depois), key=lambda d: d[1]))
                        comparadas += len(antes)
        self.assertGreater(comparadas, 50)  # a comparação não passa vazia

    def test_a_que_nao_cita_item_do_brief_continua_fora(self):
        antes, depois = self.depois("E3.1", "melhoria/y", "- OP5 (E3.1)")
        self.assertEqual((antes, depois), ([], []))


class Casamento(unittest.TestCase):
    def conferir(self, esperado, casos):
        for campo, texto in casos:
            with self.subTest(campo=campo, texto=texto):
                self.assertIs(entra(campo, texto), esperado)

    def test_so_por_id_inteiro(self):
        self.conferir(False, [("itens: OP2", "OP21"), ("itens: OP21", "OP2"), ("itens: OP2", "XOP2"), ("itens: OP2", "9OP2"),
                              ("itens: OP2", "OP2-B"), ("itens: OP2.1", "OP2.10"), ("itens: OP2.1", "OP2.3"),
                              ("itens: SUG-A", "SUG-A-B"), ("itens: OP2", "")])

    def test_forma_do_id_nao_esconde_o_item(self):
        self.conferir(True, [("itens: OP2", "**OP2**."), ("itens: `OP2`, `DC4`", "faça DC4;"), ("ITENS : op2", "OP2"), ("item: OP2", "(OP2)"),
                             ("itens: SUG-ABC", "cartão SUG-ABC"), ("itens: [OP2]", "OP2/DC4"), ("**itens:** OP2", "OP2")])

    def test_todos_os_da_lista_valem(self):
        self.conferir(True, [(f"itens: {lista}", "DC4") for lista in ("OP2, DC4", "OP2 e DC4", "OP2, e DC4", "OP2; DC4", "OP2/DC4",
                                                                    "OP2 (parcial), DC4", "OP2. itens: DC4")])

    def test_item_e_subitem(self):
        self.conferir(True, [("itens: OP2", "OP2.1"), ("itens: OP2.1", "OP2")])

    def test_faixa_vale_pelos_do_meio(self):
        self.conferir(True, [(f"itens: {faixa}", "OP3") for faixa in ("OP2 a OP5", "OP2 a 5", "OP2-OP5", "OP2..OP5", "OP2 até op5")])
        self.conferir(True, [("itens: OP3", "OP2 a OP5"), ("itens: OP2 a OP5", "OP3.1"), ("itens: OP2-OP5", "OP5"), ("itens: OP2-OP5", "OP2")])
        self.conferir(False, [("itens: OP2 a OP5", "OP6"), ("itens: OP2 a OP5", "OP1"), ("itens: OP2 a OP5", "DC3"), ("itens: OP2 a OP5", "OP3-B"),
                              ("itens: OP3", "OP2 a DC5"), ("itens: OP2-3-4", "OP2")])

    def test_na_duvida_entra(self):
        self.conferir(True, [(f"itens: {lista}", "sem ID nenhum") for lista in (
            "", "todos", "2, 3", "R-REVIEW", "ADR-0012", "OP2, os demais", "OP2 e o resto", "OP2...", "OP2 etc", "OP5 a OP2", "OP2 a DC4",
            "OP2.1 a OP2.5", "OP2, 3")])
        self.conferir(True, [("itens: OP2. itens: todos", "sem ID nenhum")])

    def test_na_duvida_entra_com_palavra_em_maiusculas(self):
        """Nem `TODOS` nem `guarda-chuva` é ID: o campo não abre com ID, e a decisão entra."""
        self.conferir(True, [("itens: TODOS", "sem ID nenhum"), ("itens: guarda-chuva", "sem ID nenhum")])

    def test_lista_que_se_le_ate_o_fim_nao_deixa_duvida(self):
        self.conferir(False, [(f"itens: {lista}", "sem ID nenhum") for lista in (
            "OP2", "OP2, DC4.", "OP2; prazo sexta", "OP2 — aprovado", "OP2 (parcial)", "OP2 a OP5: use f", "SUG-ABC e OP2: f")])

    def test_sem_o_campo_nao_entra(self):
        self.conferir(False, [("OP2 aprovado", "OP2"), ("subitens: OP2", "OP2"), ("os itens ficam", "OP2")])

    def test_regra_e_adr_nao_sao_itens(self):
        self.conferir(False, [("itens: OP2. Motivo: R-REVIEW", "siga R-REVIEW"), ("itens: OP2. Motivo: ADR-0012", "ADR-0012")])


if __name__ == "__main__":
    unittest.main()
