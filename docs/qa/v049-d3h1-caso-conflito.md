---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-d3h1-caso-conflito
commit: 6636cf5be3e2d6a0708a1dbcf3af04995a43e334
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049-d3h1-caso-conflito (E1.2477, PR 1555)

- ci: 6636cf5be3e2d6a0708a1dbcf3af04995a43e334 verde

`gh pr checks 1555` no head: suíte 1/10 a 10/10, catraca (conferência), instalação, teto de pulados, mutação das specs do diff e verificações longas passam; só `bateria (espera parecer)` pende, que espera este parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O teste novo cai com o mutante D3H1 (guarda `and (arq, nome) in da_branch`, `tests/catraca.py:866`) | `TestesAfrouxados.test_conflito_resolvido_com_o_valor_da_base_nao_barra` | conflito no merge-tree, recuo à versão aprovada crua | falha com o mutante, passa sem ele |
| O teste antigo declarado segue passando sob o mesmo mutante (o caso antigo é absorvido pelo merge limpo) | `test_valor_que_a_base_trocou_e_entrou_por_merge_depois_da_aprovacao_nao_barra` | merge limpo | passa nos dois estados |
| A spec declara o teste novo no D3H1 | `tests/mutantes/v0480-d3-teste-enfraquecido-8.json` | um mutante por guarda; o diff não muda `tests/catraca.py` | conferido |

## Cenários e resultado real
- `python3 -m unittest tests.test_catraca.TestesAfrouxados`: 28 testes, OK.
- Mutante à mão (cópia do head por `git archive`, `de` trocado por `para` do D3H1): o teste novo dá `FAILED (failures=1)`; o antigo dá `OK`. Sem o mutante, o novo passa.
- `bin/forge-mutante tests/mutantes/v0480-d3-teste-enfraquecido-8.json` (rev=8dc55830520a, spec=4f0142d1...): `D3H1 · morreu · tests/catraca.py:866`; `D3H2 · morreu · tests/catraca.py:863`; rc=0.
- Vermelho: a mudança é só de teste, sobre código que já existia; o vermelho é o mutante D3H1, acima.
- Janela de carga (cgroup, sem `cpu.pressure`; `cpu.stat`): início usage_usec 49837565446, throttled_usec 10068024702, nr_throttled 67431; fim usage_usec 49940616972, nr_throttled 67431, throttled_usec 10068024702 (sem estrangulamento na rodada).
