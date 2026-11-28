---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-validar-yaml-workflow
commit: db1a7af9ad14f3ef1690a09a31cdefb21668c8c7
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: validador de YAML dos workflows (E13.6; delta da volta 4, E14.31)

- ci: db1a7af9ad14f3ef1690a09a31cdefb21668c8c7 verde
- CI lido: run 46175938472: suíte 1 a 5 de 5, bateria passos, python 3.14 e verificações longas, teto de pulados, instalação e árvore já provada em pass; catraca e catraca (conferência) pass no run 46175938460; fora bateria (pareceres) e bateria

## Delta 8bf54d37..db1a7af9 (só tests/, o script não mudou)
| Mudança | Teste / mutante | Fronteira protegida | Resultado |
|---|---|---|---|
| tab depois de "-  " conta na coluna do item (A1 do review) | test_tab_depois_do_traco_conta_na_coluna_do_item; spec -b M5 (`in " \t"` por `in " "`) e M6 (`while False and`) | tab como separador do item | M5 e M6 `morreu` por asserção |
| condição `not par` (A2 do review) | spec -b M7 (`if not par or resto:`), teste test_defeito_depois_de_linha_sem_par_continua_sendo_achado | linha sem par | M7 `morreu` por asserção |
| `.github` como link com `workflows/x.yml` fora (A3) | test_pasta_de_workflows_ou_github_como_link_sai_2 | saída 2 não vem de "nenhum workflow" | passou |

## Cenários e resultado real
- Local: `python3 -m unittest tests.test_validar_yaml_workflow` = 22 testes OK.
- `bin/forge-mutante tests/mutantes/v048-validar-yaml-workflow-b.json` (rev db1a7af9ad14): M1 a M7 todos `morreu`, nenhum `(erro)`. Spec principal (rev db1a7af9ad14): todos `morreu`, 0 linhas `(erro)`.
- `bin/forge-mutante --cobertura --base a19718532c83`: 0 linhas `sem mutante`; `--base 8bf54d37`: 0 linhas `sem mutante` (linhas 41 e 49 cobertas por M5/M6 e M7). Isso reverte o motivo da falha da catraca do review.
- Troca da linha 41 à mão (`in " \t"` por `in " "`): o teste novo falha (FAILED failures=1), o único. M7 à mão na linha 49: 8 testes falham, entre eles o de defeito depois de linha sem par.
- `bin/forge-testes --vermelho 8bf54d37 --modulos test_validar_yaml_workflow`: rc 0 mas "nenhum teste prova a mudança" (22 `não prova (passa na base)`), esperado: a base 8bf54d37 já tem o script igual e a volta só acrescenta teste; o vermelho do teste novo é a troca da linha 41 acima.

## Parecer
Aprovado no delta: A1 e A2 do review fechados (guarda da linha 41 e condição da linha 49 com mutante que morre pela asserção, mais o teste do tab depois do traço, vermelho com a troca da linha 41) e A3 fechado (`workflows/x.yml` na pasta de fora). Sem achado novo. Problema antigo fora do delta: nenhum.
