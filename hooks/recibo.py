#!/usr/bin/env python3
"""Forge: recibo (RECIBO-CONTADOR-PELO-HOOK, v048 E14.854) - a fala do Jarvis ao dono que fere as ordens volta uma vez.

Stop da sessão do Jarvis (`sessao_do_jarvis` do `vigia`, como o `decisao`), lida a rodada desde a última fala digitada
pelo dono (o transcrito, pelo filtro `texto_do_dono` do `vigia`) e a mensagem final (`mensagem_ao_dono` do `meta`):
1. agente acionado (Agent ou Task) sem antes um texto da rodada que abra com a linha do contador (o recibo);
2. mensagem final que não abre com `<versão>: N de T · para fazer: P` igual à saída do `forge-contador --quadro` lida
   nos resultados de ferramenta da rodada (`<versão>: N de T` e o "Pronto para fazer" do `backlog:`); sem essa saída na
   rodada, a linha não é da ferramenta na hora e a fala volta pedindo o contador;
3. texto da rodada ou mensagem final em outro idioma que o do dono (`idioma_da_mensagem` e `idioma_do_dono` do `meta`).
Com falha: saída 2 e uma linha no stderr com os motivos (ADR 0003, item 1; o Stop não para e a fala é refeita). Com
`stop_hook_active` verdadeiro, silêncio: a fala volta uma vez só. Só disco, sem git, sem rede, sem executar nada (item 2).
Fora de projeto do Forge, fora da sessão do Jarvis ou sem mensagem final: silêncio. Erro interno: saída 0 e uma linha no
erros.log (o `executar`). Lê só TETO_DA_LEITURA caracteres de cada texto. Só biblioteca padrão."""
import json
import re

from _comum import bloquear, executar
from meta import fora_de_codigo_e_citacao, idioma_da_mensagem, idioma_do_dono, linhas_do_fim, mensagem_ao_dono
from ordens import IDIOMAS
from vigia import sessao_do_jarvis, texto_do_dono

TETO_DA_LEITURA = 20000  # caracteres de cada texto, como o do `decisao`
AGENTES = ("Agent", "Task")  # o matcher do R-TETO no hooks.json
LINHA = re.compile(r"\d+\.\d+\.\d+: \d+ de \d+ · para fazer: \d+")
DO_CONTADOR = re.compile(r"^(\d+\.\d+\.\d+): (\d+) de (\d+)(?: \(.*\))?$", re.M)
BACKLOG = re.compile(r"^backlog: \d+ abertos \(([^)]*)\)", re.M)
PRONTO = re.compile(r"(?:^| · )Pronto para fazer (\d+)(?= · |$)")


def rodada(transcrito):
    """Os registros do transcrito depois da última fala digitada pelo dono, na ordem em que vieram."""
    registros = []
    for linha in linhas_do_fim(transcrito):
        try:
            registro = json.loads(linha)
        except (ValueError, RecursionError):
            continue
        if not isinstance(registro, dict):
            continue
        if (texto_do_dono(registro) or "").strip():
            break
        registros.append(registro)
    return registros[::-1]


def blocos(registro, *tipos):
    """Os blocos do conteúdo do registro com esses tipos, na ordem em que vieram."""
    mensagem = registro.get("message")
    conteudo = mensagem.get("content") if isinstance(mensagem, dict) else None
    return [b for b in conteudo if isinstance(b, dict) and b.get("type") in tipos] if isinstance(conteudo, list) else []


def texto_do_resultado(bloco):
    conteudo = bloco.get("content")
    if isinstance(conteudo, list):
        conteudo = "\n".join(c["text"] for c in conteudo if isinstance(c, dict) and isinstance(c.get("text"), str))
    return conteudo[:TETO_DA_LEITURA] if isinstance(conteudo, str) else ""


def linha_do_contador(registros):
    """A linha que a fala deve abrir, montada da última saída do `forge-contador --quadro` na rodada; None sem ela."""
    esperada = None
    for registro in (r for r in registros if r.get("type") == "user"):
        for texto in map(texto_do_resultado, blocos(registro, "tool_result")):
            versoes, backlogs = DO_CONTADOR.findall(texto), BACKLOG.findall(texto)
            if versoes and backlogs:
                pronto = PRONTO.search(backlogs[-1])
                esperada = "{}: {} de {}".format(*versoes[-1]) + f" · para fazer: {pronto.group(1) if pronto else 0}"
    return esperada


def falhas(hook, raiz):
    """Os motivos da volta, na ordem do docstring; [] se a fala segue as ordens."""
    final = mensagem_ao_dono(hook)
    if not isinstance(final, str) or not final.strip():
        return []
    registros, textos, recibo, motivos = rodada(hook.campo("transcript_path")), [final[:TETO_DA_LEITURA]], False, []
    for registro in (r for r in registros if r.get("type") == "assistant"):
        for bloco in blocos(registro, "text", "tool_use"):
            if isinstance(bloco.get("text"), str):
                textos.append(bloco["text"][:TETO_DA_LEITURA])
                recibo = recibo or bool(LINHA.match(bloco["text"].lstrip()))
            elif bloco.get("name") in AGENTES and not recibo and not motivos:
                motivos.append("recibo (texto que abre com a linha do contador) antes de acionar o agente")
    esperada = linha_do_contador(registros)
    if esperada is None:
        motivos.insert(0, "rode forge-contador --quadro e abra com a linha dele")
    elif final.strip().split("\n", 1)[0].strip() != esperada:
        motivos.insert(0, f"abra com a linha do contador: {esperada}")
    dono = idioma_do_dono(raiz)
    if dono and any(idioma_da_mensagem(fora_de_codigo_e_citacao(t)) not in (None, dono) for t in textos):
        motivos.append(f"escreva em {IDIOMAS.get(dono, dono)}")
    return motivos


def principal(hook):
    if hook.campo("hook_event_name") != "Stop" or hook.campo("stop_hook_active") is True:
        return
    raiz = hook.projeto(hook.cwd(), clone_do_forge=True)
    if raiz is None or not sessao_do_jarvis(hook):
        return
    motivos = falhas(hook, raiz)
    if motivos:
        bloquear("R-CONFORMIDADE", "fala ao dono fora das ordens: " + "; ".join(motivos) + "; refaça a fala")


if __name__ == "__main__":
    executar("recibo", principal)
