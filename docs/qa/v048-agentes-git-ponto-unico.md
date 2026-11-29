---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-agentes-git-ponto-unico
commit: bbae65a7bd1d9822381f549a1e5efe39bdc884c6
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 GIT-FORA-DO-PONTO-UNICO no GitEmLote (E14.497, PR 1025, delta da volta 1, head bbae65a7)

- ci: bbae65a7bd1d9822381f549a1e5efe39bdc884c6 verde

Delta de b4af760c a bbae65a7 (`forge-check parecer delta`): só `tests/mutantes/v048-agentes-git-ponto-unico.json`, que ganha o M2 com o campo `equivalente`. O código de produção e os testes não mudaram desde a 1ª rodada.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Objeto ausente em clone parcial não roda o `uploadpack` da pasta | `LoteSemTransporte.test_objeto_ausente_no_clone_parcial_nao_roda_o_uploadpack_da_pasta` | objeto ausente com promisor e `uploadpack` armado | passa; falha na base; M1 morre |
| Objeto presente segue respondido | `LoteSemTransporte.test_objeto_presente_segue_respondido` | objeto presente | passa (regressão) |
| `GIT_NEUTRO` no comando do lote (A1 da 1ª rodada) | M2 declarado equivalente | n/a | aceito (abaixo) |

## Execução
- `bin/forge-mutante tests/mutantes/v048-agentes-git-ponto-unico.json --base b4af760c61124d9939ffb9a4c78a3a52f5df1e7f`: `base=b4af760c... mb=b4af760c... rev=bbae65a7...`; `M1 · morreu · hooks/agentes.py:1125`; `M2 · equivalente · hooks/agentes.py:1126`; rc 0. O M2 tem `testes` e a ferramenta rodou o módulo sob o mutante: nenhum teste o matou, então a equivalência não é invalidada.
- A justificativa do M2 se sustenta: `cat-file --batch-check` não lê o índice (o `core.fsmonitor` não roda), não dispara hook (`core.hooksPath`) nem imprime log (`log.showSignature`); a 1ª rodada já mostrou M2 sobrevivendo, e o autor o declarou equivalente como eu aceitei. A1 da 1ª rodada resolvido.
- A2 da 1ª rodada resolvido: `catraca (conferência)` e `teto de pulados (python 3.12)` agora passam.
- CI do head (`gh pr checks melhoria/v048-agentes-git-ponto-unico`): suíte 3.12 partes 1 a 5, bateria (espera parecer, pareceres, passos, python 3.14, verificações longas), catraca, catraca (conferência), instalação, teto de pulados e árvore já provada: todos pass.
- Não rerrodei a suíte inteira (G3): vale o CI do mesmo sha.
- O A1 recomendado do review (função do forge-check que devolva o ambiente do ponto único) vira cartão depois do merge; não bloqueia.
