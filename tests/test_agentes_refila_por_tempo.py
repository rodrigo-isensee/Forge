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

AID, OUTRO, agentes = base.AID, base.OUTRO, base.agentes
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
        self.assertEqual(agentes.caidos_por_tempo([self.vencido(desde=float("nan"))], self.agora, 7200, lambda _a: None), [])

    def test_agente_com_notificacao_terminal_nao_vira(self):
        self.assertEqual(agentes.caidos_por_tempo([self.vencido()], self.agora, 7200, lambda _a: "completed"), [])
        self.assertEqual(len(agentes.caidos_por_tempo([self.vencido()], self.agora, 7200, lambda _a: None)), 1)

    def test_erro_num_registro_deixa_so_ele_fora(self):
        def parado(registro):
            if registro["id"] == AID:
                raise ValueError("leitura falhou")
            return None
        lista = agentes.caidos_por_tempo([self.vencido(), self.vencido(id=OUTRO)], self.agora, 7200, parado)
        self.assertEqual([i["id"] for i in lista], [OUTRO])

    def test_fim_do_agente_fecha_o_interrompido_do_mesmo_id(self):
        self.semear([], [self.interrompido(motivo="tempo"), self.interrompido(id=OUTRO, motivo="tempo")])
        with mock.patch.object(agentes, "uso_do_agente", return_value=None):
            self.evento("SubagentStop", agent_id=AID)
        self.assertEqual([i["id"] for i in self.gravado()["interrompidos"]], [OUTRO])


if __name__ == "__main__":
    unittest.main()
