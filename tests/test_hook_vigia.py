"""HOOK-TIME-PARADO-DESATUALIZADO (v048 E14.445): a parte "PR sem agente" do aviso de time parado deixa fora o PR que o
quadro dá por mesclado (`entregue pelo #1002`, lista de até 15 min) ou à espera (`#988 espera o conserto`). Sem rede:
lista e quadro são arquivos de uma pasta temporária."""
import json
import shutil
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "hooks"))
import agentes  # noqa: E402
import vigia  # noqa: E402

CABECALHO = "| ID | Cartão | Pedido | Responsável | Entrou | Na coluna desde | Obs. |\n|---|---|---|---|---|---|---|\n"


class FalsoHook:
    entrada = {"hook_event_name": "Stop", "session_id": "s1", "agent_type": "forge:jarvis"}

    def campo(self, chave):
        return self.entrada.get(chave)

    def registrar_erro(self, erro):
        raise AssertionError(f"erro inesperado no aviso: {erro!r}")


def item(numero, head):
    return {"number": numero, "head": head, "papel": "integração"}


class ComListaEQuadro(unittest.TestCase):
    def setUp(self):
        self.pasta = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.pasta, ignore_errors=True)
        self.agora = time.time()
        lista = self.pasta / vigia.NOME_DA_LISTA
        for alvo, nome, valor in ((agentes, "ler_config", lambda _h: {}),
                                  (agentes, "calcular_teto", lambda _c, ritmo=None: (2, "")),
                                  (vigia, "lista_de_prs", lambda _r: lista),
                                  (vigia, "quadro_do", lambda _r: self.pasta / "KANBAN.md")):
            remendo = mock.patch.object(alvo, nome, valor)
            remendo.start()
            self.addCleanup(remendo.stop)
        prs = [item(988, "melhoria/a"), item(1002, "melhoria/b"), item(1003, "melhoria/c"), item(1011, "melhoria/d"),
               item(1020, "melhoria/e")]
        lista.write_text(json.dumps({"versao": 1, "gravado_em": int(self.agora), "prs": prs}), encoding="utf-8")

    def parados(self, quadro):
        (self.pasta / "KANBAN.md").write_text(quadro, encoding="utf-8")
        return vigia.prs_parados(FalsoHook(), self.pasta, [], self.agora)


class PrDispensadoPeloQuadro(ComListaEQuadro):
    def test_mesclado_e_a_espera_ficam_fora(self):
        quadro = ("## Pronto para fazer (WIP 5)\n" + CABECALHO
                  + "| O6 | vigia | v048 | forge:tech-lead | x | x | PR-1 #988 espera o conserto; PR-2 #1020 aprovado |\n"
                  + "| O2 | resto | v048 | forge:tech-lead | x | x | PR3 no #1003 (aberto, volta espera o conserto) |\n"
                  + "| SELO | a volta 1 do #1011 não sela; isentar | v048 | forge:tech-lead | x | x | origem |\n"
                  + "## Pronto\n" + CABECALHO
                  + "| GIT | git antigo | v048 | forge:devops-engineer | x | x | entregue pelo #1002 (2ed) |\n")
        self.assertEqual(self.parados(quadro), ["#1011 integração", "#1020 integração"])  # "não sela" não é marca

    def test_pr_citado_sem_marca_segue_no_aviso(self):
        quadro = ("## Pronto para fazer (WIP 5)\n" + CABECALHO
                  + "| X | review do #988 e #1002 | v048 | forge:tech-lead | x | x | origem: #1003 |\n")
        self.assertEqual(self.parados(quadro), ["#988 integração", "#1002 integração", "#1003 integração",
                                                "#1011 integração", "#1020 integração"])

    def test_marca_em_outro_trecho_nao_dispensa(self):
        self.assertEqual(self.parados("| X | #988 aprovado; espera o dono · #1002 mesclado |\n"),
                         ["#988 integração", "#1003 integração", "#1011 integração", "#1020 integração"])

    def test_espera_em_coluna_encerrada_nao_dispensa(self):
        quadro = ("## Pronto\n" + CABECALHO + "| GIT | x | v048 | forge:tech-lead | x | x | #988 espera o conserto |\n"
                  + "## Fechado sem entrega\n" + CABECALHO + "| Y | x | v048 | x | x | x | #1003 depende de #1 |\n"
                  + "## Em andamento\n" + CABECALHO + "| Z | x | v048 | x | x | x | #1011 espera o dono |\n")
        self.assertEqual(self.parados(quadro), ["#988 integração", "#1002 integração", "#1003 integração",
                                                "#1020 integração"])

    def test_sem_quadro_nada_sai(self):
        self.assertEqual(len(vigia.prs_parados(FalsoHook(), self.pasta, [], self.agora)), 5)


