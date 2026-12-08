---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-qa-janela-carga
commit: 7abcb5fb0cc667b52d33c4f0054fc065d0a8ae49
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: v049 qa-janela-carga (E1.989)

- ci: 7abcb5fb0cc667b52d33c4f0054fc065d0a8ae49 verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Item na seção `## E2E` com carga, início, fim, inconclusivo no mesmo item | `test_quatro_palavras_no_mesmo_item`, `test_palavras_espalhadas_nao_valem` | seção certa, item único | passou |
| Lê `cpu.pressure`, diz que `/proc/loadavg` não vale, não promete ferramenta | `test_item_cumpre_tudo`, `test_sem_cpu_pressure_reprova`, `test_mandar_ler_o_loadavg_reprova`, `test_prometer_ferramenta_reprova` | texto sem ferramenta inexistente | passou |
| Item anterior não afrouxa | `test_item_anterior_segue` | rótulo mantido | passou |
| Teto de colunas não sobe | `test_linhas_ate_100_colunas` | 100 colunas | passou |
| MAPA liga a skill ao teste novo | leitura do diff de `bin/forge-testes` | regra de grupo preservada | passou |

## Provas à mão
- `cd tests && python3 -m unittest test_qa_janela_carga`: 12 testes, OK; `test_qa_mock_contrato test_comando_pronto`: 11, OK.
- `FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho origin/develop --modulos test_qa_janela_carga`, rc=0: `vermelho: base=02765407c9d4 head=7abcb5fb0cc6 módulos=test_qa_janela_carga (restrito por --modulos)`; `test_item_cumpre_tudo` e `test_quatro_palavras_no_mesmo_item` provam (asserção); os 10 que passam na base são ataques sobre os auxiliares, sem comportamento de skill a provar.
- Mutação manual na skill: trocar `cpu.pressure` quebra 1 teste; trocar `inconclusivo` e `cpu.pressure` quebra 2. Árvore restaurada.
- Texto: sem ferramenta prometida (só cgroup e `cpu.pressure`), neutro, 97 linhas, 30 linhas acima de 100 colunas na skill, igual à base (nenhuma nova).
- `forge-check docs --base develop`: ok.
