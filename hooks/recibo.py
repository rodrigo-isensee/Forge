#!/usr/bin/env python3
"""Forge: recibo (RECIBO-CONTADOR-PELO-HOOK, v048 E14.854) - a fala do Jarvis ao dono que fere as ordens volta uma vez.

Stop da sessão do Jarvis (`sessao_do_jarvis` do `vigia`): lidos a rodada desde a última fala digitada pelo dono
(`texto_do_dono`), o turno deste Stop (o aviso de agente abre turno, não rodada) e a fala final, ela volta com:
1. agente (Agent ou Task) acionado sem antes um texto do turno que abra com a linha do contador (o recibo);
2. fala final que não abre com `<versão>: N de T · para fazer: P` da saída do Bash da rodada que chama o
   `forge-contador --quadro` (a versão e o "Pronto para fazer" do `backlog:`); sem ela, a volta pede o contador;
   N é `sem contagem` quando o contador o diz (projeto sem marca nem changelog.d/, v049 E1.1054);
   quadro lido sem cartões (`0 abertos`) não dita o P, só a versão e a forma (v049 E1.287);
3. texto do turno ou fala final em outro idioma que o do dono (`idioma_da_mensagem` e `idioma_do_dono` do `meta`).
Falha: saída 2, uma linha no stderr (ADR 0003, item 1). Silêncio com `stop_hook_active`, fora do Forge ou do Jarvis,
sem fala final ou em erro interno (linha no erros.log, `executar`). Só disco, sem git, rede nem execução (item 2)."""
import json
import mmap
import re

from _comum import bloquear, executar
from meta import LEITURA_MAXIMA, fora_de_codigo_e_citacao, idioma_da_mensagem, idioma_do_dono, mensagem_ao_dono
from ordens import IDIOMAS
from vigia import digitado_pelo_dono, sessao_do_jarvis, texto_do_dono

TETO_DA_LEITURA = 20000  # caracteres de cada texto, como o do `decisao`
TETO_DA_RODADA = 32 * 1024 * 1024  # bytes lidos do fim quando a rodada não cabe em LEITURA_MAXIMA e o contador não está ali
TETO_DE_LINHAS = 100_000  # nessa leitura maior; com o de bytes, mantém o hook longe do prazo dele no hooks.json
AGENTES = ("Agent", "Task")  # o matcher do R-TETO no hooks.json
N = r"(?:\d+|sem contagem)"  # o forge-contador diz "sem contagem" sem marca nem changelog.d/ (v049 E1.1054)
LINHA = re.compile(rf"\d+\.\d+\.\d+: {N} de \d+ · para fazer: \d+")
DO_CONTADOR = re.compile(rf"^(\d+\.\d+\.\d+): ({N}) de (\d+)(?: \(.*\))?$", re.M)
BACKLOG = re.compile(r"^backlog: (\d+) abertos \(([^)]*)\)", re.M)
PRONTO = re.compile(r"(?:^| · )Pronto para fazer (\d+)(?= · |$)")
CONTADOR = re.compile(r"\bforge-contador\b[^;&|\n]*\s--quadro\b")
MARCA = re.compile(r"is[A-Z]")
SEM_CARTOES = "P (o quadro lido não tem cartões)"  # 0 abertos: quadro velho ou errado, não dita o P


def abre_rodada(registro, antes_do_fim):
    """A rodada começa depois deste registro? True: é fala do dono. None: pode ser, e `texto_do_dono` não a lê: a com
    imagem ou documento, a começada por `<` (ou a saída de um comando local), a mensagem que ele manda no meio do turno
    (`attachment`) e a que vem junto de um resultado. `antes_do_fim` (fora dos LEITURA_MAXIMA bytes do fim): a com
    imagem ou documento é dele, e dá True (v052 E900.1651 e E900.1660)."""
    try:
        texto = texto_do_dono(registro)
    except UnicodeEncodeError:
        return True  # meio par substituto: só o texto já aceito como do dono chega a ser codificado
    if texto is not None:
        return bool(texto.strip())
    anexo = registro.get("attachment")
    na_fila = isinstance(anexo, dict) and anexo.get("commandMode") == "prompt"
    if not digitado_pelo_dono({**registro, **anexo, "type": "user"} if na_fila else registro):
        return False
    resultados = blocos(registro, "tool_result")
    if resultados and resultados == registro["message"]["content"]:
        return False
    return antes_do_fim and not resultados and bool(blocos(registro, "image", "document")) or None


