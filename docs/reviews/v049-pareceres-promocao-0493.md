---
tipo: review
contrato: 1
pedido: release-0.49.3
branch: melhoria/v049-pareceres-promocao-0493
commit: 14c06fd506d6b0dfc86f3faa592195bc3492b2dc
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: pareceres da promoção da 0.49.3 para a develop (PR #1328)

- ci: 14c06fd506d6b0dfc86f3faa592195bc3492b2dc verde

## Conferido
- `git diff --stat origin/develop...14c06fd5`: só os três pareceres da promoção (`docs/reviews/`, `docs/qa/`, `docs/security/release-0.49.3-promocao.md`), 91 linhas, sem código nem regra; 3 commits, um por papel.
- Os três trazem `branch: promocao/0.49.3`, `commit: cb5bf17b8709fd6fa288628e0e19d76984146de2`, `parecer: aprovado` e a linha `- ci:` do head da promoção.
- `gh pr checks 1328` no head 14c06fd5: todos `pass`, fora `bateria (espera parecer)`, pendente por este parecer.
- `bin/forge-check docs` na branch (14c06fd5): sai com erro só no parecer de QA (5 linhas de `## Sondas` fora do formato, R-QA); o resto da árvore passa.

## Achados
- A1 (bloqueante) docs/qa/release-0.49.3-promocao.md:22 · As linhas 22 a 26 do `## Sondas` não seguem `- S<n> · <entrada> · espera: <esperado> · obtido: <obtido>`; `forge-check docs` recusa (R-QA) e o merge deixaria a develop vermelha nesse comando. Corrige o qa-engineer (reformatar as sondas ou movê-las para `## Conferido`).

## Sondas
- S1 · `bin/forge-check docs` na cópia em 14c06fd5 · espera: saída 0 · obtido: saída não zero, 5 linhas "sondas: linha do bloco ## Sondas fora do formato" em docs/qa/release-0.49.3-promocao.md

## Parecer
Reprovado no head 14c06fd5: o diff é só os três pareceres da promoção e o CI está verde, mas o parecer de QA falha no `forge-check docs` (A1). Volta ao qa-engineer; na volta, leio só o delta desse arquivo.
