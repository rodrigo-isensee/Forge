---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-semaforo-agentes
commit: 8aa3f0a7db3d2b3c6b36caac13841440ec0f4b8c
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: v048 semáforo da rodada pesada (E14.1453, PR 1143)

Sem a linha `ci:`: o CI não rodou no head 8aa3f0a7 (o `gh pr checks 1143` mostrou checks pendentes, nenhum concluído). Este parecer não afirma CI; a evidência abaixo é local.

## Critério → teste → resultado
| Critério (O7-SEMAFORO-PESADO) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| forge-testes dirigido pede a vez antes da rodada | test_forge_testes_pede_a_vez_antes_do_teste | ordem (vez antes do teste) | passou; prova (cai na base) |
| forge-mutante pede a vez | test_forge_mutante_pede_a_vez_antes_da_rodada | n/a | passou; prova (cai na base) |
| sob o envio (FORGE_ENTRADA=push) não pede de novo | test_sob_o_envio_nao_pede_de_novo | vez dupla | passou; controle (passa na base) |
| espera e nunca falha: semáforo com saída 3 | test_semaforo_que_falha_nao_barra_a_rodada | falha do hook | passou; prova |
| teto: semáforo travado é encerrado, a rodada segue | test_semaforo_que_passa_do_teto_e_encerrado_e_a_rodada_segue | prazo de 300 s (1 s no teste) | passou; prova |
| hook ausente ou symlink: a rodada segue sem rodar o hook | test_hook_ausente_ou_symlink_nao_barra_a_rodada, test_forge_mutante_com_symlink_nao_roda_o_hook | symlink, ausência | passou |
| pasta da máquina não gravável (sandbox): pula sem erro | test_pasta_da_maquina_so_leitura_nao_pede_a_vez, test_pasta_da_maquina_nao_gravavel_pula_sem_erro | pasta sem escrita | passou |
| o hook real com --rodada grava a vez | test_o_hook_com_rodada_pega_a_vez | controle dos dois acima | passou; prova |
| mapa de testes cobre o novo teste | test_testes_tocados, test_afetados_catraca_custo (linhas mudadas) | MAPA | passou |

## Cenários e resultado real
- Vermelho antes do verde: `bin/forge-testes --vermelho 7b9a4b063cea7fb4821366801f362cbe9a22dc91 --modulos test_semaforo_rodada` saiu 0, `base=7b9a4b063cea head=8aa3f0a7db3d`: 5 testes provam (4 por asserção, 1 por API ausente) e 4 passam na base, que são controles negativos (envio, hook ausente, symlink, pasta não gravável); nenhum cai no HEAD.
- Mutação: `bin/forge-mutante tests/mutantes/v048-semaforo-agentes.json` saiu 0, SR-M1 a SR-M10 todos `morreu`. `--cobertura --base 7b9a4b063cea` lista toda condição mudada como coberta, e hooks/pesado.py:481 isenta com justificativa (pasta padrão da máquina, só aponta para o HOME real); nenhuma linha de guarda sem mutante.
- Testes afetados à mão no head: `python3 -m unittest tests.test_semaforo_rodada tests.test_testes_tocados tests.test_afetados_catraca_custo tests.test_pre_push_semaforo tests.test_pesado_fila` deu `Ran 265 tests in 366.488s`, `OK (skipped=1)`. O pulado é um só, em módulo que o diff não escreveu; não conta como aprovado.
- Diff lido: `esperar_a_vez` em forge-testes e forge-mutante só roda com módulos ou suíte dirigida, respeita FORGE_ENTRADA=push, recusa symlink, tem teto por FORGE_SEMAFORO_ESPERA_S e trata OSError, ValueError e TimeoutExpired; `evento_da_rodada` devolve None sem pasta gravável. Sem bug encontrado.
- Acessibilidade e E2E de navegador: não se aplicam (sem interface).
- A suíte inteira e o check `bateria` não foram citados: o CI não rodou neste head.
