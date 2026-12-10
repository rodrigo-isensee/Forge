"""M2-REFILA-POR-TEMPO (v048, E14.1136): o agente iniciado, com brief selado, cujo registro passa do prazo (expiracao_horas) não
some sem rastro: vai para `interrompidos` com o motivo `tempo`, como o de sessão morta vai com `sessao`. É o registro que a fila lê
para recolocar o item. Não entra o agente que acabou (notificação terminal), a reserva que nunca começou nem o registro sem brief;
o `SubagentStop` do mesmo id fecha o item. É só registro: nenhum teste aqui libera ou recusa disparo a mais do que antes."""
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_agentes_interrompidos as base  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)

AID, OUTRO, SESSAO, agentes = base.AID, base.OUTRO, base.SESSAO, base.agentes
ALHEIA = "9f8e7d6c-1111-4222-8333-944455556666"
VELHO = 3 * 3600  # acima do prazo padrão (2 h)


class CaiuPorTempo(base.Base):
    def vencido(self, **campos):
        return self.registro(**{"desde": self.agora - VELHO, "pid": os.getpid(), **campos})

    def test_agente_iniciado_fora_do_prazo_vai_para_interrompidos_com_motivo_tempo(self):
        self.semear([self.vencido()])
        self.evento()
        estado = self.gravado()
        self.assertEqual(estado["agentes"], [])
        (item,) = estado["interrompidos"]
        self.assertEqual((item["id"], item["motivo"], item["briefs"]), (AID, "tempo", self.briefs()))
        self.assertAlmostEqual(item["desde"], self.agora - VELHO, delta=1)
        self.assertNotIn("pid", item)

    def test_sessao_morta_dentro_do_prazo_segue_com_motivo_sessao(self):
        self.semear([self.registro()])
        self.evento()
        self.assertEqual(self.gravado()["interrompidos"][0]["motivo"], "sessao")

    def test_dentro_do_prazo_com_sessao_viva_fica_nos_agentes(self):
        self.semear([self.registro(pid=os.getpid())])
        self.evento()
        estado = self.gravado()
        self.assertEqual([a["id"] for a in estado["agentes"]], [AID])
        self.assertEqual(estado["interrompidos"], [])

    def test_sem_brief_ou_sem_id_de_agente_nao_vira(self):
        for campos in ({"briefs": []}, {"id": None}, {"id": "x\nforjado"}):
            with self.subTest(campos=campos):
                self.semear([self.vencido(**campos)])
                self.evento()
                self.assertEqual(self.gravado()["interrompidos"], [])

    def test_desde_nao_finito_nao_vira(self):
        self.assertEqual(agentes.caidos_por_tempo([self.vencido(desde=float("nan"))], self.agora, 7200, lambda _a: None, SESSAO), [])

    def test_agente_com_notificacao_terminal_nao_vira(self):
        self.assertEqual(agentes.caidos_por_tempo([self.vencido()], self.agora, 7200, lambda _a: "completed", SESSAO), [])
        self.assertEqual(len(agentes.caidos_por_tempo([self.vencido()], self.agora, 7200, lambda _a: None, SESSAO)), 1)

    def test_erro_num_registro_deixa_so_ele_fora(self):
        def parado(registro):
            if registro["id"] == AID:
                raise ValueError("leitura falhou")
            return None
        lista = agentes.caidos_por_tempo([self.vencido(), self.vencido(id=OUTRO)], self.agora, 7200, parado, SESSAO)
        self.assertEqual([i["id"] for i in lista], [OUTRO])

    def test_fim_do_agente_fecha_o_interrompido_do_mesmo_id(self):
        self.semear([], [self.interrompido(motivo="tempo"), self.interrompido(id=OUTRO, motivo="tempo")])
        with mock.patch.object(agentes, "uso_do_agente", return_value=None):
            self.evento("SubagentStop", agent_id=AID)
        self.assertEqual([i["id"] for i in self.gravado()["interrompidos"]], [OUTRO])


class OutraSessao(base.Base):
    """AGENTES-STATUS-TEMPO-SEM-QUEDA (v049): o `Liberacao.status` não lê o transcript de outra sessão, então o vencido alheio não
    tem prova de queda; sai do estado sem rastro, como no `vigentes`, e não vira `tempo` (que relançaria um agente talvez acabado)."""
    vencido = CaiuPorTempo.vencido

    def test_vencido_de_outra_sessao_sai_sem_virar_interrompido(self):  # ataque 1
        self.semear([self.vencido(sessao=ALHEIA)])
        self.evento()
        estado = self.gravado()
        self.assertEqual((estado["agentes"], estado["interrompidos"]), ([], []))

    def test_vencido_da_mesma_sessao_sem_notificacao_segue_tempo(self):  # ataque 2
        self.semear([self.vencido(sessao=SESSAO)])
        self.evento()
        self.assertEqual([i["motivo"] for i in self.gravado()["interrompidos"]], ["tempo"])

    def test_mesma_sessao_com_notificacao_terminal_nao_vira(self):  # ataque 3
        self.assertEqual(agentes.caidos_por_tempo([self.vencido()], self.agora, 7200, lambda _a: "completed", SESSAO), [])

    def test_sessao_ausente_vazia_ou_nao_texto_conta_como_outra(self):  # ataque 4
        sem = self.vencido(id=OUTRO)
        del sem["sessao"]
        lista = [sem, self.vencido(id=OUTRO, sessao=""), self.vencido(id=OUTRO, sessao=7), self.vencido(id=OUTRO, sessao=None),
                 self.vencido()]
        self.assertEqual([i["id"] for i in agentes.caidos_por_tempo(lista, self.agora, 7200, lambda _a: None, SESSAO)], [AID])

    def test_sem_session_id_no_hook_nada_vira_tempo(self):  # ataque 5
        for sessao in (None, "", 7):
            with self.subTest(sessao=sessao):
                vencido = self.vencido(sessao=sessao)  # o registro com a mesma sessão inválida do hook também não vira
                self.assertEqual(agentes.caidos_por_tempo([vencido], self.agora, 7200, lambda _a: None, sessao), [])
        self.semear([self.vencido()])
        self.evento(session_id=None)
        self.assertEqual((self.gravado()["agentes"], self.gravado()["interrompidos"]), ([], []))

    def test_outra_sessao_dentro_do_prazo_segue_vigente(self):  # ataque 6
        self.semear([self.registro(sessao=ALHEIA, pid=os.getpid())])
        self.evento()
        estado = self.gravado()
        self.assertEqual(([a["id"] for a in estado["agentes"]], estado["interrompidos"]), ([AID], []))

    def test_escrita_sob_a_trava_pesado_outra_sessao_nao_vira_e_a_mesma_segue(self):  # ataque 7
        (self.tmp / ".forge" / "run" / "pesado.json").write_text(
            '{"desde": %f, "pid": %d}' % (self.agora, os.getpid()), encoding="utf-8")
        self.semear([self.vencido(sessao=ALHEIA), self.vencido(id=OUTRO)])
        self.evento()
        self.assertEqual([(i["id"], i["motivo"]) for i in self.gravado()["interrompidos"]], [(OUTRO, "tempo")])


if __name__ == "__main__":
    unittest.main()
