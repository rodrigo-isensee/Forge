"""v052 E900.893 (SUG-DECISAO-COM-IDS-DE-ITENS): a decisão do dono com `itens: OP2, DC4` entra no brief que trata desses itens.

A função é pura: o pedido de exemplo fica numa pasta temporária e é lido pelo próprio `forge-check` (`decisoes_cobradas`)."""
import contextlib
import io
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from apoio_carregar import carregar  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from test_brief_volta_selada import _SemTestesHerdados  # noqa: E402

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


class ComPedido(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-decisao-ids-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.pedido = self.tmp / "docs" / "pedidos" / "exemplo.md"
        self.pedido.parent.mkdir(parents=True)
        self.pedido.write_text(PEDIDO, encoding="utf-8")
        self.cobradas = fc.decisoes_cobradas(self.tmp, self.pedido, PEDIDO)


class NoPedido(ComPedido):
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


class NoBrief(ComPedido):
    """v052 E900.1244: o `brief gerar` põe a referência curta, e a conferência avisa, sem reprovar, quando ela falta."""
    CURTA = f"- decisão de item do Entregar, leia na fonte: docs/pedidos/exemplo.md:8 · {DECISOES[1]}"
    LONGA = 'DECISÃO DO DONO (2026-01-01 10:08): itens: OP3: ' + "texto longo da decisão " * 20

    def linhas(self, entregar, cobre="E3.1", branch="melhoria/y"):
        return fc.linhas_da_referencia("exemplo", self.cobradas, cobre, branch, entregar)

    def avisos(self, entregar, decisoes, cobre="E3.1", branch="melhoria/y"):
        saida = fc.conferir_referencia(self.cobradas, {"Entregar": [entregar], "Decisões e restrições": decisoes},
                                       ("exemplo", fc.hash_das_decisoes(self.cobradas)), "exemplo", cobre, branch)
        self.assertEqual([t for t, reprova in saida if reprova], [])  # aviso, não recusa
        return [t for t, _ in saida if t.startswith("aviso:")]

    def test_gerador_poe_a_referencia_do_item_citado(self):
        self.assertEqual(self.linhas("- corrija OP2 (E3.1)")[1:], [self.CURTA])
        self.assertEqual(self.linhas("- corrija OP5 (E3.1)")[1:], [])

    def test_a_ja_copiada_inteira_nao_se_repete(self):
        linhas = self.linhas("- corrija OP9 (E1.1)", "E1.1", "melhoria/x")
        self.assertEqual(sum(DECISOES[6][:60] in linha for linha in linhas), 1)

    def test_referencia_e_curta(self):
        self.cobradas["fontes"][0][1].append((15, self.LONGA))
        linhas = self.linhas("- corrija OP3 (E3.1)")
        self.assertEqual(len(linhas), 2)
        self.assertLess(len(linhas[1]), 190)
        self.assertEqual(self.avisos("- corrija OP3 (E3.1)", linhas), [])

    def test_conferencia_avisa_a_que_falta(self):
        avisos = self.avisos("- corrija OP2 (E3.1)", self.linhas(""))
        self.assertEqual(len(avisos), 1, avisos)
        self.assertIn("docs/pedidos/exemplo.md:8 · DECISÃO DO DONO (2026-01-01 10:01) itens: OP2, DC4", avisos[0])
        self.assertEqual(self.avisos("- corrija OP5 (E3.1)", self.linhas("")), [])

    def test_conferencia_aceita_a_referencia_e_a_copia_inteira(self):
        for decisoes in (self.linhas("- OP2"), ["- " + DECISOES[1]], [self.CURTA.replace("md:8", "md:99")]):  # o número da linha muda
            with self.subTest(decisoes=decisoes):
                self.assertEqual(self.avisos("- corrija OP2 (E3.1)", decisoes), [])

    def test_brief_gerado_do_pedido_le_o_entregar(self):
        """O `montar_brief` lê os itens do texto da etapa, e o mesmo brief conferido não traz aviso."""
        texto = PEDIDO.replace("## Decisões", "## Etapas\n- E3.1 (dev-exemplo): corrigir OP2 no recurso.\n- E3.2 (dev-exemplo): OP21.\n\n## Decisões")
        self.pedido.write_text(texto, encoding="utf-8")
        with mock.patch.multiple(fc, pareceres_da_etapa=lambda *a, **k: [], estado_da_branch=lambda *a, **k: ([], []),
                                 pr_da_branch=lambda *a, **k: ({}, None), portao_na_branch=lambda *a, **k: (None, None),
                                 base_sha_real=lambda *a, **k: "b" * 40), contextlib.redirect_stderr(io.StringIO()):
            brief, rc, erros = fc.montar_brief(self.tmp, "exemplo", "forge:dev-exemplo", "melhoria/y", "develop", etapa="codigo", cobre="E3.1")
        self.assertEqual(rc, 0, erros)
        self.assertEqual(brief.count("decisão de item do Entregar"), 1)
        self.assertIn(self.CURTA.replace("md:8", "md:12"), brief)


class NaVolta(_SemTestesHerdados):
    """v052 E900.1244: o brief de volta traz a decisão do item do Entregar anterior e a do item citado num achado."""
    DO_ANTERIOR = 'DECISÃO DO DONO (2026-01-03 10:00): itens: OP5: "escreva em português".'  # OP5 não é etapa: o Entregar novo não o repete
    DO_ACHADO = 'DECISÃO DO DONO (2026-01-03 10:01): itens: OP7: "use a função f".'
    DE_OUTRO = 'DECISÃO DO DONO (2026-01-03 10:02): itens: OP8: "outro item".'

    def test_volta_traz_a_do_anterior_e_a_do_achado(self):
        anterior = self.brief_anterior.read_text(encoding="utf-8")
        self.brief_anterior.write_text(anterior.replace("- Documentação do recurso A", "- Documentação do OP5"), encoding="utf-8")
        with self.pedido.open("a", encoding="utf-8") as f:
            f.write("\n".join((self.DO_ANTERIOR, self.DO_ACHADO, self.DE_OUTRO)) + "\n")
        self.parecer(corpo="## Achados\n- A1 (bloqueante) src/app.txt:3 · o OP7 perde o erro\n")
        rc, saida = self.gerar()
        self.assertEqual(rc, 0, saida)
        curtas = [linha for linha in saida.splitlines() if linha.startswith("- decisão de item do Entregar")]
        self.assertEqual([linha.split(" · ", 1)[1] for linha in curtas], [self.DO_ANTERIOR, self.DO_ACHADO])
        aviso = "aviso: decisões: falta a de item do Entregar"
        rc_com, com = self.conferir(self.preenchido(saida))
        self.assertNotIn(aviso, com)
        rc_sem, sem = self.conferir(self.preenchido(saida.replace(curtas[1] + "\n", "")))
        self.assertIn(aviso, sem)
        self.assertEqual(rc_sem, rc_com)  # aviso, não recusa


class Casamento(unittest.TestCase):
    def test_campo_no_meio_da_frase_nao_deixa_duvida(self):
        """A fala `tabela de 15 itens: sim nos itens 1 e 2` não é o campo; o ID que segue `itens:` vale em qualquer lugar."""
        self.conferir(False, [('→ "a tabela de 15 itens: sim nos itens 1, 2"', "OP2"), ("vale para os itens: todos", "OP2")])
        self.conferir(True, [("vale para os itens: OP2 e DC4", "DC4"), (': "itens: todos"', "OP2"), ("(itens: todos)", "OP2"),
                             ("texto · itens: todos", "OP2")])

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
                             ("itens: SUG-ABC", "cartão SUG-ABC"), ("itens: [OP2]", "OP2/DC4"), ("**itens:** OP2", "OP2"),
                             ("vale para os itens: SUG-ABC", "cartão SUG-ABC")])  # no meio da frase não há dúvida: só o ID casa

    def test_todos_os_da_lista_valem(self):
        listas = ("OP2, DC4", "OP2 e DC4", "OP2, e DC4", "OP2; DC4", "OP2/DC4", "OP2 (parcial), DC4", "OP2. itens: DC4")
        for campo in ("itens:", "vale para os itens:"):  # no meio da frase não há dúvida: só o ID casa
            self.conferir(True, [(f"{campo} {lista}", "DC4") for lista in listas])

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
