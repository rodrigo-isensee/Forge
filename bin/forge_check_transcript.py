"""o leitor de cada linha da transcrição para o `forge-check transcricao custo` (v052 E900.1238), fora do script pelo teto de condições.

`ler_objeto` soma um objeto do `.jsonl` do Claude Code nos acumuladores do `ler_uso` do forge-check, que abre os arquivos e chama
este módulo uma vez por linha. Só números e marcadores neutros ficam (nenhum texto da transcrição). Não lê nem grava arquivo."""
import hashlib
import re


def marcar_modelo(modelo):
    modelo = str(modelo or "")
    return modelo if re.fullmatch(r"[A-Za-z0-9._-]{1,60}", modelo) else "<modelo>"


def ler_objeto(o, stem, pos, sessoes, mensagens, lancamentos, compactacoes, datas, tipo_do_uso, tipo_do_agente, ISO8601, marcar_agente):
    """`ISO8601` e `marcar_agente` são os do forge-check, que outros leitores dele também usam."""
    sessao = o.get("sessionId") if isinstance(o.get("sessionId"), str) else stem
    sessoes.setdefault(sessao, f"s{len(sessoes) + 1}")
    t = str(o.get("timestamp") or "")
    if ISO8601.match(t):
        datas.append(t[:10])
    if o.get("type") == "system" and o.get("subtype") == "compact_boundary":
        compactacoes["quantidade"] += 1
        meta = o.get("compactMetadata") if isinstance(o.get("compactMetadata"), dict) else {}
        antes = meta.get("preTokens")
        compactacoes["tokens_antes"] += antes if isinstance(antes, int) and not isinstance(antes, bool) and antes > 0 else 0
    msg = o.get("message") if isinstance(o.get("message"), dict) else {}
    lado = bool(o.get("isSidechain"))
    for b in msg.get("content") if isinstance(msg.get("content"), list) else []:
        if not isinstance(b, dict):
            continue
        if b.get("type") == "tool_use" and b.get("name") in ("Agent", "Task") and isinstance(b.get("input"), dict):
            entrada = b["input"]
            marca = marcar_agente(entrada.get("subagent_type"))
            tipo_do_uso[b.get("id")] = marca
            if not lado:
                resumo = hashlib.sha256((str(entrada.get("subagent_type")) + "\0" + str(entrada.get("prompt"))).encode("utf-8")).hexdigest()[:8]
                lancamentos.setdefault(b.get("id"), (resumo, marca))
        elif b.get("type") == "tool_result" and isinstance(o.get("toolUseResult"), dict) \
                and b.get("tool_use_id") in tipo_do_uso and isinstance(o["toolUseResult"].get("agentId"), str):
            tipo_do_agente[o["toolUseResult"]["agentId"]] = tipo_do_uso[b["tool_use_id"]]
    if o.get("type") == "assistant" and isinstance(msg.get("usage"), dict):
        chave = (msg.get("id"), o.get("requestId")) if msg.get("id") else ("#", pos)
        marca = (marcar_agente(o["agentType"]) if o.get("agentType") else "<agente>") if lado else ""
        mensagens[chave] = (sessoes[sessao], lado, o.get("agentId"), marca, marcar_modelo(msg.get("model")), msg["usage"])
