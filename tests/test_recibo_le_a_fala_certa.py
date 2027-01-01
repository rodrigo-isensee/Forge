"""RECIBO-FALSO-BLOQUEIO (v052 E900.1144): o aviso gravado entre o recibo e o agente da mesma mensagem não apaga o recibo.

O cliente grava uma mensagem do assistente em vários registros, um por bloco, com o mesmo `message.id`. O `recibo` lia o
registro do texto como fala final quando o seguinte era um aviso, começava o turno depois dele e perdia o recibo. Os
transcritos são de mentira. O hook roda como no `test_hook_recibo` (subprocesso, ambiente limpo, Python `-I`).
Mutantes: tests/mutantes/v052-recibo-le-a-fala-certa.json."""
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_hook_recibo as base  # noqa: E402
from test_hook_recibo import (  # noqa: E402
    CORPO, LINHA, SAIDA_DO_CONTADOR, agente, aviso, aviso_meta, chamada, contador, dono, fila, outra_sessao,
    resultado, texto)

sys.path.insert(0, str(base.HOOKS))
import recibo as hook_recibo  # noqa: E402
from _comum import Hook  # noqa: E402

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


def na_fila(**campos):
    """A mensagem que o dono manda no meio do turno, como o cliente a grava: `attachment`, não `user`."""
    return {"type": "attachment", "isSidechain": False, "attachment": {
        "type": "queued_command", "commandMode": "prompt", "origin": {"kind": "human"}, "prompt": "e agora?", **campos}}


IMAGEM = {"type": "image", "source": {"type": "base64", "data": "x"}}
FALA = json.dumps(dono("e agora?")).encode()
# fala do dono que `texto_do_dono` não lê: (registro, se antes dos 4 MB vale o contador depois dela)
NAO_LIDAS = {
    "imagem e texto": (dono([IMAGEM, {"type": "text", "text": "e agora?"}]), True), "só imagem": (dono([IMAGEM]), True),
    "só documento": (dono([{**IMAGEM, "type": "document"}]), True), "meio do turno": (na_fila(), True),
    "começa com <": (dono("<b>e agora?</b>"), False),
    "começa com <, em lista": (dono([{"type": "text", "text": "<b>e agora?</b>"}]), False),
    "bloco de tipo novo": (dono([{"type": "novo"}]), False), "sem mensagem": ({"type": "user"}, False),
    "junto de um resultado": (dono([*resultado("ok", id_="b1")["message"]["content"], IMAGEM]), False),
    "truncado colado à fala": (b'{"type":"assistant","mess' + FALA, False), "fala truncada": (FALA[:-5], False),
    "bytes nulos": (b"\0" * 20, False), "aninhada demais": (b"[" * 200_000, False)}


