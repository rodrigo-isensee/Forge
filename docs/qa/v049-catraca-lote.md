---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-lote
commit: efd16044c6351be6260d7cb6911e6d0815375d09
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049 (E1.302, PR 1198, lote da catraca: I-007 e rótulo cedo I-261)

- ci: efd16044c6351be6260d7cb6911e6d0815375d09 verde (`gh pr checks 1198`: todos pass; catraca, catraca (conferência) e suíte 1/10 a 10/10 verdes).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| I-261: rótulo do dono anterior ao head diz por quê e manda repor | `EsperaNaoEVermelho.test_rotulo_do_dono_anterior_ao_head_espera_e_manda_repor` | rótulo de outra pessoa segue "falta o rótulo" | passou; vermelho na base |
| I-007: troca da develop no mesmo teste depois da aprovação não acusa (caso PR 1082) | `TestesAfrouxados.test_valor_que_a_base_trocou_no_mesmo_teste_depois_da_aprovacao_nao_barra` | merge limpo da base | passou; vermelho na base |
| I-007: troca da própria branch no teste que a base também trocou segue barrando | `test_valor_que_a_branch_troca_no_teste_que_a_base_tambem_trocou_barra` | não afrouxa a guarda | passou (guarda de regressão, verde também na base, como esperado) |
| I-007: conflito com a base cai na medida estrita de antes | `test_conflito_com_a_base_mede_contra_a_versao_aprovada` | conflito do merge-tree | passou (guarda do recuo, verde também na base) |

## Cenários e resultado real
- Verde no head (4 testes novos, sem `-I` porque o módulo carrega `tests` do diretório atual): `Ran 4 tests in 3.730s · OK`.
- Vermelho antes do verde, à mão (só `tests/catraca.py` voltado à base b70f9d18, cópia do QA, sem suíte): `Ran 4 tests · FAILED (failures=2)`; caem `test_rotulo_do_dono_anterior_ao_head_espera_e_manda_repor` e `test_valor_que_a_base_trocou_no_mesmo_teste_depois_da_aprovacao_nao_barra`. Os outros dois são guardas que a base já cumpria.
- Mutantes M1 a M3 (`tests/mutantes/v049-catraca-lote.json`): não rodados aqui (ordem do dono, memória; vale o relato do autor no PR e a leitura). M1 (`if False`) faz o teste de I-261 ver "falta o rótulo": morre. M2 (`if True`) usa a árvore conflitada do merge-tree no lugar da aprovada: o teste de conflito perde a acusação: morre. M3 volta à medida crua: o teste do caso 1082 falha (comprovado pelo vermelho na base, mesma troca). Um mutante por linha de guarda mudada no diff (rótulo, retorno de `aprovado_com_a_base`, chamada).
- Suíte inteira e mutação: no CI do PR (bateria verde acima).
