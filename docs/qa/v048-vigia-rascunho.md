---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-vigia-rascunho
commit: bedadfcf6cb1cc846a8e5ceae046b4b6409d829f
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-03
---
# QA: v048, o vigia por comando (E14.1541, volta 1)

- ci: bedadfcf6cb1cc846a8e5ceae046b4b6409d829f verde

Escopo: delta da volta 1 (`forge-check parecer delta`, `9d02425e..bedadfcf`): `bin/forge-vigia`, `tests/test_forge_vigia.py`, as specs de mutantes e uma linha de `docs/indice-forge.md`. Obrigação: C2 da spec (300 PRs com 250 de fork) e o A1 da volta anterior (99 forks travavam o vigia); o A2 recomendado (docstring) ficou ajustado no texto do módulo.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| C2, fixture da spec (300 PRs, 250 de fork) | `Custo.test_c2_fixture_da_spec_300_prs_250_de_fork_volta_o_reprovado_do_time` | lista com fork abaixo do teto 1000; menos de 20 chamadas | passou (CI) |
| C2, A1 (99 forks) | `Custo.test_c2_99_prs_de_fork_nao_travam_o_vigia` | logo abaixo do antigo teto de 100 | passou (CI) |
| C2, lista cheia é ambígua | `Sozinho.test_b4_...` (1000 PRs: `fim=erro`, sem escrita) | teto novo | passou (CI) |
| A2 (segurança): alvo é o `origin` | `Custo.test_a2_toda_chamada_ao_gh_mira_o_repositorio_do_origin_mesmo_com_gh_repo_de_fora` | `-R` em toda leitura e na escrita; `GH_REPO` do ambiente restaurado | passou (CI) |

## Cenários e resultado real
- CI do `commit:` (`gh pr checks 1152`, check-runs de `bedadfcf`): bateria (pareceres), passos, python 3.14, verificações longas, instalação, as 10 partes da suíte, teto de pulados e catraca (conferência) em `success`; só `bateria (espera parecer)` pendente (espera este parecer; fora do que o G3 exige). Não rodei a suíte (ordem do dono).
- Mutantes (carga 1,7 antes da rodada): `bin/forge-mutante --base 9d02425e... tests/mutantes/v048-vigia-rascunho.json -2.json -3.json` deu `rc=0`, todos `morreu` (M1 a M35, incluindo M30, teto 1000, e M31 a M35, do `-R` e do `GH_REPO`; M29 morreu por erro do teste sob o mutante, que passa sem ele). Linha `base=9d02425e... rev=bedadfcf...` conferida na rodada da spec 1. Nenhum sobrevivente.
- O mutante M30 troca o teto 1000 por 100 e derruba as duas provas do C2: a lacuna da volta anterior está fechada.
- Vermelho antes do verde por `forge-testes --vermelho`: não rodado (suíte pesada, ordem do dono); a prova de que os testes falham sem o código vem dos mutantes M30 a M35 mortos.

## Parecer
Aprovado: o C2 e o A1 da volta anterior estão cumpridos e provados, sem bloqueante novo.