class RodadaMaiorQueALeitura(unittest.TestCase):
    """v052 E900.1608: o contador rodado na rodada vale mesmo fora dos 4 MB lidos do fim; o de antes do dono, não.
    Mutantes: tests/mutantes/v052-recibo-causas-restantes.json."""
    PASSA = ". Passa assim: esse texto antes da 1ª ferramenta do turno ("
    setUp = base.HookRecibo.setUp
    rodar = base.HookRecibo.rodar
    assertVolta = base.HookRecibo.assertVolta
    assertCala = base.HookRecibo.assertCala

    def test_contador_da_rodada_antes_da_leitura_cala(self):
        rodada = [dono(), *contador(SAIDA_DO_CONTADOR), ENCHE, texto(FINAL)]
        self.assertCala(self.rodar(FINAL, rodada))
        self.assertEqual(self.conferir(self.gravar(*rodada))[0], [])  # o erro interno também calaria o hook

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
        casos = {"fala em branco": json.dumps(dono("  ")), "não é objeto": '"forge-contador"', "linha em branco": "  ",
                 "resultado em lista": json.dumps(resultado("ok", em_lista=True, id_="b1"))}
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
        registros = [dono(), texto("Vou olhar."), *contador(SAIDA_DO_CONTADOR), agente(), texto(FINAL)]
        onde = f"{self.PASSA}o agente foi a 2ª).\n"
        r = self.rodar(FINAL, registros)
        self.assertVolta(r, f"{SEM_RECIBO}; refaça a fala{onde}")
        self.assertLessEqual(len(r.stderr.strip()), 215, "perto dos 200 da ADR 0003, item 1")
        for final in (CORPO, base.EM_INGLES):  # com outros motivos junto, a forma que passa sai inteira
            with self.subTest(final=final):
                r = self.rodar(final, registros)
                self.assertVolta(r, "abra com a linha do contador", SEM_RECIBO)
                self.assertTrue(r.stderr.endswith(onde), r.stderr)
                self.assertLessEqual(len(r.stderr.strip()), 280)

    def test_turno_que_comeca_antes_da_leitura_nao_ganha_ordem_de_ferramenta(self):
        fim = [*contador(SAIDA_DO_CONTADOR), agente(), texto(FINAL)]
        r = self.rodar(FINAL, [dono(), ENCHE, *fim])
        self.assertVolta(r, f"{self.PASSA}turno longo, lido só o fim).")
        r = self.rodar(FINAL, [dono(), ENCHE, texto(FINAL), aviso(), *fim])  # o turno começa dentro da leitura
        self.assertVolta(r, f"{self.PASSA}o agente foi a 2ª).")

    def test_recusa_sem_falta_de_recibo_nao_ganha_a_forma_do_recibo(self):
        self.assertNotIn("Passa assim", self.rodar(CORPO, [dono(), texto(CORPO)]).stderr)

    # recibo antes da leitura, no mesmo turno (A3 das revisões do PR 2074)
    def test_agente_sem_recibo_antes_da_leitura_volta(self):
        for nome, antes in {"contador antes": [*contador(SAIDA_DO_CONTADOR), agente()],
                            "contador depois": [agente(), *contador(SAIDA_DO_CONTADOR)]}.items():
            with self.subTest(nome):
                self.assertVolta(self.rodar(FINAL, [dono(), *antes, ENCHE, texto(FINAL)]), SEM_RECIBO)

    def test_contador_ou_dono_na_leitura_nao_le_mais_nada(self):
        antes = [dono(), agente(), *[chamada("Bash", {"command": "true"}, "b1")] * 50, ENCHE]
        casos = {"contador na leitura": ([*antes, *contador(SAIDA_DO_CONTADOR)], [], 4),  # o recibo só se procura ali
                 "dono na leitura": ([*antes, dono()], [RODE], 2), "nenhum dos dois": (antes, [RODE, SEM_RECIBO], 55)}
        for nome, (registros, esperados, linhas) in casos.items():
            with self.subTest(nome):
                motivos, abertas, _ = self.conferir(self.gravar(*registros, texto(FINAL)))
                self.assertEqual([m[:len(e)] for m, e in zip(motivos, esperados, strict=True)], esperados)
                self.assertLessEqual(abertas, linhas)

    def test_agente_com_recibo_antes_da_leitura_cala(self):
        antes = [*contador(SAIDA_DO_CONTADOR), texto(RECIBO), agente()]
        self.assertCala(self.rodar(FINAL, [dono(), *antes, ENCHE, texto(FINAL)]))

    # as duas leituras partem e decodificam a linha do mesmo jeito (A2 e A4)
    def gravar(self, *linhas):
        transcrito = self.tmp / "bytes.jsonl"
        transcrito.write_bytes(b"".join((x if isinstance(x, bytes) else json.dumps(x).encode()) + b"\n" for x in linhas))
        return str(transcrito)

    def test_fala_do_dono_com_separador_ou_byte_invalido_encerra_a_rodada(self):
        antigo = contador(SAIDA_DO_CONTADOR)
        for nome, colado in {"U+2028": "\u2028", "U+2029": "\u2029", "U+0085": "\x85", "DEL": "\x7f"}.items():
            fala = json.dumps(dono(f"e{colado}agora?"), ensure_ascii=False).encode()
            self.confere_a_fala(nome, antigo, fala)
        self.confere_a_fala("byte inválido", antigo, json.dumps(dono("e@agora?")).encode().replace(b"@", b"\xff"))

    # na dúvida sobre de quem é a linha antes da leitura, o contador de antes dela não vale
    def test_fala_do_dono_que_o_filtro_nao_le_antes_da_leitura_encerra_a_rodada(self):
        imagem = {"type": "image", "source": {"type": "base64", "data": "x"}}
        falas = {"imagem e texto": [imagem, {"type": "text", "text": "e agora?"}], "só imagem": [imagem],
                 "só documento": [{**imagem, "type": "document"}]}
        for nome, fala in falas.items():
            with self.subTest(nome):
                r = self.rodar(FINAL, [dono(), *contador(SAIDA_DO_CONTADOR), dono(fala), ENCHE, texto(FINAL)])
                self.assertVolta(r, RODE)
                self.assertCala(self.rodar(FINAL, [dono(fala), *contador(SAIDA_DO_CONTADOR), ENCHE, texto(FINAL)]))

    def test_saida_de_comando_local_antes_da_leitura_volta(self):
        novo = contador(SAIDA_DO_CONTADOR)
        for nome, fala in {"saída": "<local-command-stdout>ok</local-command-stdout>", "dono": "<b>e agora?</b>"}.items():
            for onde, antes in {"agente sem recibo antes dela": [agente(), dono(fala), *novo],
                                "contador antes dela": [*novo, dono(fala)]}.items():
                with self.subTest(nome, onde=onde):
                    self.assertVolta(self.rodar(FINAL, [dono(), *antes, ENCHE, texto(FINAL)]), RODE)
            with self.subTest(nome, onde="a dica"):
                r = self.rodar(FINAL, [dono(), dono(fala), ENCHE, agente(), texto(FINAL)])
                self.assertVolta(r, f"{self.PASSA}turno longo, lido só o fim).")

    def test_linha_ilegivel_antes_da_leitura_volta(self):
        fala = json.dumps(dono("e agora?")).encode()
        for nome, torta in {"truncado colado à fala": b'{"type":"assistant","mess' + fala, "fala truncada": fala[:-5],
                            "aninhada demais": b"[" * 200_000}.items():
            with self.subTest(nome):
                transcrito = self.gravar(dono(), *contador(SAIDA_DO_CONTADOR), torta, ENCHE, texto(FINAL))
                self.assertVolta(self.rodar(FINAL, transcript_path=transcrito), RODE)
                transcrito = self.gravar(dono(), torta, ENCHE, agente(), texto(FINAL))
                self.assertVolta(self.rodar(FINAL, transcript_path=transcrito), f"{self.PASSA}turno longo, lido só o fim).")

    def test_na_leitura_a_duvida_segue_como_antes(self):
        for nome, torta in {"ilegível": b'{"type":"user"', "começa com <": dono("<b>e agora?</b>")}.items():
            with self.subTest(nome):
                transcrito = self.gravar(dono(), *contador(SAIDA_DO_CONTADOR), torta, texto(FINAL))
                self.assertCala(self.rodar(FINAL, transcript_path=transcrito))
                self.assertEqual(self.conferir(transcrito)[0], [])  # o erro interno também calaria o hook

    # a fala que o filtro não lê, em toda posição: nenhum contador de antes dela passa se a base o recusava (E900.1660)
    def test_fala_nao_lida_nao_deixa_passar_o_contador_de_antes_dela(self):
        novo, fim = contador(SAIDA_DO_CONTADOR), texto(FINAL)
        for nome, (fala, abre) in NAO_LIDAS.items():
            voltam = {"fala no fim, contador antes dos 4 MB": [dono(), *novo, ENCHE, fala, fim],
                      "fala e resultado no fim, chamada antes": [dono(), novo[0], ENCHE, fala, novo[1], fim],
                      "os dois antes dos 4 MB, contador antes dela": [dono(), *novo, fala, ENCHE, fim]}
            calam = {"os dois no fim, contador antes dela": [dono(), ENCHE, *novo, fala, fim],
                     "os dois no fim, contador depois dela": [dono(), ENCHE, fala, *novo, fim],
                     "tudo nos 4 MB, contador antes dela": [dono(), *novo, fala, fim],
                     "fala antes dos 4 MB, contador no fim": [dono(), fala, ENCHE, *novo, fim]}
            (calam if abre else voltam)["os dois antes dos 4 MB, contador depois dela"] = [dono(), fala, *novo, ENCHE, fim]
            for onde, registros in voltam.items():
                with self.subTest(nome, onde=onde):
                    self.assertEqual([m[:len(RODE)] for m in self.conferir(self.gravar(*registros))[0]], [RODE])
            for onde, registros in calam.items():
                with self.subTest(nome, onde=onde):
                    self.assertEqual(self.conferir(self.gravar(*registros))[0], [])
            with self.subTest(nome, onde="no hook"):
                transcrito = self.gravar(dono(), *novo, ENCHE, fala, agente(), fim)
                self.assertVolta(self.rodar(FINAL, transcript_path=transcrito), RODE, f"{self.PASSA}turno longo, lido só o fim).")

    def test_mensagem_do_meio_do_turno_nao_apaga_o_recibo_nem_a_cobranca_dele(self):
        novo, fila_ = contador(SAIDA_DO_CONTADOR), na_fila()
        outra = [chamada("Bash", {"command": "true"}, "b1"), resultado("ok", id_="b1")]
        casos = {"agente sem recibo antes dela": ([agente(), fila_, *novo], [SEM_RECIBO]),
                 "recibo antes dela": ([texto(RECIBO), *outra, fila_, *novo, agente()], []),
                 "contador só antes de uma delas": ([fila_, *novo, fila_], [RODE])}
        for nome, (antes, esperados) in casos.items():
            with self.subTest(nome):
                motivos = self.conferir(self.gravar(dono(), *antes, ENCHE, texto(FINAL)))[0]
                self.assertEqual([m[:len(e)] for m, e in zip(motivos, esperados, strict=True)], esperados)

    def test_contador_depois_das_mensagens_do_meio_do_turno_se_procura_uma_vez_so(self):
        transcrito = self.gravar(dono(), *[na_fila()] * 30, *contador(SAIDA_DO_CONTADOR), ENCHE, texto(FINAL))
        with mock.patch.object(hook_recibo, "linha_do_contador", wraps=hook_recibo.linha_do_contador) as buscas:
            self.assertEqual(self.conferir(transcrito)[0], [])
        self.assertEqual(buscas.call_count, 3)  # ao passar dos 4 MB, na 1ª mensagem e na conferência

    def test_o_que_nao_e_fala_do_dono_no_fim_nao_impede_a_leitura_para_tras(self):
        casos = {"aviso": aviso(), "aviso meta": aviso_meta(), "outra sessão": outra_sessao(), "aviso na fila": fila(),
                 "outro agente na fila": na_fila(origin={"kind": "peer"}, isMeta=True), "fala em branco": dono("  "),
                 "notificação na fila": na_fila(commandMode="task-notification"), "linha em branco": b"  ",
                 "resultado": resultado("<ok>", id_="b1"), "não é objeto": b'"texto"'}
        for nome, registro in casos.items():
            with self.subTest(nome):
                transcrito = self.gravar(dono(), *contador(SAIDA_DO_CONTADOR), ENCHE, registro, texto(FINAL))
                self.assertEqual(self.conferir(transcrito)[0], [])

    def test_fala_do_dono_com_meio_par_substituto_so_encerra_a_rodada(self):
        fala, novo = dono("e \ud83d agora?"), contador(SAIDA_DO_CONTADOR)
        for nome, enche in {"na leitura": [], "antes da leitura": [ENCHE]}.items():
            with self.subTest(nome):
                self.assertCala(self.rodar(FINAL, transcript_path=self.gravar(fala, *novo, *enche, texto(FINAL))))
                velho = self.gravar(dono(), *novo, fala, *enche, texto(FINAL))
                self.assertVolta(self.rodar(FINAL, transcript_path=velho), RODE)

    def confere_a_fala(self, nome, antigo, fala):
        for onde, registros in {"antes da leitura": [fala, ENCHE], "na leitura": [ENCHE, fala]}.items():
            with self.subTest(nome, onde=onde):
                self.assertVolta(self.rodar(FINAL, transcript_path=self.gravar(*antigo, *registros, texto(FINAL))), RODE)

    def test_saida_do_contador_com_separador_ou_byte_invalido_vale_nas_duas_leituras(self):
        pedido, saida = contador(SAIDA_DO_CONTADOR + "\n@")
        for colado in ("\u2028".encode(), b"\xff"):
            linha = json.dumps(saida).encode().replace(b"@", colado)
            for onde, registros in {"antes": [pedido, linha, ENCHE], "na leitura": [ENCHE, pedido, linha]}.items():
                with self.subTest(colado=colado, onde=onde):
                    self.assertCala(self.rodar(FINAL, transcript_path=self.gravar(dono(), *registros, texto(FINAL))))

    # o trabalho tem teto e cresce em linha reta (A1); conta trabalho, não relógio
    def conferir(self, transcrito):
        """(motivos, linhas abertas, registros percorridos) da conferência no próprio processo."""
        hook = Hook("recibo")
        hook.entrada = {"transcript_path": transcrito, "last_assistant_message": FINAL}
        with mock.patch.object(hook_recibo, "texto_do_dono", wraps=hook_recibo.texto_do_dono) as abertas, \
                mock.patch.object(hook_recibo, "blocos", wraps=hook_recibo.blocos) as percorridos:
            return hook_recibo.falhas(hook, self.projeto)[0], abertas.call_count, percorridos.call_count

    def test_trabalho_cresce_em_linha_reta_com_as_chamadas_que_citam_o_contador(self):
        medidas = []
        for pares in (200, 400):
            citam = [r for i in range(pares) for r in contador("ok", comando="cat bin/forge-contador", id_=f"n{i}")]
            motivos, abertas, percorridos = self.conferir(self.gravar(dono(), *citam, ENCHE, texto(FINAL)))
            self.assertIn(RODE, motivos[0])
            self.assertGreaterEqual(abertas, 2 * pares)
            medidas.append((abertas, percorridos))
        for menor, maior in zip(*medidas):
            self.assertLess(maior, 2.1 * menor)

    def test_teto_de_bytes_vencido_volta(self):
        longe = [chamada("Bash", {"command": "true"}, f"b{i}") for i in range(50)]
        transcrito = self.gravar(dono(), *longe, *contador(SAIDA_DO_CONTADOR), ENCHE, texto(FINAL))
        self.assertEqual(self.conferir(transcrito)[0], [])
        with mock.patch.object(hook_recibo, "TETO_DA_RODADA", 4 * 1024 * 1024 + 3000):  # alcança o contador, não o dono
            motivos, abertas, _ = self.conferir(transcrito)
        self.assertIn(RODE, motivos[0])
        self.assertLess(abertas, 30)  # de 55
        transcrito = self.gravar(dono("e agora? " * 600), *contador(SAIDA_DO_CONTADOR), ENCHE, texto(FINAL))
        self.assertEqual(self.conferir(transcrito)[0], [])
        dentro_da_fala = Path(transcrito).stat().st_size - 2500  # a 1ª linha, a do dono, tem mais de 5 mil bytes
        with mock.patch.object(hook_recibo, "TETO_DA_RODADA", dentro_da_fala):
            self.assertIn(RODE, self.conferir(transcrito)[0][0])

    def test_teto_de_linhas_vencido_volta(self):
        nota = chamada("Bash", {"command": "true"}, "b1")
        transcrito = self.gravar(dono(), nota, *contador(SAIDA_DO_CONTADOR), *[nota] * 50, ENCHE, texto(FINAL))
        for teto, passa in ((57, True), (56, False), (20, False)):  # 56 linhas e a vazia do fim; em 56, só o dono fica de fora
            with self.subTest(teto=teto), mock.patch.object(hook_recibo, "TETO_DE_LINHAS", teto):
                motivos, abertas, _ = self.conferir(transcrito)
                self.assertEqual(motivos == [], passa, motivos)
                self.assertLessEqual(abertas, teto)

    def test_teto_de_linhas_nao_corta_as_linhas_do_fim(self):
        nota = chamada("Bash", {"command": "true"}, "b1")
        transcrito = self.gravar(dono(), *contador(SAIDA_DO_CONTADOR), *[nota] * 50, texto(FINAL))
        with mock.patch.object(hook_recibo, "TETO_DE_LINHAS", 5):
            self.assertEqual(self.conferir(transcrito)[0], [])

    def test_teto_vencido_diz_que_so_o_fim_do_turno_foi_lido(self):
        transcrito = self.gravar(dono(), ENCHE, agente(), texto(FINAL))
        for teto, onde in ((32 * 1024 * 1024, "o agente foi a 1ª"), (4 * 1024 * 1024 + 300, "turno longo")):
            hook = Hook("recibo")
            hook.entrada = {"transcript_path": transcrito, "last_assistant_message": FINAL}
            with self.subTest(teto=teto), mock.patch.object(hook_recibo, "TETO_DA_RODADA", teto):
                self.assertIn(onde, hook_recibo.falhas(hook, self.projeto)[1])

    def test_tetos_da_leitura_sao_finitos_e_maiores_que_a_janela(self):
        self.assertGreater(hook_recibo.TETO_DA_RODADA, hook_recibo.LEITURA_MAXIMA)
        self.assertLessEqual(hook_recibo.TETO_DA_RODADA, 32 * 1024 * 1024)
        self.assertLessEqual(hook_recibo.TETO_DE_LINHAS, 100_000)


if __name__ == "__main__":
    unittest.main()
