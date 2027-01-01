"""RECIBO-FALSO-BLOQUEIO (v052 E900.1144): o aviso gravado entre o recibo e o agente da mesma mensagem não apaga o recibo.

O cliente grava uma mensagem do assistente em vários registros, um por bloco, com o mesmo `message.id`. O `recibo` lia o
registro do texto como fala final quando o seguinte era um aviso, começava o turno depois dele e perdia o recibo. Os
transcritos são de mentira. O hook roda como no `test_hook_recibo` (subprocesso, ambiente limpo, Python `-I`).
Mutantes: tests/mutantes/v052-recibo-le-a-fala-certa.json."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_hook_recibo as base  # noqa: E402
from test_hook_recibo import (  # noqa: E402
    CORPO, LINHA, SAIDA_DO_CONTADOR, agente, aviso, aviso_meta, contador, dono, fila, outra_sessao, resultado, texto)

COBRE = ("hooks/recibo.py",)
RECIBO = f"{LINHA}\nEntendi; passei ao time."
FINAL = f"{LINHA}\n\n{CORPO}"
SEM_RECIBO = "recibo (texto que abre com a linha do contador) antes de acionar o agente"
AVISOS = {"aviso de tarefa": aviso, "relatório de agente": aviso_meta, "outra sessão": outra_sessao, "aviso na fila": fila}


def da_mensagem(id_, *registros):
    """Os registros de uma mensagem só do assistente, com o mesmo `message.id`, como o cliente a grava partida."""
    return [{**r, "message": {**r["message"], "id": id_}} for r in registros]


class ReciboNaMensagemPartida(unittest.TestCase):
    setUp = base.HookRecibo.setUp
    rodar = base.HookRecibo.rodar
    assertVolta = base.HookRecibo.assertVolta
    assertCala = base.HookRecibo.assertCala

    def turno(self, *registros):
        return self.rodar(FINAL, [dono(), *contador(SAIDA_DO_CONTADOR), *registros, resultado("lançado", id_="a1"),
                                  texto(FINAL)])

    def test_aviso_entre_o_recibo_e_o_agente_da_mesma_mensagem_cala(self):
        for nome, novo in AVISOS.items():
            with self.subTest(aviso=nome):
                recibo, chamada = da_mensagem("m1", texto(RECIBO), agente())
                self.assertCala(self.turno(recibo, novo(), chamada))

    def test_mesma_mensagem_partida_sem_a_linha_do_contador_volta(self):
        for nome, novo in AVISOS.items():
            with self.subTest(aviso=nome):
                nota, chamada = da_mensagem("m1", texto("Vou passar ao time agora."), agente())
                self.assertVolta(self.turno(nota, novo(), chamada), SEM_RECIBO)

    def test_agente_antes_do_recibo_na_mesma_mensagem_volta(self):
        chamada, recibo = da_mensagem("m1", agente(), texto(RECIBO))
        self.assertVolta(self.turno(chamada, recibo, aviso_meta()), SEM_RECIBO)

    def test_fala_final_de_outra_mensagem_nao_da_recibo_ao_agente_depois_do_aviso(self):
        for nome, novo in AVISOS.items():
            with self.subTest(aviso=nome):
                anterior, chamada = da_mensagem("m1", texto(FINAL)), da_mensagem("m2", agente())
                self.assertVolta(self.turno(*anterior, novo(), *chamada), SEM_RECIBO)

    def test_mensagens_sem_id_seguem_como_mensagens_distintas(self):
        for id_ in (None, 7, ["m1"]):
            with self.subTest(id=id_):
                anterior, chamada = da_mensagem(id_, texto(FINAL), agente())
                self.assertVolta(self.turno(anterior, aviso_meta(), chamada), SEM_RECIBO)

    def test_agente_sem_recibo_de_turno_fechado_nao_volta_com_ids(self):
        antigo = [*da_mensagem("m1", agente()), resultado("lançado", id_="a1"), *da_mensagem("m2", texto(FINAL))]
        recibo, chamada = da_mensagem("m3", texto(RECIBO), agente())
        self.assertCala(self.turno(*antigo, aviso_meta(), recibo, fila(), chamada))

    def test_fala_final_sem_a_linha_do_contador_volta_na_mensagem_partida(self):
        recibo, chamada = da_mensagem("m1", texto(RECIBO), agente())
        r = self.rodar(CORPO, [dono(), *contador(SAIDA_DO_CONTADOR), recibo, aviso_meta(), chamada])
        self.assertVolta(r, f"abra com a linha do contador: {LINHA}")
        self.assertNotIn(SEM_RECIBO, r.stderr)


RODE = "rode forge-contador --quadro"
ENCHE = resultado("x" * (4 * 1024 * 1024 + 1000), id_="grande")  # sozinho, passa dos 4 MB lidos do fim do transcrito


class RodadaMaiorQueALeitura(unittest.TestCase):
    """v052 E900.1608: o contador rodado na rodada vale mesmo fora dos 4 MB lidos do fim; o de antes do dono, não.
    Mutantes: tests/mutantes/v052-recibo-causas-restantes.json."""
    setUp = base.HookRecibo.setUp
    rodar = base.HookRecibo.rodar
    assertVolta = base.HookRecibo.assertVolta
    assertCala = base.HookRecibo.assertCala

    def test_contador_da_rodada_antes_da_leitura_cala(self):
        self.assertCala(self.rodar(FINAL, [dono(), *contador(SAIDA_DO_CONTADOR), ENCHE, texto(FINAL)]))

    def test_linha_errada_com_o_contador_antes_da_leitura_volta_com_a_certa(self):
        r = self.rodar(CORPO, [dono(), *contador(SAIDA_DO_CONTADOR), ENCHE, texto(CORPO)])
        self.assertVolta(r, f"abra com a linha do contador: {LINHA}")

    def test_contador_de_antes_da_fala_do_dono_volta(self):
        antigo = contador(SAIDA_DO_CONTADOR + "\nforge-contador: aviso")  # a saída real também cita o comando
        for nome, registros in {"dono antes da leitura": [dono(), ENCHE], "dono na leitura": [ENCHE, dono()]}.items():
            with self.subTest(nome):
                self.assertVolta(self.rodar(FINAL, [*antigo, *registros, texto(FINAL)]), RODE)

    def test_rodada_longa_sem_contador_volta(self):
        self.assertVolta(self.rodar(FINAL, [dono(), ENCHE, texto(FINAL)]), RODE)

    def test_contador_na_leitura_da_rodada_longa_cala(self):
        self.assertCala(self.rodar(FINAL, [dono(), ENCHE, *contador(SAIDA_DO_CONTADOR), texto(FINAL)]))

    def test_chamada_antes_da_leitura_com_a_saida_dentro_cala(self):
        pedido, saida = contador(SAIDA_DO_CONTADOR)
        self.assertCala(self.rodar(FINAL, [dono(), pedido, ENCHE, saida, texto(FINAL)]))

    def test_saida_partida_pelo_corte_da_leitura_cala(self):
        longa = SAIDA_DO_CONTADOR + "\n" + "x" * (4 * 1024 * 1024 + 1000)
        self.assertCala(self.rodar(FINAL, [dono(), *contador(longa), texto(FINAL)]))

    def test_registro_torto_e_dono_em_branco_antes_da_leitura_sao_pulados(self):
        casos = {"fala em branco": json.dumps(dono("  ")), "não é objeto": '"forge-contador"', "partido": '{"type":"user"'}
        for nome, torto in casos.items():
            with self.subTest(nome):
                antes, depois = [dono(), *contador(SAIDA_DO_CONTADOR)], [ENCHE, texto(FINAL)]
                transcrito = self.tmp / "torto.jsonl"
                transcrito.write_text("\n".join([*map(json.dumps, antes), torto, *map(json.dumps, depois)]) + "\n",
                                      encoding="utf-8")
                self.assertCala(self.rodar(FINAL, transcript_path=str(transcrito)))

    def test_contador_sem_o_quadro_mais_novo_nao_esconde_o_bom(self):
        cortado = contador(SAIDA_DO_CONTADOR.split("\n")[0], comando="forge-contador --quadro | head -1", id_="c2")
        self.assertCala(self.rodar(FINAL, [dono(), *contador(SAIDA_DO_CONTADOR), *cortado, ENCHE, texto(FINAL)]))

    def test_transcrito_que_nao_se_le_volta(self):
        vazio = self.tmp / "vazio.jsonl"
        vazio.touch()
        for caminho in (str(self.tmp / "ausente.jsonl"), None, str(vazio)):
            with self.subTest(caminho=caminho):
                self.assertVolta(self.rodar(FINAL, transcript_path=caminho), RODE)

    def test_a_recusa_do_recibo_diz_onde_faltou_e_a_forma_que_passa(self):
        r = self.rodar(FINAL, [dono(), texto("Vou olhar."), *contador(SAIDA_DO_CONTADOR), agente(), texto(FINAL)])
        self.assertVolta(r, f"{SEM_RECIBO}; recibo em texto antes da 1ª ferramenta (faltou até a 2ª); refaça a fala")


if __name__ == "__main__":
    unittest.main()
