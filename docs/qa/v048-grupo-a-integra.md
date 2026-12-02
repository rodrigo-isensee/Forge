---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-grupo-a-integra
commit: 92bbd953c0feaa1e72d894a6895e011d5d5625a7
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: v048-grupo-a-integra (PR 1135, E14.1367), revalidação da volta 1

- ci: 92bbd953c0feaa1e72d894a6895e011d5d5625a7 verde

## Revalidação (delta 21121a6d..92bbd953: bin/forge-check, tests/test_selo_e_entrega.py, specs de mutantes)
| Achado anterior | Estado no head | Prova |
|---|---|---|
| A1 (cláusulas `startswith(PREFIXO_DE_PARECER)` e `group(2) == branch != group(1)`) | resolvido | Q1 e Q2 agora morrem; autor: GJ-M6 e GJ-M7 morrem |
| A2 (espaço em `FORA_DO_878 =`) | resolvido | o diff restaura `FORA_DO_878 = '...'` |
| A3 (Q4, Q5, Q6) | resolvido | Q5 e Q6 morrem (GJ-M8, GJ-M9); Q4 equivalente (GJ-M10), conferido |

- Q4 (equivalente, aceito): `juncao_de_item_selado` só é chamada por `merges_nao_conferidos`, cujo único chamador (`bin/forge-check:3894`) passa `caminho`, um `Path` (truthy; `caminho.stem` é usado no mesmo corpo). Sem `caminho`, `branch` também vem `None` por padrão e `m.group(2) == branch` já fecha.
- Classe `JuncaoDeItemSelado` no head: `Ran 13 tests ... OK`.
- Mutantes meus (spec `qa-q.json`, fora do repositório, `rev=92bbd953c0fe`): Q1, Q2, Q3, Q5, Q6 morreram; Q4 sobreviveu por equivalência.
- Mutantes do autor (`bin/forge-mutante tests/mutantes/v048-grupo-a-integra.json tests/mutantes/v048-grupo-a-integra-2.json`): GJ-M1 a GJ-M9 morreram; GJ-M10 equivalente declarado.
- Docstring e conflito resolvido à mão: no delta de `bin/forge-check` só a docstring mudou, sem efeito de lógica.
- CI: `gh pr checks 1135` no head 92bbd953: suíte 1 a 10, bateria (pareceres, passos, python 3.14, verificações longas), instalação, teto de pulados e catraca (conferência) em pass; bateria (espera parecer) e catraca (espera rótulo) dependem dos pareceres e do rótulo.
