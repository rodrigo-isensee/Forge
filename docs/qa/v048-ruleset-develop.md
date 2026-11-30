---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-ruleset-develop
commit: 8b25e2598df682aee5e5438625fe2c22ac826e2f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 ruleset da develop (E14.792)

Mudança só de documento: seção nova em `docs/protecao-de-branch.md` e fragmento de changelog. Sem PR aberto: a suíte inteira fica para o CI do PR; este parecer não afirma CI verde.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Estado descrito bate com o ruleset 26701749 | CT-01 GET `rulesets/26701749` | lista de checks e `integration_id` | passou: só `required_status_checks` (bateria, bateria (python 3.14), catraca, todos 15368), `bypass_actors: []`, `enforcement: active`, alvos develop e main |
| Estado descrito bate com o 25432260 | CT-02 GET `rulesets/25432260` | alvos | passou: homolog e main, com `deletion` e `non_fast_forward` |
| PUT leva a lista inteira sem perder checks | CT-03 extração e `json.loads` do corpo | regra omitida no PUT some | passou: JSON válido; chaves aceitas pelo PUT; `required_status_checks` com os 3 checks (strict e do_not_enforce iguais ao lido), `deletion`, `non_fast_forward`; conditions e bypass iguais ao lido |
| Conferência por leitura | CT-04 revisão dos comandos | só GET | passou: `rules/branches/<b>` e `rulesets/<id>` sem método nem campo |
| Reversão | CT-05 revisão | campos de leitura fora do PUT | passou: cópia prévia no passo 1, campos removidos listados, efeito do force push recusado ao dono explicado |
| Nada aplicado pelo time | CT-06 diff | n/a | passou: diff de 2 arquivos, só texto; a seção cita `R-CONFORMIDADE` |
| Nenhum fluxo da fábrica força push na develop | CT-07 grep em bin, scripts, hooks, .github | non_fast_forward não quebra o fluxo | passou: só proibições de force push |

Observação: o estado lido hoje (GET, sem escrita) é idêntico ao registrado no texto de 30/11.

## Provas
- PQ-1: `git ls-remote origin refs/heads/melhoria/v048-ruleset-develop` = `8b25e2598df682aee5e5438625fe2c22ac826e2f`, igual ao head revisado.
