---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-papel-apos-reinicio
commit: d63cd95a947c2cd7d9aaa874221647e8b42f0d38
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048, papel da sessão depois do reinício (PR 1001, E14.278, 1.ª rodada)

- ci: d63cd95a947c2cd7d9aaa874221647e8b42f0d38 verde
- base: 62d6f42f1c5d68e539b52269f274d5dc5e821883

## Achados
- A1 (recomendado) hooks/vigia.py:582 · lembrar_papel captura só ValueError; OSError na leitura de papeis.json (pasta no lugar, sem permissão) levanta no SessionStart e vai ao erros.log pelo executar; papel_lembrado já captura (OSError, ValueError). Alinhar as duas.
- A2 (recomendado) tests/test_vigia.py:165 · a guarda de hooks/vigia.py:578 tem 4 condições e o teste do M5 cobre só o agent_type ausente; session_id ausente ou vazio e agent_type vazio ficam sem teste de ramo próprio.

## Parecer
Aprovado. O diff faz o que E14.271 pede e nada além: o SessionStart com `agent_type` e `session_id` grava só o papel (cortado em 100 caracteres) em `.forge/run/papeis.json`, dentro da trava do vigia e depois do `vigia.json`; o resume e o compact sem `agent_type` não apagam o registro; `sessao_do_jarvis` usa o `agent_type` do evento e só sem ele lê o lembrado. O desenho L28a fica igual: sessão sem `--agent` não grava e segue calada (teste `test_startup_sem_agent_type_nao_grava_e_cala`). Arquivo ilegível ou que não é objeto cala na leitura e é refeito no próximo SessionStart; a poda às 32 últimas sessões vale pela ordem de inserção, com `pop` antes de regravar a mesma sessão.

Alcance: os dois consumidores (`aviso_time_parado` e `decisao.principal`) filtram `hook_event_name == "Stop"`, então o SubagentStop, que tem a mesma `session_id` do pai, não herda o papel do Jarvis. `hooks/decisao.py` muda só a docstring. Tamanho: cerca de 36 linhas de código em `hooks/vigia.py`, um comportamento, dentro do H1. `docs/hooks.md` saiu do PR (E14.277, d63cd95a), conforme a regra do dono de um arquivo por PR aberto.

Conferido à mão (V2, só o diff):
- `python3 -m unittest tests.test_vigia tests.test_vigia_parado`: 42 testes, OK.
- `bin/forge-mutante --processos 1 tests/mutantes/v048-papel-apos-reinicio.json`: M1 a M7 morreram (M1 por asserção; M2 a M7 por erro, ou seja, o mutante faz a função levantar onde o contrato diz "sem levantar", e isso conta como comportamento).
- M23 realinhado (`--ids M23` em `tests/mutantes/v0480-vigia-time-parado-4.json`): morreu em hooks/vigia.py:560. O alvo continua o mesmo (`return True` no lugar da linha inteira, morto por `test_so_a_sessao_do_jarvis_bloqueia`).
- `bin/forge-mutante --cobertura --base 62d6f42f`: as guardas 560, 566, 572, 578 e 584 estão cobertas por mutante declarado; as linhas 570 e 582 (`except`) estão cobertas por M3 e M6.

CI: `gh pr checks 1001` no d63cd95a está verde em tudo, fora `bateria (espera parecer)`, que espera os pareceres. A1 e A2 viram cartão depois do merge (`R-REVIEW`).
