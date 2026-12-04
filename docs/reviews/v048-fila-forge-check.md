---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-fila-forge-check
commit: e5433f8f5cf4731c1aa88973e57febb10498c60d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-03
---
# Review: v048 (E14.1531, PR 1153, FORGE-CHECK-GIT-EM-LOTE)

1.ª rodada, head e5433f8f sobre a develop em 8adc3059 (3 commits do item e 1 merge da develop). Instância diferente da autora.

## CI
- ci: e5433f8f5cf4731c1aa88973e57febb10498c60d verde

`gh pr checks 1153` no head e5433f8f (run 47189031153 e catraca 47196565065): as 10 partes da suíte, `instalação (python 3.14)`, `teto de pulados`, `bateria (passos)`, `bateria (verificações longas)`, `bateria (python 3.14)`, `catraca` e `catraca (conferência)` em `pass`; só `bateria (espera parecer)` pendente, que espera os pareceres. Suíte não rerrodada.

## O que li
- `bin/forge-check`: `trabalho_da_branch` (nova), `desde_valido` e `base_sha_como_desde`, e as funções que elas substituem (`sha_do_commit`, `e_ancestral`, `ja_na_base`, `bases_do_pedido`).
- `tests/test_forge_check_git_em_lote.py` (8 testes), os 4 testes novos de `tests/test_conferida_por_branch.py`, a troca em `tests/test_hooks_agentes_autor.py`, `bin/forge-testes` (módulo novo em `FORGE_CHECK`), a spec `tests/mutantes/v048-fila-forge-check.json` e os trechos realinhados em `lote-l08-e12.json`, `pn1-desde-base.json`, `t6t3-mensagem.json` e `v047-conferida-por-branch.json`; fragmento `changelog.d/v048-fila-forge-check.md`.

## Conferência
- Correção: `rev-list <head> ^<base_sha> ^<base_ref>` devolve exatamente os sha40 ancestrais do head fora das duas bases, que é a condição antiga (`sha_do_commit(c) == c`, `e_ancestral(c, head)`, `not ja_na_base`). Base que não resolve sai do `^` (como o `e_ancestral` que falhava); head que não resolve ou `rev-list` que falha dão o conjunto vazio (falha fechada, nenhuma candidata). As bases entram já resolvidas em sha40, então nada do pedido vira opção do git.
- Equivalência no histórico real: funções antigas (`git show 8adc3059:bin/forge-check`) contra as novas sobre o `## Histórico` real da v048 (164 linhas), heads e5433f8f e c1f142f0, base 8adc3059 com e sem `refs/remotes/origin/develop` e base que não resolve: 6 casos, todos IGUAL.
- Bordas num repositório sintético (merge da develop na branch, tag anotada, `--all`, `HEAD~1`, `nao`, base adiante do head): 210 combinações de head, Base-sha e base_ref, nenhuma divergência entre a seleção antiga e `trabalho_da_branch`.
- Testes do item: `python3 -m unittest tests.test_forge_check_git_em_lote`: 8 testes, OK. Há teste do ramo de falha de cada guarda (head ausente, base_ref ausente, `rev-list` com 128) e a medida do lote (processos do git não crescem com as linhas).
- Mutantes: `bin/forge-mutante --processos 1 tests/mutantes/v048-fila-forge-check.json` (com carga 7,92): 8 de 8 mortos (GL-M1 por erro do teste declarado, que conta como morto). `--cobertura --base 8adc3059`: toda guarda mudada coberta, a isenção do `sha_do_commit(raiz, c) == c` justificada. As specs realinhadas não rodaram aqui (ordem de trabalho leve: só a spec do item); a volta dos 6 sobreviventes é o commit e5433f8f e o CI do head está verde.
- Tamanho (H1): cerca de 20 linhas de código em `bin/forge-check`, um comportamento.
- Testes alterados: a troca em `test_hooks_agentes_autor.py` passa a afirmar o teto também sem o lote do hook, o que é a consequência medida do item; não afrouxa a recusa (a resposta com e sem lote segue igual).

## Achados
- A1 (recomendado) hooks/agentes.py:1263 · com o forge-check já em lote (o teste agora prova até 20 processos sem o `GitEmLote` do hook), medir se o `GitEmLote` ainda corta algo no `brief_vencido`; se não, removê-lo num cartão, com a medida antes e depois.

## Sondas

## Parecer
Aprovado. O item faz o que o cartão FORGE-CHECK-GIT-EM-LOTE pede: a mesma escolha do Desde e do Base-sha como Desde com um `rev-list` só no lugar de 3 a 4 processos por linha do `## Histórico`, com falha fechada, teste do ramo de falha de cada guarda, 8 mutantes mortos, equivalência conferida no histórico real e em 210 bordas sintéticas, e CI verde no head. A1 é limpeza possível, não defeito; vira cartão depois do merge.
