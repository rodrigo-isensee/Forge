#!/usr/bin/env python3
"""Forge: segundo_plano (AGENTE-PRESO-ESPERANDO-SHELL, R-TETO; v049 E1.1535 e E1.2491, P1a e P1b dos desenhos 78 e 79).

PreToolUse do `SubagentHandback`: recusa (saída 2) a entrega do subagente que tem no próprio transcript um shell lançado ao
segundo plano (`toolUseResult.backgroundTaskId` de uma linha `user` de sidechain, campo do Claude Code, nunca texto de saída).
O transcript sai do `transcript_path` do evento, em duas formas só: o da sessão (`<projeto>/<session_id>.jsonl`, e o do
agente fica em `<session_id>/subagents/agent-<agent_id>.jsonl`) ou o do próprio agente; sem link no caminho, só arquivo
regular, lido inteiro do começo até TETO_DO_TRANSCRIPT, com PRAZO_DA_LEITURA_S. O shell com a notificação de término no
mesmo transcript não conta (P1b, `texto_de_notificacao`). Válvula (P1c, `contar_rodada`): com VALVULA recusas da entrega na
rodada, a chamada seguinte passa e grava `segundo_plano: valvula <n> <ids>`. Ligado no hooks.json pelo P1d (E1.3027).
Falha aberta de propósito: lê dado externo do Claude Code, não o registro da fábrica (diferente do
HOOK-ESTADO-ILEGIVEL-LIBERA do agentes.py); a falha fechada prenderia todo agente quando a forma mudar. Toda dúvida libera e
grava `segundo_plano: duvida <motivo>` no erros.log, com o motivo de MOTIVOS (`interno` leva o tipo da exceção); a entrega
normal não grava nada. Só biblioteca padrão."""
import json
import os
import re
import stat
import time
from pathlib import Path

from _comum import Aviso, bloquear, executar
from agentes import ID_DE_AGENTE, SESSAO_UUID

TETO_DO_TRANSCRIPT = 16 * 1024 * 1024  # A5: 6,6x o maior visto; acima dele, dúvida `tamanho` sem ler
PRAZO_DA_LEITURA_S = 2.0  # A5: monotônico, conferido a cada linha; bem abaixo do `timeout` do hook
VALVULA = 3  # P1c: recusas da entrega na rodada; na chamada seguinte, o shell vivo não prende mais
ID_DE_SHELL = re.compile(r"b[0-9a-z]{8}")
# P1b: o bloco que o Claude Code escreve no fim do shell, linha a linha (o `<summary>` vem com `<` escapado, não forja bloco);
# só status de fim termina.
TERMINO = re.compile(r"<task-notification>\n<task-id>(b[0-9a-z]{8})</task-id>\n(?:<[a-z-]+>[^<\n]*</[a-z-]+>\n)*?"
                     r"<status>(?:completed|failed|killed|stopped)</status>\n")


class Duvida(Exception):
    """O hook não sabe decidir: libera e grava o motivo, do conjunto fechado (D2): caminho, leitura, tamanho, prazo, forma,
    sem-agente e interno (este no `principal`)."""


def bases_dos_transcritos():
    """`~/.claude/projects` e, com `CLAUDE_CONFIG_DIR` absoluta e sem link (nem `..`), também `<ela>/projects`; a não absoluta
    nem é resolvida, porque o diretório atual pode não existir. A de sempre continua valendo: variável velha ou forjada não
    desliga o hook."""
    de_sempre = Path(os.path.realpath(Path.home() / ".claude" / "projects"))
    pedida = Path(os.environ.get("CLAUDE_CONFIG_DIR", "")) / "projects"
    if not pedida.is_absolute() or os.path.realpath(pedida) != str(pedida):
        return (de_sempre,)
    return (de_sempre, pedida)


def alvo_do_transcript(caminho, sessao, aid):
    """A6: o `agent-<aid>.jsonl` pelas duas formas do `transcript_path`; qualquer outra, ou link no caminho, é `caminho`."""
    if not (isinstance(aid, str) and ID_DE_AGENTE.fullmatch(aid) and isinstance(sessao, str) and SESSAO_UUID.fullmatch(sessao)):
        raise Duvida("caminho")
    bases = bases_dos_transcritos()
    real, nome = Path(os.path.realpath(caminho)), f"agent-{aid}.jsonl"
    if real.parent.parent in bases and real.name == f"{sessao}.jsonl":
        alvo = real.with_suffix("") / "subagents" / nome
    elif (real.name == nome and real.parent.name == "subagents" and real.parent.parent.name == sessao
          and real.parent.parent.parent.parent in bases):
        alvo = real
    else:
        raise Duvida("caminho")
    if os.path.realpath(alvo) != str(alvo):
        raise Duvida("caminho")
    return alvo


