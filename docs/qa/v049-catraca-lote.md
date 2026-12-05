---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-lote
commit: 1f90254f250ccf7bb35c4d11fae870bf44845b78
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049 (E1.302, PR 1198, lote da catraca: I-007 e rótulo cedo I-261)

- ci: efd16044c6351be6260d7cb6911e6d0815375d09 verde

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

## Rodada 2 (revalida a volta da segurança, head de código 1f90254f250ccf7bb35c4d11fae870bf44845b78)
- ci: 1f90254f250ccf7bb35c4d11fae870bf44845b78 verde
- detalhe do ci: check-runs do sha 1f90254f lidos por gh api: 26 concluídos, 21 success (suíte python 3.12 partes 1 a 10, bateria python 3.14, verificações longas, pareceres, passos, suíte verde falta parecer, teto de pulados, instalação python 3.14, árvore já provada na develop, cancela runs obsoletos, catraca conferência, catraca conferência verde falta rótulo) e 5 skipped (jobs de push na develop e cobertura informativa); nenhum failure.
- Delta (`forge-check parecer delta`: revalida sim): `tests/catraca.py` (`--attr-source=<árvore vazia>` no `merge-tree`) e `tests/test_catraca.py` (+1 teste). Critério: A1 da segurança (S1): `merge=union` no `.gitattributes` do head não pode desligar o recuo ao aprovado.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| S1: atributo `merge=union` do head não esconde a troca da branch | `TestesAfrouxados.test_merge_union_no_gitattributes_da_arvore_nao_desliga_o_recuo_ao_aprovado` | driver de merge escolhido pela árvore de trabalho | passou no head; vermelho sem a correção |

- Verde no head: `Ran 1 test · OK`.
- Vermelho antes do verde, à mão (só `tests/catraca.py` voltado ao efd16044, restaurado depois, sem suíte): `AssertionError: 0 != 1 : []` e `FAILED (failures=1)`; o teste espera 1 violação e obtém 0 sem a correção.
- Suíte e mutantes: não rodados (ordem do dono); a bateria do PR cobre a suíte. A linha mudada (a chamada do `merge-tree`) é a mesma que M2 e M3 já guardam, e o teste novo a prova.
- Achados: nenhum. Bugs: 0.
