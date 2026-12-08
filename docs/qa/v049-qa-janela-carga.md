---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-qa-janela-carga
commit: aa3e5ef954aa607ad0a229551919774853d43139
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: v049 qa-janela-carga (E1.989)

- ci: aa3e5ef954aa607ad0a229551919774853d43139 verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Item na seção `## E2E` com carga, início, fim, inconclusivo no mesmo item | `test_quatro_palavras_no_mesmo_item`, `test_palavras_espalhadas_nao_valem` | seção certa, item único | passou |
| Lê `cpu.pressure` ou, sem PSI, `cpu.stat`; diz que `/proc/loadavg` não vale, não promete ferramenta | `test_item_cumpre_tudo`, `test_sem_cpu_pressure_reprova`, `test_sem_cpu_stat_reprova`, `test_mandar_ler_o_loadavg_reprova`, `test_prometer_ferramenta_reprova` | texto sem ferramenta inexistente | passou |
| Item anterior não afrouxa | `test_item_anterior_segue` | rótulo mantido | passou |
| Teto de colunas não sobe | `test_linhas_ate_100_colunas` | 100 colunas | passou |
| MAPA liga a skill ao teste novo | leitura do diff de `bin/forge-testes` | regra de grupo preservada | passou |

## Provas à mão
- `cd tests && python3 -m unittest test_qa_janela_carga`: 12 testes, OK; `test_qa_mock_contrato test_comando_pronto`: 11, OK.
- `FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho origin/develop --modulos test_qa_janela_carga`, rc=0: `vermelho: base=02765407c9d4 head=7abcb5fb0cc6 módulos=test_qa_janela_carga (restrito por --modulos)`; `test_item_cumpre_tudo` e `test_quatro_palavras_no_mesmo_item` provam (asserção); os 10 que passam na base são ataques sobre os auxiliares, sem comportamento de skill a provar.
- Mutação manual na skill: trocar `cpu.pressure` quebra 1 teste; trocar `inconclusivo` e `cpu.pressure` quebra 2. Árvore restaurada.
- Texto: sem ferramenta prometida (só cgroup e `cpu.pressure`), neutro, 97 linhas, 30 linhas acima de 100 colunas na skill, igual à base (nenhuma nova).
- `forge-check docs --base develop`: ok.

## Volta 1 (delta 7abcb5fb..aa3e5ef9, A1 do review)
- Texto: o item lê `cpu.pressure` ou, sem ele (PSI desligado), `cpu.stat` (usage, throttled); vale em host sem PSI (neste, `cpu.stat` existe). `/proc/loadavg` segue "não vale"; nada afrouxa (inconclusivo sem janela). 4 linhas de 90, 96, 92 e 43 colunas (teto 100); SKILL.md com 11086 de 11761 caracteres.
- `cd tests && FORGE_SUITE_PROCS=1 python3 -m unittest test_qa_janela_carga test_qa_mock_contrato test_comando_pronto`: 24 testes, OK.
- `FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho origin/develop --modulos test_qa_janela_carga`: `test_item_cumpre_tudo` e `test_quatro_palavras_no_mesmo_item` provam (asserção) na base; `test_sem_cpu_stat_reprova` é ataque ao auxiliar (passa na base, sem comportamento de skill).
- Mutação manual: trocar `cpu.stat` na skill derruba `test_item_cumpre_tudo`. Árvore restaurada.
- PR só entra depois da 0.49.3 na main (condição de merge).