class AvisoUmaLeitura(ComListaEQuadro):
    """Review A4: o Stop lê o quadro uma vez e o passa aos cartões livres e aos PRs dispensados."""

    def test_pr_dispensado_pelo_quadro_lido_no_stop(self):
        kanban = self.pasta / "KANBAN.md"
        kanban.write_text("## Em andamento\n" + CABECALHO + "| X | x | v048 | x | x | x | #988 espera o dono |\n",
                          encoding="utf-8")
        leituras, ler = [], vigia.ler_quadro
        for alvo, nome, valor in ((vigia, "sessao_do_jarvis", lambda _h: True),
                                  (vigia, "agentes_rodando", lambda _h, _r: []),
                                  (agentes, "transcript_da_sessao", lambda _h: None),
                                  (vigia, "ler_quadro", lambda c: (leituras.append(c), ler(c))[1])):
            remendo = mock.patch.object(alvo, nome, valor)
            remendo.start()
            self.addCleanup(remendo.stop)
        aviso = vigia.aviso_time_parado(FalsoHook(), self.pasta)
        self.assertEqual(aviso, "time parado: PR sem agente: #1002 integração, #1003 integração, #1011 integração e "
                                "mais 1; gargalo integração: 4 PRs; retome sem esperar o dono")
        self.assertEqual(leituras.count(kanban), 1)


class MarcaDoProprioPr(unittest.TestCase):
    """Sondas do review e da segurança (1e5d32d): a marca vale só para o PR a que se refere, inteira e sem negação."""

    def test_marca_vale_para_o_pr_logo_antes(self):
        self.assertEqual(vigia.prs_dispensados("| X | #988 espera o conserto do #1011 |"), {988})
        self.assertEqual(vigia.prs_dispensados("| X | revisar #1011 depois do #988 |"), {1011})
        self.assertEqual(vigia.prs_dispensados("| X | revisar #1011, #988 espera o conserto |"), {988})

    def test_mesclado_negado_nao_dispensa(self):
        self.assertEqual(vigia.prs_dispensados("| X | PR aberto: #1020 (rascunho), ainda não mesclado |"), set())
        self.assertEqual(vigia.prs_dispensados("| X | #1020 não mesclado, CI vermelho |"), set())
        self.assertEqual(vigia.prs_dispensados("| X | #1011 ainda não mesclado |"), set())

    def test_negacao_ate_duas_palavras_antes_e_sem_acento_nao_dispensa(self):
        """Review A5, QA A1, segurança A4 (ead7d60): não/nao/nunca até duas palavras antes, com espaço ou hífen."""
        for texto in ("#1020 ainda não foi mesclado", "#1020 nao mesclado", "#1011 não foi mesclado",
                      "#1011 nunca mesclado", "#1011 não-mesclado", "#1011 nao foi ainda mesclado"):
            with self.subTest(texto=texto):
                self.assertEqual(vigia.prs_dispensados(f"| X | {texto} |"), set())

    def test_negacao_longe_da_marca_nao_a_cala(self):
        self.assertEqual(vigia.prs_dispensados("| X | #1011 não tem CI vermelho, foi mesclado |"), {1011})
        self.assertEqual(vigia.prs_dispensados("| X | #1011 não mesclado; #1012 mesclado |"), {1012})

    def test_marca_sem_pr_antes_nao_dispensa(self):
        self.assertEqual(vigia.prs_dispensados("| X | espera o conserto do #1011 |"), set())

    def test_marca_dentro_de_outra_palavra_nao_dispensa(self):
        self.assertEqual(vigia.prs_dispensados("| X | #1020 CI vermelho, resultado esperado era verde |"), set())
        self.assertEqual(vigia.prs_dispensados("| X | #1011 resultado esperado: verde |"), set())
        self.assertEqual(vigia.prs_dispensados("| X | #1011 (inesperado) |"), set())

    def test_entregue_pelo_vale_so_para_o_pr_logo_depois(self):
        self.assertEqual(vigia.prs_dispensados("| X | entregue pelo #1002, revisar #1020 |"), {1002})
        self.assertEqual(vigia.prs_dispensados("| X | entregue pelo agente, revisar #1020 |"), set())


class VarreduraLinear(unittest.TestCase):
    """Segurança A3 e sondas S5 e S6 (ead7d60): uma passada por trecho; o Stop morre aos 10 s."""

    def assert_rapido(self, texto, esperado):
        inicio = time.perf_counter()
        self.assertEqual(vigia.prs_dispensados(texto), esperado)
        self.assertLess(time.perf_counter() - inicio, 1.0)

    def test_linha_de_400_kb(self):
        self.assert_rapido("| " + "#1 espera " * 40000 + "|", {1})

    def test_linha_de_100_kb(self):
        self.assert_rapido("| " + "#1 espera " * 10000 + "|", {1})

    def test_negacoes_repetidas(self):
        self.assert_rapido("| #1 " + "não - " * 40000 + "|", set())
        self.assert_rapido("| #1 " + "nunca foi " * 40000 + "|", set())


if __name__ == "__main__":
    unittest.main()
