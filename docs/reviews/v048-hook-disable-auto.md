---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-hook-disable-auto
commit: 4479c2e3b78ee33b8cd3b75903d8269c46c5ec4a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 · HOOK-DISABLE-AUTO (E13.2), volta 1 (E14.56)

PR #969, head 4479c2e3, base develop. Revalidação pelo delta 897d2036..4479c2e3 (E14.56).

## Delta lido
`forge-check parecer delta docs/reviews/v048-hook-disable-auto.md`: no domínio, bin/forge-testes, hooks/parecer.py, a fixture nova `pr-merge-desarma-auto-admin-antes-do-merge-bloqueia.json`, tests/mutantes/v048-hook-disable-auto.json e -2.json, tests/test_hooks_desarma_auto.py. O merge de19dffc (develop 4222d7ee) não tem resolução própria (`git show --cc` vazio); do bin/forge-testes, o autor mudou só as duas tuplas, o resto veio da develop.

## Verificação
- ci: 4479c2e3b78ee33b8cd3b75903d8269c46c5ec4a verde
- CI do head: suíte partes 1 a 5, bateria (passos, verificações longas, python 3.14), instalação, teto de pulados e árvore provada verdes; bateria, bateria (pareceres) e catraca esperam o parecer; catraca (conferência) espera o rótulo (R-CONFORMIDADE, hooks/parecer.py protegido), como na 1.ª rodada.
- A1 resolvido: `test_hooks_desarma_auto` em FORGE_CHECK e REAPROVEITAM_O_LOTE; `python3 -m unittest tests.test_testes_tocados` OK (202 testes) e a parte 1/5 do CI verde.
- A2 resolvido: `desarma_o_auto(toks[i + 1:j] + args)` lê as opções entre `pr` e `merge`. Sondas no analisar(): `gh pr --admin=true merge x --disable-auto` dá prmerge; `gh -R o/r pr merge …`, `gh --repo o/r pr merge …`, `gh pr -R o/r merge …`, `gh pr --repo=o/r merge …`, `GH_REPO=o/r gh pr merge …` (todos com `--disable-auto`) seguem como desarme; `gh pr -R --admin merge x --disable-auto` segue desarme (o `--admin` é o valor do -R, como no gh). `gh -Ro/r pr merge x --disable-auto` passou a seguir como merge (grupo curto): mais estrito, nunca mais frouxo.
- Teste do diff: `python3 -m unittest tests.test_hooks_desarma_auto` OK (2 testes, 10 fixtures; as que bloqueiam passaram de 7 para 8).
- Mutantes: `bin/forge-mutante tests/mutantes/v048-hook-disable-auto-2.json --processos 1`: M9 morreu (hooks/parecer.py:494); `tests/mutantes/v048-hook-disable-auto.json`: M1 a M8 morreram com o `de` novo de M1 e M8.
- Tamanho (H1): 3 linhas de código no delta, um comportamento.

## Parecer
Aprovado. Os dois achados da 1.ª rodada foram corrigidos no delta, sem bloqueante novo; a leitura do `-R`/`--repo` antes ou depois do `pr` não mudou.
