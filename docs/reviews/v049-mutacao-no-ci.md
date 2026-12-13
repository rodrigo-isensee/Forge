---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutacao-no-ci
commit: 27c9c9efda95e01317ccd55f0609ae0d8d39dc42
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (E1.1920, PR 1447, prova de mutação no CI)

Head conferido: `gh pr view 1447 --json headRefOid` = 27c9c9efda95e01317ccd55f0609ae0d8d39dc42, sem commit depois do revisado.

- ci: 27c9c9efda95e01317ccd55f0609ae0d8d39dc42 verde (run 49169131434; todos em pass ou skipping, fora `bateria (espera parecer)` e `catraca (espera rótulo)`, pendentes por desenho)
- contagem: 1 bloqueante, 0 recomendado

## Testes alinhados (pedido do brief)
- `test_suite_partes` (agregador): o conjunto de needs ganhou `mutacao-lista` e `mutacao` e segue por igualdade; não afrouxou.
- `test_ci_local`: o env do agregador ganhou as duas variáveis e o laço de falha passou de 4 para 6; ficou mais forte.
- `test_catraca`: a lista de `timeout-minutes` segue por igualdade, com os dois novos (5 e 20) na posição certa; não afrouxou.
- M6 de `v046-ci-lote-e1`: o `de`/`para` só acompanha a linha nova de needs e ainda tira `verificacoes`; mesma guarda, mesmo teste. O job `mutacao` rodou essa spec neste PR e passou.
- `test_forge_pronto`: sem mudança no diff; a comparação de `JOBS_DO_AGREGADOR` com os `name:` do ci.yml segue verde, mas não modela o nome que o GitHub dá à perna da matriz (A1).
- F6 (`test_suite_partes`): a troca de `assertNotIn("forge-mutante", texto)` por "só o job `mutacao` cita o forge-mutante" é exceção estreita: igualdade de lista com um item, sobre todos os blocos de job; fora dos jobs o texto não executa. Aceito.

## Achados
- A1 (bloqueante) bin/forge-check:12406 · JOBS_DO_AGREGADOR exige o check "CI/mutação (specs do diff)", mas o GitHub acrescenta a spec ao nome da perna (`mutação (specs do diff) (tests/mutantes/v046-ci-lote-e1.json)` no CI deste PR): o prova_do_ci dá exigido ausente em todo PR com spec no diff (S1).

## Sondas
- S1 · checks_ruins(".", {"number":1447,"baseRefName":"develop"}, fora=FORA_DA_ENTREGA, mais=JOBS_DO_AGREGADOR) no head 27c9c9ef · espera: nenhum ruim de mutação (o job passou) · obtido: ['CI/mutação (specs do diff) (exigido, ausente)']

## Parecer
Reprovado. O job e o agregador estão certos (o `bateria` exige `mutacao` em success, a perna vazia passa por dentro, sem segredo nem cache, SPEC por env) e os testes alinhados não enfraqueceram; a troca do F6 é estreita.

A1: o comentário em `.github/workflows/ci.yml:836` ("nome fixo") não vale para matriz: com `name:` sem expressão de matriz, o GitHub acrescenta os valores. O fake de `tests/test_forge_pronto.py:347` usa o nome exato e fica verde com o defeito (checklist 12). Sugestão (escolha do autor): tirar a perna da matriz de `JOBS_DO_AGREGADOR` (o `bateria` já a exige pelo agregador) ou casar esse par por prefixo `mutação (specs do diff)` em `checks_ruins`, com teste cujo fake traga o nome com o sufixo da spec. Severidade: bloqueia.
