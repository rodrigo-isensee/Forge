---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-bp15-p1-rollback
commit: 21ba4856e1e4a93b8e55fdfa797c3206ac65262b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: BP15 P1, modelo de passos de rollback (E14.1130, PR 1111)

- ci: 21ba4856e1e4a93b8e55fdfa797c3206ac65262b verde

`gh pr checks 1111` no head 21ba4856: todos os checks concluídos passam (suíte 1 a 10 de 10, passos, pareceres, python 3.14, instalação, teto de pulados, árvore já provada); fica pendente só `bateria (espera parecer)`, que espera este parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O modelo é recusado como está | `test_modelo_do_jeito_que_esta_e_recusado_sem_rodar_nada` | sem passos: saída 2, "nenhum comando rodou" | passou |
| O exemplo preenchido roda em ensaio | `test_exemplo_preenchido_roda_em_ensaio_os_cinco_passos_na_ordem` | 5 de 5 passos, ordem exata | passou |
| Real com alvo de ensaio recusa | `test_real_com_alvo_de_ensaio_recusa_sem_rodar_nada` | alvo fora de real-aceita: saída 2 e nenhum passo rodou | passou |
| Explicação e skills citam `rollback.passos` | `test_explicacao_e_skills_apontam_para_os_passos` | os dois comandos na explicação e a citação nas duas skills | passou |

## Cenários e resultado real
- Os 4 testes passam na cópia limpa do head: `python3 -m unittest tests.test_modelo_rollback` → `Ran 4 tests ... OK`. Testes vizinhos (`test_pos_release`, `test_skills_v0442`): 24 testes OK.
- Vermelho antes do verde, `bin/forge-testes --vermelho origin/develop --modulos test_modelo_rollback`:
  `vermelho: base=37048f5afe61 head=21ba4856e1e4 módulos=test_modelo_rollback (restrito por --modulos)`; os 4 testes: `H=ok · B=erro · prova (API ausente)`; `contagem: prova (API ausente)=4`. Nenhum cai no HEAD.
- Mutação manual no `rollback.passos` (sem mutante declarado: o arquivo é dado, `--cobertura` só lista `não coberto: templates/projeto/docs/devops/rollback.passos`, sem condição Python mudada): (a) `real-aceita` igualado a `ensaio-aceita` do exemplo, 2 falhas, morreu; (b) passo do smoke removido, 1 falha, morreu.
- Orçamento de texto: as duas skills mudaram 1 linha cada e ficaram mais curtas; `tests.test_orcamento_instrucao` (11 testes) OK; `rollback.md` com 1637 bytes.
- Mapa do `bin/forge-testes`: o teste novo é ligado aos arquivos que ele lê (rollback.*, skills ci-cd e observabilidade-incidentes).
- Limitação de ferramenta: `forge-check proximo v048 --etapa E14.1130` recusa a etapa de 4 dígitos (`fora da forma E<n>.<m>`), o defeito conhecido; o brief foi seguido direto.
