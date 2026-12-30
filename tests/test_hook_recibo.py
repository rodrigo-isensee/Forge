"""RECIBO-CONTADOR-PELO-HOOK (v048 E14.854): o hook `recibo` no Stop do Jarvis devolve a fala ao dono uma vez (saída 2,
uma linha no stderr) quando um agente é acionado sem recibo antes, quando a fala não abre com a linha montada da saída do
`forge-contador --quadro` da rodada, ou quando a rodada fala em outro idioma que o do dono. Cada guarda tem o seu caso de
falha e o de passagem. O hook roda em subprocesso com ambiente limpo e Python `-I` (o lançador põe hooks/ no caminho, como
o `python3 -s -E` do hooks.json faz pelo diretório do script). Mutantes: tests/mutantes/v048-recibo-contador-hook*.json."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
HOOKS = RAIZ / "hooks"
LANCADOR = "import runpy, sys; sys.path.insert(0, sys.argv[1]); runpy.run_path(sys.argv[2], run_name='__main__')"

LINHA = "0.48.5: 7 de 20 · para fazer: 59"
SAIDA_DO_CONTADOR = ("0.48.5: 7 de 20 (develop do origin em 7cc653a3b1b7)\n"
                     "backlog: 72 abertos (Pronto para fazer 59 · Em andamento 13) · versões que faltam: 4")
VAZIO = "0.48.5: 7 de 20\nbacklog: 0 abertos (nenhum) · versões que faltam: 0"
CORPO = "Terminei a conferência e não ficou nada pendente; o quadro está em dia e já pode ver."
EM_INGLES = "I finished the review and it is ready; you can check the branch now, that was the plan."
FILA_DO_CLIENTE = {"type": "queue-operation", "operation": "enqueue"}  # contabilidade que o cliente grava sozinho
AVISO_DO_CLIENTE = {"type": "system", "subtype": "informational"}  # idem: não é fala nem fecha turno


def dono(texto="como estamos?"):
    return {"type": "user", "message": {"content": texto}}


def resultado(texto, em_lista=False, id_="t1"):
    conteudo = [{"type": "text", "text": texto}] if em_lista else texto
    return {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": id_, "content": conteudo}]}}


def chamada(nome, entrada, id_):
    return {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": id_, "name": nome, "input": entrada}]}}


def contador(saida, em_lista=False, comando="bin/forge-contador --quadro", id_="c1"):
    """O Bash que chama o contador e o resultado dele (só esse resultado dita a linha)."""
    return [chamada("Bash", {"command": comando}, id_), resultado(saida, em_lista, id_)]


def aviso():
    """O aviso de agente terminado: abre turno novo do Jarvis sem ser fala do dono."""
    return {"type": "user", "promptSource": "system", "origin": {"kind": "task-notification"},
            "message": {"content": "<task-notification>\n<task-id>a0123456789abcdef</task-id>\n<status>completed</status>"}}


def aviso_meta():
    """O aviso de agente como o cliente real o grava: `user` com marca `isMeta` verdadeira (v049 E1.437)."""
    return {**aviso(), "isMeta": True}


def outra_sessao():
    """A mensagem de outra sessão: `user` de origem que não é `human`, com marca `is*` (v049 E1.437)."""
    return {"type": "user", "isMeta": True, "origin": {"kind": "peer"},
            "message": {"content": [{"type": "text", "text": "mensagem de outra sessão"}]}}


def fila():
    """O aviso na fila do cliente: registro que nem é `user` (`attachment` com `queued_command`, v049 E1.437)."""
    return {"type": "attachment", "attachment": {"type": "queued_command", "prompt": "<task-notification>"}}


def texto(t):
    return {"type": "assistant", "message": {"content": [{"type": "text", "text": t}]}}


def agente(nome="Agent"):
    return {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "a1", "name": nome, "input": {}}]}}


class HookRecibo(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-recibo-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.projeto = self.tmp / "proj"
        (self.projeto / ".git").mkdir(parents=True)
        (self.projeto / ".forge").mkdir()
        (self.projeto / ".forge" / "versao").write_text("0.0.0\n", encoding="utf-8")
        (self.tmp / "home").mkdir()

    def rodar(self, mensagem, registros=(), agente_da_sessao="forge:jarvis", **extra):
        transcrito = self.tmp / "t.jsonl"
        transcrito.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in registros), encoding="utf-8")
        entrada = {"hook_event_name": "Stop", "session_id": "s1", "cwd": str(self.projeto),
                   "transcript_path": str(transcrito), **extra}
        if agente_da_sessao is not None:
            entrada["agent_type"] = agente_da_sessao
        if mensagem is not None:
            entrada["last_assistant_message"] = mensagem
        ambiente = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.tmp / "home"), "LANG": "C.UTF-8"}
        return subprocess.run([sys.executable, "-I", "-c", LANCADOR, str(HOOKS), str(HOOKS / "recibo.py")],
                              input=json.dumps(entrada), capture_output=True, text=True, env=ambiente,
                              cwd=self.projeto, timeout=60)

    def assertVolta(self, r, *trechos):
        self.assertEqual((r.returncode, r.stdout), (2, ""), r.stderr)
        self.assertTrue(r.stderr.startswith("R-CONFORMIDADE: fala ao dono fora das ordens: "), r.stderr)
        self.assertEqual(r.stderr.count("\n"), 1, "uma linha só (ADR 0003, item 1)")
        for trecho in trechos:
            self.assertIn(trecho, r.stderr)

    def assertCala(self, r):
        self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""))
        self.assertFalse((self.projeto / ".forge" / "run" / "erros.log").exists(), "o silêncio não é erro interno")

    # linha do contador
    def test_linha_igual_a_do_contador_da_rodada_cala(self):
        self.assertCala(self.rodar(f"{LINHA}\n\n{CORPO}", [dono(), *contador(SAIDA_DO_CONTADOR)]))

    def test_saida_do_contador_em_lista_de_blocos_tambem_vale(self):
        self.assertCala(self.rodar(f"{LINHA}\n\n{CORPO}", [dono(), *contador(SAIDA_DO_CONTADOR, em_lista=True)]))

    def test_numero_diferente_do_contador_volta_com_a_linha_certa(self):
        r = self.rodar(f"0.48.5: 7 de 20 · para fazer: 58\n\n{CORPO}", [dono(), *contador(SAIDA_DO_CONTADOR)])
        self.assertVolta(r, f"abra com a linha do contador: {LINHA}")

    def test_linha_fora_do_comeco_volta(self):
        r = self.rodar(f"{CORPO}\n{LINHA}", [dono(), *contador(SAIDA_DO_CONTADOR)])
        self.assertVolta(r, f"abra com a linha do contador: {LINHA}")

    def test_sem_o_contador_na_rodada_volta_pedindo_a_ferramenta(self):
        self.assertVolta(self.rodar(f"{LINHA}\n\n{CORPO}", [dono()]), "rode forge-contador --quadro")

    def test_contador_de_antes_da_fala_do_dono_nao_vale(self):
        r = self.rodar(f"{LINHA}\n\n{CORPO}", [*contador(SAIDA_DO_CONTADOR), dono()])
        self.assertVolta(r, "rode forge-contador --quadro")

    def test_contador_sem_quadro_nao_vale(self):
        r = self.rodar(f"{LINHA}\n\n{CORPO}", [dono(), *contador(SAIDA_DO_CONTADOR.split("\n")[0])])
        self.assertVolta(r, "rode forge-contador --quadro")

    def test_quadro_sem_pronto_para_fazer_conta_zero(self):
        saida = "0.48.5: 7 de 20\nbacklog: 3 abertos (Em andamento 3) · versões que faltam: 1"
        self.assertCala(self.rodar(f"0.48.5: 7 de 20 · para fazer: 0\n\n{CORPO}", [dono(), *contador(saida)]))
        r = self.rodar(f"0.48.5: 7 de 20 · para fazer: 3\n\n{CORPO}", [dono(), *contador(saida)])
        self.assertVolta(r, "abra com a linha do contador: 0.48.5: 7 de 20 · para fazer: 0")

    # quadro sem cartões (v049 E1.287): um quadro velho de 1 linha deu "0 abertos" e o hook impôs "para fazer: 0"
    def test_quadro_sem_cartoes_nao_impoe_o_para_fazer(self):
        for fazer in ("0", "59"):
            with self.subTest(fazer=fazer):
                r = self.rodar(f"0.48.5: 7 de 20 · para fazer: {fazer}\n\n{CORPO}", [dono(), *contador(VAZIO)])
                self.assertCala(r)

    def test_quadro_sem_cartoes_ainda_impoe_a_versao_e_a_forma(self):
        for primeira in ("0.48.5: 6 de 20 · para fazer: 59", "0.48.5: 7 de 20 · para fazer: x", CORPO):
            with self.subTest(primeira=primeira):
                r = self.rodar(f"{primeira}\n\n{CORPO}", [dono(), *contador(VAZIO)])
                self.assertVolta(r, "abra com a linha do contador: 0.48.5: 7 de 20 · para fazer: P (o quadro lido")

    def test_quadro_sem_cartoes_depois_do_bom_tambem_nao_impoe(self):
        registros = [dono(), *contador(SAIDA_DO_CONTADOR), *contador(VAZIO, id_="c2")]
        self.assertCala(self.rodar(f"0.48.5: 7 de 20 · para fazer: 3\n\n{CORPO}", registros))

    def test_vale_a_ultima_saida_do_contador_da_rodada(self):
        velha = SAIDA_DO_CONTADOR.replace("Pronto para fazer 59", "Pronto para fazer 60")
        registros = [dono(), *contador(velha), *contador(SAIDA_DO_CONTADOR)]
        self.assertCala(self.rodar(f"{LINHA}\n\n{CORPO}", registros))

    # recibo antes do agente
    def test_agente_depois_do_recibo_cala(self):
        registros = [dono(), *contador(SAIDA_DO_CONTADOR), texto(f"{LINHA}\nEntendi; passei ao tech-lead."), agente()]
        self.assertCala(self.rodar(f"{LINHA}\n\n{CORPO}", registros))

    def test_recibo_vale_ate_o_agente_mesmo_com_nota_no_meio(self):
        registros = [dono(), *contador(SAIDA_DO_CONTADOR), texto(f"{LINHA}\nEntendi; passei ao tech-lead."),
                     texto("Lendo o quadro antes de passar."), agente()]
        self.assertCala(self.rodar(f"{LINHA}\n\n{CORPO}", registros))

    def test_agente_sem_recibo_antes_volta(self):
        registros = [dono(), *contador(SAIDA_DO_CONTADOR), agente("Task"), texto(f"{LINHA}\nEntendi; passei ao time.")]
        self.assertVolta(self.rodar(f"{LINHA}\n\n{CORPO}", registros), "recibo (texto que abre com a linha do contador)")

    def test_texto_sem_a_linha_antes_do_agente_nao_e_recibo(self):
        registros = [dono(), *contador(SAIDA_DO_CONTADOR), texto("Vou passar ao time agora."), agente()]
        self.assertVolta(self.rodar(f"{LINHA}\n\n{CORPO}", registros), "recibo (texto que abre com a linha do contador)")

    def test_recibo_de_antes_da_fala_do_dono_nao_vale(self):
        registros = [texto(f"{LINHA}\nEntendi."), dono("sim"), *contador(SAIDA_DO_CONTADOR), agente()]
        self.assertVolta(self.rodar(f"{LINHA}\n\n{CORPO}", registros), "recibo (texto que abre")

    def test_outra_ferramenta_sem_recibo_cala(self):
        registros = [dono(), *contador(SAIDA_DO_CONTADOR), agente("Bash")]
        self.assertCala(self.rodar(f"{LINHA}\n\n{CORPO}", registros))

    def test_dois_agentes_sem_recibo_dao_um_motivo_so(self):
        registros = [dono(), *contador(SAIDA_DO_CONTADOR), agente(), agente()]
        r = self.rodar(f"{LINHA}\n\n{CORPO}", registros)
        self.assertVolta(r)
        self.assertEqual(r.stderr.count("recibo ("), 1)

    # idioma
    def test_fala_em_ingles_volta_pedindo_portugues(self):
        r = self.rodar(f"{LINHA}\n\n{EM_INGLES}", [dono(), *contador(SAIDA_DO_CONTADOR)])
        self.assertVolta(r, "escreva em português")

    def test_nota_em_ingles_na_rodada_volta(self):
        registros = [dono(), *contador(SAIDA_DO_CONTADOR), texto(EM_INGLES)]
        self.assertVolta(self.rodar(f"{LINHA}\n\n{CORPO}", registros), "escreva em português")

    def test_dono_em_ingles_aceita_ingles(self):
        (self.projeto / ".forge" / "config.json").write_text('{"idioma_do_dono": "en"}', encoding="utf-8")
        self.assertCala(self.rodar(f"{LINHA}\n\n{EM_INGLES}", [dono(), *contador(SAIDA_DO_CONTADOR)]))

    def test_idioma_do_dono_fora_da_lista_nao_mede(self):
        (self.projeto / ".forge" / "config.json").write_text('{"idioma_do_dono": "fr"}', encoding="utf-8")
        self.assertCala(self.rodar(f"{LINHA}\n\n{EM_INGLES}", [dono(), *contador(SAIDA_DO_CONTADOR)]))

    def test_tres_motivos_numa_linha_com_o_do_contador_primeiro(self):
        r = self.rodar(EM_INGLES, [dono(), *contador(SAIDA_DO_CONTADOR), agente()])
        self.assertVolta(r)
        self.assertLess(r.stderr.index("abra com"), r.stderr.index("recibo ("))
        self.assertLess(r.stderr.index("recibo ("), r.stderr.index("escreva em"))

    # turno do Stop (review A1): recibo e idioma medem só o turno; o aviso de agente abre turno sem fechar a rodada
    def test_s1_agente_sem_recibo_de_outro_turno_nao_volta_de_novo(self):
        registros = [dono(), agente(), *contador(SAIDA_DO_CONTADOR), texto(f"{LINHA}\n\n{CORPO}"), aviso(),
                     *contador(SAIDA_DO_CONTADOR)]
        self.assertCala(self.rodar(f"{LINHA}\n\n{CORPO}", registros))

    def test_s2_ingles_de_outro_turno_nao_volta_de_novo(self):
        registros = [dono(), *contador(SAIDA_DO_CONTADOR), texto(EM_INGLES), texto(f"{LINHA}\n\n{CORPO}"), aviso(),
                     *contador(SAIDA_DO_CONTADOR)]
        self.assertCala(self.rodar(f"{LINHA}\n\n{CORPO}", registros))

    def test_turno_aberto_pelo_aviso_e_medido(self):
        base = [dono(), *contador(SAIDA_DO_CONTADOR), texto(f"{LINHA}\n\n{CORPO}"), aviso()]
        r = self.rodar(f"{LINHA}\n\n{CORPO}", [*base, agente()])
        self.assertVolta(r, "recibo (texto que abre")
        self.assertVolta(self.rodar(f"{LINHA}\n\n{CORPO}", [*base, texto(EM_INGLES)]), "escreva em português")

    def test_contador_de_outro_turno_da_rodada_vale(self):
        registros = [dono(), *contador(SAIDA_DO_CONTADOR), texto(f"{LINHA}\n\n{CORPO}"), aviso()]
        self.assertCala(self.rodar(f"{LINHA}\n\n{CORPO}", registros))

    def test_registro_meta_no_meio_do_turno_nao_abre_turno(self):
        meta = {"type": "user", "isMeta": True, "message": {"content": [{"type": "text", "text": "Base directory"}]}}
        registros = [dono(), *contador(SAIDA_DO_CONTADOR), agente(), meta]
        self.assertVolta(self.rodar(f"{LINHA}\n\n{CORPO}", registros), "recibo (texto que abre")

    def test_texto_em_ingles_de_registro_user_meta_no_turno_cala(self):
        meta = {"type": "user", "isMeta": True, "message": {"content": [{"type": "text", "text": EM_INGLES}]}}
        registros = [dono(), *contador(SAIDA_DO_CONTADOR), meta]
        self.assertCala(self.rodar(f"{LINHA}\n\n{CORPO}", registros))

    def test_resultado_do_agente_nao_abre_turno(self):
        registros = [dono(), *contador(SAIDA_DO_CONTADOR), agente(), resultado("pronto", em_lista=True, id_="a1")]
        self.assertVolta(self.rodar(f"{LINHA}\n\n{CORPO}", registros), "recibo (texto que abre")

    # fronteira do turno pela estrutura (v049 E1.437/E1.448): o turno começa depois da última fala final seguida de
    # registro que não é do assistente nem resultado de ferramenta, qualquer que seja a forma ou a marca dele
    def test_r1_aviso_com_marca_ismeta_abre_turno_e_o_recibo_do_turno_vale(self):
        registros = [dono(), agente(), *contador(SAIDA_DO_CONTADOR), texto(f"{LINHA}\n\n{CORPO}"), aviso_meta(),
                     *contador(SAIDA_DO_CONTADOR, id_="c2")]
        self.assertCala(self.rodar(f"{LINHA}\n\n{CORPO}", registros))

    def test_r2_ingles_de_outro_turno_com_aviso_ismeta_nao_volta(self):
        registros = [dono(), *contador(SAIDA_DO_CONTADOR), texto(EM_INGLES), texto(f"{LINHA}\n\n{CORPO}"),
                     aviso_meta(), *contador(SAIDA_DO_CONTADOR, id_="c2")]
        self.assertCala(self.rodar(f"{LINHA}\n\n{CORPO}", registros))

    def test_r3_sem_fala_do_dono_a_mensagem_de_outra_sessao_abre_turno(self):
        registros = [agente(), texto(f"{LINHA}\n\n{CORPO}"), outra_sessao(), *contador(SAIDA_DO_CONTADOR),
                     texto(f"{LINHA}\nEntendi; passei ao tech-lead."), agente()]
        self.assertCala(self.rodar(f"{LINHA}\n\n{CORPO}", registros))

    def test_r4_aviso_na_fila_abre_turno(self):
        registros = [dono(), agente(), *contador(SAIDA_DO_CONTADOR), texto(f"{LINHA}\n\n{CORPO}"), fila(),
                     *contador(SAIDA_DO_CONTADOR, id_="c2")]
        self.assertCala(self.rodar(f"{LINHA}\n\n{CORPO}", registros))

    def test_g1_agente_sem_recibo_depois_do_aviso_ismeta_volta(self):
        registros = [dono(), *contador(SAIDA_DO_CONTADOR), texto(CORPO), aviso_meta(), agente()]
        self.assertVolta(self.rodar(f"{LINHA}\n\n{CORPO}", registros), "recibo (texto que abre")

    def test_g2_texto_e_agente_na_mesma_mensagem_nao_fecha_turno(self):
        junto = {"type": "assistant", "message": {"content": [
            {"type": "text", "text": CORPO}, {"type": "tool_use", "id": "a1", "name": "Agent", "input": {}}]}}
        meta = {"type": "user", "isMeta": True, "message": {"content": [{"type": "text", "text": "Base directory"}]}}
        registros = [dono(), *contador(SAIDA_DO_CONTADOR), junto, meta]
        self.assertVolta(self.rodar(f"{LINHA}\n\n{CORPO}", registros), "recibo (texto que abre")

    def test_g3_registro_injetado_depois_da_fala_nao_da_recibo_ao_agente(self):
        registros = [dono(), *contador(SAIDA_DO_CONTADOR), texto(CORPO), outra_sessao(), agente()]
        self.assertVolta(self.rodar(f"{LINHA}\n\n{CORPO}", registros), "recibo (texto que abre")

    def test_g4_ingles_no_turno_aberto_pelo_aviso_ismeta_volta(self):
        registros = [dono(), *contador(SAIDA_DO_CONTADOR), texto(CORPO), aviso_meta(), texto(EM_INGLES)]
        self.assertVolta(self.rodar(f"{LINHA}\n\n{CORPO}", registros), "escreva em português")

    def test_g5_resultado_de_ferramenta_depois_do_texto_nao_fecha_turno(self):
        registros = [dono(), agente(), chamada("Bash", {"command": "bin/forge-contador --quadro"}, "c1"),
                     texto(CORPO), resultado(SAIDA_DO_CONTADOR, id_="c1")]
        self.assertVolta(self.rodar(f"{LINHA}\n\n{CORPO}", registros), "recibo (texto que abre")

    def test_g6_registro_sem_texto_do_assistente_nao_fecha_turno(self):
        pensamento = {"type": "assistant", "message": {"content": [{"type": "thinking", "thinking": "..."}]}}
        registros = [dono(), agente(), *contador(SAIDA_DO_CONTADOR), pensamento, aviso_meta()]
        self.assertVolta(self.rodar(f"{LINHA}\n\n{CORPO}", registros), "recibo (texto que abre")

    def test_g7_registro_user_com_texto_nao_fecha_turno(self):
        registros = [dono(), *contador(SAIDA_DO_CONTADOR), agente(), outra_sessao(), fila()]
        self.assertVolta(self.rodar(f"{LINHA}\n\n{CORPO}", registros), "recibo (texto que abre")

    # contabilidade não é fala (segurança do PR 1219, A1, sondas S1 a S3): `queue-operation` e `system`, que o cliente
    # grava sozinho, não fecham o turno; a fronteira vem só do registro de conversa seguinte (`de_conversa`)
    def test_s1_seg_queue_operation_depois_da_fala_final_nao_esconde_o_agente_sem_recibo(self):
        registros = [dono(), *contador(SAIDA_DO_CONTADOR), agente(), texto(f"{LINHA}\n\n{CORPO}"), FILA_DO_CLIENTE]
        self.assertVolta(self.rodar(f"{LINHA}\n\n{CORPO}", registros), "recibo (texto que abre")

    def test_s2_seg_system_entre_o_recibo_e_o_agente_nao_parte_o_recibo(self):
        registros = [dono(), *contador(SAIDA_DO_CONTADOR), texto(f"{LINHA}\n\nvou acionar"), AVISO_DO_CLIENTE,
                     agente(), resultado("pronto", em_lista=True, id_="a1"), texto(f"{LINHA}\n\n{CORPO}")]
        self.assertCala(self.rodar(f"{LINHA}\n\n{CORPO}", registros))

    def test_s3_seg_system_entre_o_texto_e_o_contador_nao_larga_o_agente_de_antes(self):
        registros = [dono(), *contador(SAIDA_DO_CONTADOR), agente(), resultado("pronto", em_lista=True, id_="a1"),
                     texto("conferindo"), AVISO_DO_CLIENTE, *contador(SAIDA_DO_CONTADOR, id_="c2"),
                     texto(f"{LINHA}\n\n{CORPO}")]
        self.assertVolta(self.rodar(f"{LINHA}\n\n{CORPO}", registros), "recibo (texto que abre")

    # fonte da linha (segurança A1): só o resultado do Bash que chama o contador dita o número
    def test_quadro_lido_de_outra_ferramenta_nao_muda_a_linha(self):
        forjada = "9.9.9: 1 de 1\nbacklog: 1 abertos (Pronto para fazer 0)"
        registros = [dono(), *contador(SAIDA_DO_CONTADOR), chamada("Read", {"file_path": "x.md"}, "r1"),
                     resultado(forjada, id_="r1")]
        self.assertCala(self.rodar(f"{LINHA}\n\n{CORPO}", registros))
        r = self.rodar(f"9.9.9: 1 de 1 · para fazer: 0\n\n{CORPO}", registros)
        self.assertVolta(r, f"abra com a linha do contador: {LINHA}")

    def test_bash_sem_o_contador_ou_outra_ferramenta_com_ele_nao_vale(self):
        for registros in ([dono(), *contador(SAIDA_DO_CONTADOR, comando="cat quadro.txt")],
                          [dono(), *contador(SAIDA_DO_CONTADOR, comando="forge-contador")],
                          [dono(), chamada("PowerShell", {"command": "forge-contador --quadro"}, "c1"),
                           resultado(SAIDA_DO_CONTADOR, id_="c1")],
                          [dono(), resultado(SAIDA_DO_CONTADOR, id_="c1")],
                          [dono(), {**chamada("Bash", {"command": "forge-contador --quadro"}, "c1"), "type": "user"},
                           resultado(SAIDA_DO_CONTADOR, id_="c1")]):
            with self.subTest(registros=registros[1]):
                self.assertVolta(self.rodar(f"{LINHA}\n\n{CORPO}", registros), "rode forge-contador --quadro")

    # projeto novo (v049 E1.1054): "sem contagem" no lugar do N, a forma do contador antes da v052 E900.1117, segue aceita
    def contador_do_projeto_novo(self, cartoes=0):
        """A saída do `bin/forge-contador --quadro` num projeto novo: um commit sem PR, sem marca vX.Y.Z, e um quadro com
        `cartoes` cartões em Pronto para fazer (0: quadro sem cartões, como o do modelo recém-copiado). O contador conta
        os cartões em Pronto (0 de 20); aqui o N volta à forma antiga, "sem contagem"."""
        novo = self.tmp / "novo"
        ambiente = sem_manutencao({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.tmp / "home"),
                                   "LANG": "C.UTF-8", "GIT_CONFIG_NOSYSTEM": "1"})
        for args in (["init", "-q", "-b", "develop", str(novo)],
                     ["-C", str(novo), "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "início"]):
            subprocess.run(["git", *args], check=True, env=ambiente, capture_output=True)
        quadro = "# Quadro\n\n## Pronto para fazer (WIP 5)\n| ID | Cartão | Obs. |\n|---|---|---|\n" \
            + "".join(f"| K-{i} | c | o |\n" for i in range(cartoes)) + "\n## Pronto\n| ID | Cartão | Obs. |\n|---|---|---|\n"
        (novo / "KANBAN.md").write_text(quadro, encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", str(RAIZ / "bin" / "forge-contador"), "--raiz", str(novo),
                            "--quadro", str(novo / "KANBAN.md")], capture_output=True, text=True, env=ambiente,
                           cwd=novo, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(r.stdout.startswith("0.0.1: 0 de 20 ("), r.stdout)
        return r.stdout.replace("0.0.1: 0 de", "0.0.1: sem contagem de", 1)

    def test_projeto_novo_sem_contagem_com_a_linha_cala(self):
        saida = self.contador_do_projeto_novo()
        self.assertIn("backlog: 0 abertos (nenhum)", saida)
        linha = "0.0.1: sem contagem de 20 · para fazer: 0"
        self.assertCala(self.rodar(f"{linha}\n\n{CORPO}", [dono(), *contador(saida)]))
        registros = [dono(), *contador(saida), texto(f"{linha}\n\nVou chamar o time."), agente()]
        self.assertCala(self.rodar(f"{linha}\n\n{CORPO}", registros))

    def test_projeto_novo_sem_contagem_com_cartoes_impoe_o_para_fazer(self):
        saida = self.contador_do_projeto_novo(cartoes=3)
        self.assertCala(self.rodar(f"0.0.1: sem contagem de 20 · para fazer: 3\n\n{CORPO}", [dono(), *contador(saida)]))
        r = self.rodar(f"0.0.1: sem contagem de 20 · para fazer: 2\n\n{CORPO}", [dono(), *contador(saida)])
        self.assertVolta(r, "abra com a linha do contador: 0.0.1: sem contagem de 20 · para fazer: 3")

    def test_projeto_novo_sem_contagem_sem_a_linha_volta(self):
        saida = self.contador_do_projeto_novo()
        r = self.rodar(CORPO, [dono(), *contador(saida)])
        self.assertVolta(r, "abra com a linha do contador: 0.0.1: sem contagem de 20 · para fazer: P (o quadro lido")
        r = self.rodar(f"{CORPO}\n\n{CORPO}", [dono(), *contador(saida), texto(f"{CORPO}"), agente()])
        self.assertVolta(r, "abra com a linha do contador: 0.0.1: sem contagem", "recibo (texto que abre")

    def test_projeto_novo_numero_inventado_no_lugar_de_sem_contagem_volta(self):
        saida = self.contador_do_projeto_novo()
        for primeira in ("0.0.1: 0 de 20 · para fazer: 0", "0.0.1: 7 de 20 · para fazer: 0",
                         "0.0.1: sem contagem de 21 · para fazer: 0", "0.0.2: sem contagem de 20 · para fazer: 0"):
            with self.subTest(primeira=primeira):
                r = self.rodar(f"{primeira}\n\n{CORPO}", [dono(), *contador(saida)])
                self.assertVolta(r, "abra com a linha do contador: 0.0.1: sem contagem de 20 · para fazer: P")

    def test_caso_comum_com_n_nao_aceita_sem_contagem(self):
        r = self.rodar(f"0.48.5: sem contagem de 20 · para fazer: 59\n\n{CORPO}", [dono(), *contador(SAIDA_DO_CONTADOR)])
        self.assertVolta(r, f"abra com a linha do contador: {LINHA}")
        r = self.rodar(f"0.48.5: sem contagem de 20 · para fazer: 0\n\n{CORPO}", [dono(), *contador(VAZIO)])
        self.assertVolta(r, "abra com a linha do contador: 0.48.5: 7 de 20 · para fazer: P (o quadro lido")

    # quando cala
    def test_segunda_parada_nao_volta_de_novo(self):
        self.assertCala(self.rodar(EM_INGLES, [dono(), agente()], stop_hook_active=True))

    def test_fora_da_sessao_do_jarvis_cala(self):
        self.assertCala(self.rodar(EM_INGLES, [dono(), agente()], agente_da_sessao="forge:tech-lead"))

    def test_sem_mensagem_final_cala(self):
        self.assertCala(self.rodar(None, [dono(), agente()]))
        self.assertCala(self.rodar("  \n", [dono(), agente()]))
        self.assertCala(self.rodar(None, [dono(), agente(), texto("  \n")]))  # sem o campo, a do transcrito em branco

    def test_outro_evento_cala(self):
        self.assertCala(self.rodar(EM_INGLES, [dono(), agente()], hook_event_name="SubagentStop"))

    def test_fora_de_projeto_do_forge_cala(self):
        (self.projeto / ".forge" / "versao").unlink()
        self.assertCala(self.rodar(EM_INGLES, [dono(), agente()]))

    def test_registro_torto_no_transcrito_e_pulado(self):
        tortos = [["lista"], "texto", {"type": "assistant", "message": "torto"},
                  {"type": "assistant", "message": {"content": None}},
                  {"type": "assistant", "message": {"content": ["solto", {"type": "text", "text": 1}]}},
                  {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "c1"}]}},
                  resultado(["solto", {"type": "text", "text": None}], id_="c1"), {"type": "user", "message": "torto"},
                  chamada("Bash", ["torto"], "c7"), chamada("Bash", {"command": 7}, "c8")]
        registros = [dono(), *contador(SAIDA_DO_CONTADOR), *tortos]
        self.assertCala(self.rodar(f"{LINHA}\n\n{CORPO}", registros))
        r = self.rodar(f"0.48.5: 7 de 20 · para fazer: 1\n\n{CORPO}", registros)
        self.assertVolta(r, f"abra com a linha do contador: {LINHA}")  # o torto não derruba a conferência


if __name__ == "__main__":
    unittest.main()
