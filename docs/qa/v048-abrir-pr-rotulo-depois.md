---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr-rotulo-depois
commit: 39ed70e121e6acb94aff8769d0b44848f7fccd93
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: v048 abrir PR sem exigir antes o rótulo (E14.1429, PR 1139, delta da volta)

Sem a linha `ci:`: o GitHub Actions está em queda parcial e o CI do head 39ed70e1 não rodou (o `gh pr checks` só mostra runs de push na develop, `bateria (passos)` pendente, suíte pulada). O parecer vale pelas provas locais abaixo; o `forge-check pr` decide sobre o CI.

Delta (192c9ca3..39ed70e1): só `tests/mutantes/v048-abrir-pr-arquivos.json` (M1, M8) e `v048-abrir-pr-arquivos-2.json` (N3). Nenhum código de produção mudou.

## Achado anterior
| Achado | Conferência | Resultado |
|---|---|---|
| A1 (bloqueante) M1, M8 e N3 com `de` fora da fonte | `bin/forge-mutante --conferir --todas`: nenhuma linha cita as specs `abrir-pr` (as restantes são de outros pedidos, pendentes toleradas); `python3 -m unittest tests.test_forge_mutante`: 161 testes, OK | resolvido |

## Mutantes
`bin/forge-mutante tests/mutantes/v048-abrir-pr-arquivos.json tests/mutantes/v048-abrir-pr-arquivos-2.json` (rev=39ed70e121e6): M1 a M8 e N1 a N6 todos `morreu` (14/14; N6 com `(erro)` esperado, o teste passa sem o mutante). M1 e M8 mantêm o teste declarado e agora têm trechos que existem uma vez na fonte; N3 morre em `bin/forge-abrir-pr:201`.
`bin/forge-mutante tests/mutantes/v048-abrir-pr-rotulo-depois.json`: M1 a M7 `morreu`. Sobrevivente: nenhum.

Os critérios do brief anterior seguem como no parecer 192c9ca3 (nada mudou em código ou teste de regra neste delta).