def ler_inteiro(alvo):
    """A5: o arquivo regular inteiro, do começo, sem seguir link nem esperar FIFO; acima do teto, `tamanho`, sem ler. A leitura
    para no teto também se o arquivo crescer depois do fstat (A16): o resto fica para a próxima entrega."""
    try:
        fd = os.open(alvo, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as arquivo:
            info = os.fstat(arquivo.fileno())
            if not stat.S_ISREG(info.st_mode):
                raise Duvida("leitura")
            if info.st_size > TETO_DO_TRANSCRIPT:
                raise Duvida("tamanho")
            return arquivo.read(TETO_DO_TRANSCRIPT)
    except OSError:
        raise Duvida("leitura") from None


def texto_de_notificacao(entrada):
    """P1b: o texto da notificação de término nos dois campos do Claude Code (lista positiva, AR-15): a linha `user` com
    `origin.kind == task-notification` (bloco no `message.content` de texto) ou o `attachment` com `commandMode` igual."""
    origem, mensagem, anexo = entrada.get("origin"), entrada.get("message"), entrada.get("attachment")
    if entrada.get("type") == "user" and isinstance(origem, dict) and origem.get("kind") == "task-notification":
        texto = mensagem.get("content") if isinstance(mensagem, dict) else None
    elif entrada.get("type") == "attachment" and isinstance(anexo, dict) and anexo.get("commandMode") == "task-notification":
        texto = anexo.get("prompt")
    else:
        return ""
    return texto if isinstance(texto, str) else ""


def blocos(entrada, tipo, papel):
    """Os blocos `tipo` do `message.content` (lista) de uma linha `papel`; outra forma não tem bloco."""
    corpo = entrada.get("message")
    conteudo = corpo.get("content") if isinstance(corpo, dict) else None
    if entrada.get("type") != papel or not isinstance(conteudo, list):
        return []
    return [bloco for bloco in conteudo if isinstance(bloco, dict) and bloco.get("type") == tipo]


def contar_rodada(entrada, entregas, rodada):
    """P1c (A3, A4, A13, A14): guarda os ids das chamadas `SubagentHandback` e soma à rodada o resultado delas com
    `is_error`; o resultado aceito a zera. Só campos do Claude Code, nunca o texto do erro (o envoltório não decide)."""
    for uso in blocos(entrada, "tool_use", "assistant"):
        if uso.get("name") == "SubagentHandback" and isinstance(uso.get("id"), str):
            entregas.add(uso["id"])
    for resultado in blocos(entrada, "tool_result", "user"):
        if resultado.get("tool_use_id") not in entregas:
            continue
        if resultado.get("is_error") is True:
            rodada.append(resultado["tool_use_id"])
        else:
            rodada.clear()


def lancados(dados, prazo):
    """Os `backgroundTaskId` lançados e sem notificação de término, em ordem (lista positiva sobre campos, AR-15), e as
    recusas da entrega na rodada (P1c). Linha que não abre como objeto JSON, ou aninhada demais (A16), é pulada. Id fora
    de ID_DE_SHELL é `forma` (AR-14)."""
    ids, terminados, entregas, rodada = [], set(), set(), []
    for linha in dados.split(b"\n"):
        if time.monotonic() > prazo:
            raise Duvida("prazo")
        try:
            entrada = json.loads(linha)
        except (ValueError, RecursionError):
            continue
        if not (isinstance(entrada, dict) and entrada.get("isSidechain") is True):
            continue
        terminados.update(TERMINO.findall(texto_de_notificacao(entrada)))
        contar_rodada(entrada, entregas, rodada)
        if entrada.get("type") != "user":
            continue
        resultado = entrada.get("toolUseResult")
        tid = resultado.get("backgroundTaskId") if isinstance(resultado, dict) else None
        if not isinstance(tid, str):
            continue
        if not ID_DE_SHELL.fullmatch(tid):
            raise Duvida("forma")
        ids.append(tid)
    return [tid for tid in ids if tid not in terminados], len(rodada)


def decidir(hook):
    """Os shells lançados do agente do evento e as recusas da rodada; Duvida quando não sabe."""
    aid = hook.campo("agent_id")
    if aid is None:
        raise Duvida("sem-agente")
    alvo = alvo_do_transcript(hook.campo("transcript_path"), hook.campo("session_id"), aid)
    prazo = time.monotonic() + PRAZO_DA_LEITURA_S
    return lancados(ler_inteiro(alvo), prazo)


def principal(hook):
    if hook.projeto(hook.cwd(), clone_do_forge=True) is None:
        return
    try:
        vivos, recusas = decidir(hook)
    except Duvida as duvida:
        hook.registrar_erro(Aviso(f"segundo_plano: duvida {duvida}"))
        return
    except Exception as erro:  # noqa: BLE001 - D2: o imprevisto libera com a marca própria (o `executar` não a leva)
        hook.registrar_erro(Aviso(f"segundo_plano: duvida interno {type(erro).__name__}"))
        return
    if vivos and recusas >= VALVULA:
        hook.registrar_erro(Aviso(f"segundo_plano: valvula {recusas} {' '.join(vivos[:5])}"))
        return
    if vivos:
        bloquear("R-TETO", f"segundo plano vivo ({', '.join(vivos[:5])}). Não encerre o turno sem entregar: espere o rc= do "
                           "log em chamadas de até 170 s, ou encerre o shell pelo pid que você gravou no lançamento "
                           "(kill <pid>), e chame o SubagentHandback de novo.")


if __name__ == "__main__":
    executar("segundo_plano", principal)
