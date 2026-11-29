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


def item(numero, head):
    return {"number": numero, "head": head, "papel": "integração"}


class PrDispensadoPeloQuadro(unittest.TestCase):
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

    def test_mesclado_e_a_espera_ficam_fora(self):
        quadro = ("## Pronto para fazer (WIP 5)\n" + CABECALHO
                  + "| O6 | vigia | v048 | forge:tech-lead | x | x | PR-1 #988 espera o conserto; PR-2 #1020 aprovado |\n"
                  + "| O2 | resto | v048 | forge:tech-lead | x | x | PR3 no #1003 (aberto, volta espera o conserto) |\n"
                  + "| SELO | a volta 1 do #1011 não sela; isentar | v048 | forge:tech-lead | x | x | origem |\n"
                  + "## Pronto\n" + CABECALHO
                  + "| GIT | git antigo | v048 | forge:devops-engineer | x | x | entregue pelo #1002 (2ed) |\n")
        self.assertEqual(self.parados(quadro), ["#1020 integração"])

    def test_pr_citado_sem_marca_segue_no_aviso(self):
        quadro = ("## Pronto para fazer (WIP 5)\n" + CABECALHO
                  + "| X | review do #988 e #1002 | v048 | forge:tech-lead | x | x | origem: #1003 |\n")
        self.assertEqual(self.parados(quadro), ["#988 integração", "#1002 integração", "#1003 integração",
                                                "#1011 integração", "#1020 integração"])

    def test_marca_em_outro_trecho_nao_dispensa(self):
        self.assertEqual(self.parados("| X | #988 aprovado; espera o dono · #1002 mesclado |\n"),
                         ["#988 integração", "#1003 integração", "#1011 integração", "#1020 integração"])

    def test_sem_quadro_nada_sai(self):
        self.assertEqual(len(vigia.prs_parados(FalsoHook(), self.pasta, [], self.agora)), 5)


if __name__ == "__main__":
    unittest.main()
