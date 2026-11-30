---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-faixa-conformidade
commit: d9d1d73bf09d030d34d0aa9c4258c4b444c810ce
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 HOOK-PROPRIA-COPIA, delta da volta 1 (E14.476)

- ci: d9d1d73bf09d030d34d0aa9c4258c4b444c810ce verde

`gh pr checks 1011` no head d9d1d73b: suítes 1/5 a 5/5, bateria (passos, pareceres, python 3.14, verificações longas), instalação, teto de pulados e catraca (conferência) verdes; `catraca (espera rótulo)` e `bateria (espera parecer)` fora da conta.

Delta (`forge-check parecer delta`): `82868c68f774..d9d1d73bf09d`, sem o que veio da develop: `hooks/conformidade.py`, 4 fixtures novas, `tests/test_conformidade_pareceres.py`, `tests/test_hooks.py`, spec de mutantes.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Papel só no fim do nome (S1: `v1-tech-lead-fix-qa-engineer` recusa) | `propria-copia-papel-no-meio-bloqueia` | papel no meio | passou |
| Papel no slug não vale (A1: `v1-qa-engineer-fix-tech-lead-2` libera ao tech-lead) | `propria-copia-papel-no-slug-libera` | sufixo `-2` | passou |
| Ligação simbólica da própria cópia para a raiz recusa pelo caminho real (A2) | `propria-copia-ligacao-raiz-bloqueia` | permissão (ligação) | passou |
| Papel vazio (`forge:`) não casa (A3: `v1--2`) | `propria-copia-papel-vazio-bloqueia` | vazio | passou |
| Corpus 8 recusas e 6 liberações | `PropriaCopia.test_fixtures_propria_copia` (mínimo 14) | suíte vazia | passou |

## Evidências
- Vermelho: `bin/forge-testes --vermelho 82868c68f774 --modulos tests.test_conformidade_pareceres`; `PropriaCopia.test_fixtures_propria_copia · H=ok · B=falha · prova (asserção)`; contagem: não prova (passa na base)=52; prova (asserção)=1. As fixtures novas falham na base.
- Mutantes: `bin/forge-mutante tests/mutantes/v048-faixa-conformidade.json --base 82868c68f774` com `base=82868c68f774bd8dca26f59ee0c55a1d682dd0d1 ... rev=d9d1d73bf09d030d34d0aa9c4258c4b444c810ce`: M1, M6, M2, M3, M4, M5, M7, M8 todos `morreu`; sobrevivente: nenhum.
- Cobertura: `--cobertura --base 82868c68f774`: `hooks/conformidade.py:4946` coberta por M4, M7 e M8; nenhuma condição sem mutante.
- Corpus de custo: dentro do teto (teto de pulados e suítes do CI verdes no head; o diff só soma fixtures `propria-copia-*`, que só rodam para subagente na sessão do Forge).
- `python3 -m unittest tests.test_conformidade_pareceres.PropriaCopia`: OK localmente.
