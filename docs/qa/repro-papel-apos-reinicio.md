# Reprodução - M2-PAPEL-APOS-REINICIO (E14.252)

Cartão: o papel da sessão muda depois do reinício (Métricas, relatório 2; o relatório não está anexado, parti da frase).
Base: develop `62d6f42f`. Só leitura; nenhuma sessão real tocada.

## Como o papel é decidido
O papel não é gravado em lugar nenhum (nem marca de sessão, nem variável de ambiente, nem arquivo em `~/.forge-contrib`):
cada hook recalcula, a cada evento, a partir do campo `agent_type` do JSON que o cliente entrega.
- `hooks/conformidade.py:1126` `papel_de`: `agent_type` vazio = `sem_agent_type` (`jarvis`); tipo desconhecido = `dev`.
- `bin/forge-check:7308` `papel_do_ator` e `hooks/vigia.py:311` `papel_do_agente`: a mesma regra (vazio = `jarvis`).
- `hooks/vigia.py:552` `sessao_do_jarvis`: regra DIFERENTE: `hook.campo("agent_type") in papeis["jarvis"]`; vazio não é jarvis.
  Usada por `hooks/decisao.py:36` (aviso R-DECISAO) e `hooks/vigia.py:708` (aviso do time parado).

Nada nos hooks distingue `startup` de `resume`/`compact` para o papel (o campo de origem do evento só é lido em
`vigia.py:426` e `doutor.py:354`, para outras coisas). Logo, o papel só muda se o `agent_type` do evento mudar entre a
sessão original e a retomada.

## Passos (entradas simuladas)
1. Script (stdlib, `python3 -I`, na raiz da cópia) que compara as três regras para o evento de `startup` com
   `--agent forge:jarvis` e para `resume`/`compact` sem `agent_type`: importar `conformidade` e `vigia` (com `sys.path`
   em `hooks/`); `pol = conformidade.politica()`; para cada `d`: `conformidade.papel_de(pol, d.get("agent_type"))`,
   `vigia.papel_do_agente(pol, ...)` e `vigia.sessao_do_jarvis(H(d))` (`H.campo = d.get`).
2. Hook de ponta a ponta: JSON de `Stop` pela entrada padrão em `hooks/decisao.py`, com `last_assistant_message` de dois
   grupos de opções A/B/C, `CLAUDE_PROJECT_DIR` e `CLAUDE_PLUGIN_ROOT` na cópia: uma vez com `"agent_type":"forge:jarvis"`,
   outra sem o campo.

## Esperado
A mesma sessão (o Jarvis) tem o mesmo papel antes e depois do reinício: o aviso R-DECISAO e o do time parado disparam nas duas.

## Obtido
```
startup --agent forge:jarvis   conformidade.papel_de='jarvis'  vigia.papel_do_agente='jarvis'  sessao_do_jarvis=True
resume (sem agent_type)        conformidade.papel_de='jarvis'  vigia.papel_do_agente='jarvis'  sessao_do_jarvis=False
compact (sem agent_type)       conformidade.papel_de='jarvis'  vigia.papel_do_agente='jarvis'  sessao_do_jarvis=False
```
`decisao.py`: com `agent_type`, saída `{"systemMessage": "Forge decisao: ..."}` e rc 0; sem `agent_type`, nada e rc 0.
Reproduz: o papel muda (de jarvis para "não sei, cala") quando o evento chega sem `agent_type`. As travas
(`conformidade`) não mudam, porque tratam vazio como jarvis; quem muda são os avisos de `decisao` e do time parado.

## Limite da reprodução (não verificado)
Não pude confirmar aqui que o cliente omite `agent_type` em `resume`/`compact` de uma sessão iniciada com `--agent`;
`docs/transcricoes.md` já chama o `agent_type` da sessão principal de heurística. A reprodução prova a divergência de regra
dado esse payload. Se o cliente mantiver o `agent_type`, o defeito vem de outro caminho que não achei no código. Se o
relatório 2 descrever outro sintoma (por exemplo `dev` no lugar de `jarvis`), não o reproduzi: tipo desconhecido (`jarvis`
sem prefixo, nome de plugin diferente) cai em `dev` em `papel_de`; vale conferir o `agent_type` real do relatório.

## Linha suspeita
`hooks/vigia.py:555`: `return hook.campo("agent_type") in papeis.get("jarvis", [])`.

## Conserto mínimo (até 150 linhas)
Fazer `sessao_do_jarvis` seguir a regra única: o papel de `papel_do_agente(politica, hook.campo("agent_type"))` igual a
`jarvis` (vazio = `sem_agent_type`). Risco: sessão principal sem `--agent` (que não é o Jarvis) passa a receber os avisos.
Alternativa, se o dono não quer isso: gravar o `agent_type` no `startup` por `session_id` em `.forge/run/` e lê-lo em
`resume`/`compact`.
Arquivos: `hooks/vigia.py` (a função), `hooks/decisao.py` (docstring), `docs/hooks.md` (linhas 13 e 91: "a sessão sem ele
cala"), `tests/test_hook_vigia.py` e `tests/test_hook_decisao.py` (hoje fixam o "cala"; teste do conserto: `Stop` sem
`agent_type` avisa).
Decisão do dono antes do brief de conserto: o "cala" sem `agent_type` foi desenho (L28a); mudar a regra é decisão, não só correção.