def rodada(transcrito):
    """(registros, inteira): os registros do transcrito depois da última fala digitada pelo dono, na ordem em que vieram,
    e se nada da rodada ficou de fora. Lê para trás numa passada só: os LEITURA_MAXIMA bytes do fim e, sem o contador
    neles, até essa fala (v052 E900.1627). Vencido um teto, ou achada uma linha em dúvida (ilegível, ou o None de
    `abre_rodada`: pode ser essa fala), não passa dela nem dos bytes do fim: devolve só os do fim, e a fala volta se o
    contador não está neles. A mensagem do meio do turno não abre rodada: antes do fim, com um contador depois dela, a
    leitura segue (v052 E900.1660). A linha só acaba em \\n, a quebra do JSONL: outro separador Unicode dentro do texto
    não a parte."""
    registros, do_fim, linhas, duvida, novo = [], None, 0, False, False
    try:
        with open(transcrito, "rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
            tamanho = fim = len(m)
            while fim > 0:
                comeco = m.rfind(b"\n", max(0, tamanho - TETO_DA_RODADA), fim) + 1
                if do_fim is None and comeco < tamanho - LEITURA_MAXIMA:
                    do_fim = registros[::-1]
                    if duvida or linha_do_contador(do_fim) is not None:
                        return do_fim, False
                linhas += 1
                if do_fim is not None and (comeco < tamanho - TETO_DA_RODADA or linhas > TETO_DE_LINHAS):
                    return do_fim, False
                linha, fim = m[comeco:fim], comeco - 1
                try:
                    registro = json.loads(linha.decode("utf-8", errors="replace"))
                except (ValueError, RecursionError):
                    registro, abertura = None, None if linha.strip() else False
                else:
                    abertura = isinstance(registro, dict) and abre_rodada(registro, do_fim is not None)
                if abertura:
                    break
                if abertura is None:
                    if do_fim is None:
                        duvida = True
                    elif (registro or {}).get("type") != "attachment" \
                            or not novo and linha_do_contador(registros[::-1]) is None:
                        return do_fim, False
                    else:
                        novo = True  # há contador depois dela: não se procura de novo
                if isinstance(registro, dict):
                    registros.append(registro)
    except (OSError, TypeError, ValueError):
        return [], True  # não se lê, ou está vazio: a fala volta
    return registros[::-1], True


def blocos(registro, *tipos):
    """Os blocos do conteúdo do registro com esses tipos, na ordem em que vieram."""
    mensagem = registro.get("message")
    conteudo = mensagem.get("content") if isinstance(mensagem, dict) else None
    return [b for b in conteudo if isinstance(b, dict) and b.get("type") in tipos] if isinstance(conteudo, list) else []


def de_conversa(registro):
    """Registro da conversa (assistente, usuário ou aviso na fila); os que o cliente grava sozinho ficam de fora."""
    anexo = registro.get("attachment")
    return registro.get("type") in ("assistant", "user") \
        or registro.get("type") == "attachment" and isinstance(anexo, dict) and anexo.get("type") == "queued_command"


def id_da_mensagem(registro):
    """O `message.id` de um registro com `blocos`, igual em todos os da mensagem que o cliente grava partida; ou None."""
    id_ = registro["message"].get("id")
    return id_ if isinstance(id_, str) else None


def fecha_fala(registro, seguinte, com_ferramenta):
    """Fala final (texto, sem `tool_use` na mensagem) seguida do próximo registro da conversa (`de_conversa`), que não
    é do assistente nem resultado. `com_ferramenta`: os ids das mensagens com `tool_use` em qualquer registro; o aviso
    gravado entre o recibo e o agente da mesma mensagem não fecha a fala (v052 E900.1144)."""
    return registro.get("type") == "assistant" and bool(blocos(registro, "text")) and not blocos(registro, "tool_use") \
        and seguinte.get("type") != "assistant" and not blocos(seguinte, "tool_result") \
        and id_da_mensagem(registro) not in com_ferramenta


def texto_do_resultado(bloco):
    conteudo = bloco.get("content")
    if isinstance(conteudo, list):
        conteudo = "\n".join(c["text"] for c in conteudo if isinstance(c, dict) and isinstance(c.get("text"), str))
    return conteudo[:TETO_DA_LEITURA] if isinstance(conteudo, str) else ""


def linha_do_contador(registros):
    """A linha que a fala deve abrir, da última saída do Bash da rodada que chama `forge-contador --quadro`; ou None."""
    chamadas = {b.get("id") for r in registros if r.get("type") == "assistant" for b in blocos(r, "tool_use")
                if b.get("name") == "Bash" and isinstance(b.get("input"), dict)
                and CONTADOR.search(str(b["input"].get("command")))}
    esperada = None
    for registro in (r for r in registros if r.get("type") == "user"):
        for bloco in (b for b in blocos(registro, "tool_result") if b.get("tool_use_id") in chamadas):
            texto = texto_do_resultado(bloco)
            versoes, backlogs = DO_CONTADOR.findall(texto), BACKLOG.findall(texto)
            if versoes and backlogs:
                abertos, colunas = backlogs[-1]
                pronto = PRONTO.search(colunas)
                fazer = SEM_CARTOES if int(abertos) == 0 else f"{pronto.group(1) if pronto else 0}"
                esperada = "{}: {} de {}".format(*versoes[-1]) + f" · para fazer: {fazer}"
    return esperada


def falhas(hook, raiz):
    """(motivos, dica): os motivos da volta, na ordem do docstring ([] se a fala segue as ordens), e, se faltou o recibo,
    a frase com a forma que passa e o ponto em que ele faltou."""
    final = mensagem_ao_dono(hook)
    if not isinstance(final, str) or not final.strip():
        return [], ""
    registros, inteira = rodada(hook.campo("transcript_path"))
    esperada, primeira = linha_do_contador(registros), final.strip().split("\n", 1)[0].strip()
    textos, recibo, motivos, ferramentas, dica = [final[:TETO_DA_LEITURA]], False, [], 0, ""
    conversa = [i for i, r in enumerate(registros) if de_conversa(r)]
    com_ferramenta = {id_da_mensagem(r) for r in registros if blocos(r, "tool_use")} - {None}
    turno = registros[max((i + 1 for i, j in zip(conversa, conversa[1:])
                           if fecha_fala(registros[i], registros[j], com_ferramenta)), default=0):]
    for registro in (r for r in turno if r.get("type") == "assistant"):
        for bloco in blocos(registro, "text", "tool_use"):
            ferramentas += bloco["type"] == "tool_use"
            if isinstance(bloco.get("text"), str):
                textos.append(bloco["text"][:TETO_DA_LEITURA])
                recibo = recibo or bool(LINHA.match(bloco["text"].lstrip()))
            elif bloco.get("name") in AGENTES and not recibo and not motivos:
                motivos.append("recibo (texto que abre com a linha do contador) antes de acionar o agente")
                onde = f"o agente foi a {ferramentas}ª" if inteira or len(turno) < len(registros) \
                    else "turno longo, lido só o fim"
                dica = f". Passa assim: esse texto antes da 1ª ferramenta do turno ({onde})."
    if esperada is not None and esperada.endswith(SEM_CARTOES) and LINHA.fullmatch(primeira) \
            and primeira.startswith(esperada.removesuffix(SEM_CARTOES)):
        esperada = primeira  # quadro sem cartões: vale o P que a fala der
    if esperada is None:
        motivos.insert(0, "rode forge-contador --quadro e abra com a linha dele")
    elif final.strip().split("\n", 1)[0].strip() != esperada:
        motivos.insert(0, f"abra com a linha do contador: {esperada}")
    dono = idioma_do_dono(raiz)
    if dono and any(idioma_da_mensagem(fora_de_codigo_e_citacao(t)) not in (None, dono) for t in textos):
        motivos.append(f"escreva em {IDIOMAS.get(dono, dono)}")
    return motivos, dica


def principal(hook):
    if hook.campo("hook_event_name") != "Stop" or hook.campo("stop_hook_active") is True:
        return
    raiz = hook.projeto(hook.cwd(), clone_do_forge=True)
    if raiz is None or not sessao_do_jarvis(hook):
        return
    motivos, dica = falhas(hook, raiz)
    if motivos:
        bloquear("R-CONFORMIDADE", "fala ao dono fora das ordens: " + "; ".join(motivos) + "; refaça a fala", dica)


if __name__ == "__main__":
    executar("recibo", principal)
