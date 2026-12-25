---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-git-em-lote
commit: 67d392f7b8b1c2e6e296624886767a500b71fac5
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v052, leitura dos conferidos em lote (E900.26, PR 1736)

## Achados

- A1 (recomendado) bin/forge-check:3123 · sha de tag anotada numa linha `parecer conferido` ou `entrega conferida`: antes valia o commit apontado, agora o conjunto não o acha (reproduzido). Nenhum registro atual tem o caso; resolver o sha até o commit ou declarar o limite na docstring.

## Parecer
Aprovado, sem bloqueante.

afrouxamento real: não. Nenhuma guarda sai: muda só o modo de perguntar ao git se o commit está na ref e fora da base, e a falha do git dá o mesmo resultado de antes. A exceção é a tag anotada (A1), fora da forma que o registro usa.

**A resposta é a mesma de antes?** Sim em todos os casos conferidos, menos a tag anotada. Comparei as duas versões do `bin/forge-check` (Base-sha e head) em 320 casos sorteados, com merges, clone raso, sha ausente, sha que não é commit, ref ausente e base que não resolve: nenhuma diferença, com 19 entregas da branch e 82 leituras com parecer fora da ref entre os casos.
- Sha ausente: a entrega não conta e o parecer segue como erro.
- Ref ausente: a entrega não conta e o parecer segue tratado como fora da ref.
- `rev-list` que falha com saída cortada: a saída é descartada (`bin/forge-check:3270`), com teste próprio nas duas funções.
- Tag anotada: a entrega passa a não contar (recusa a mais); o parecer que já está na ref passa a ser lido como fora dela.

**A spec que mudou fora do desenho segue provando?** Sim. Em `tests/mutantes/v047-conferida-por-branch.json`, os dois mutantes do `ja_na_base` passam a um teste direto da função, com os quatro casos (no Base-sha, fora dele, na `origin/<base>`, fora das duas). A troca é necessária, porque a `conferida_da_branch` deixou de chamá-la. O uso da `origin/<base>` nessa função segue provado na spec nova, e os testes de volta antigos continuam na suíte.

**Código:** 4 linhas em `bin/forge-check`, reúso de `trabalho_da_branch`, sem mecanismo novo. Os testes novos cobrem o ramo de falha e a contagem de processos com 3 e com 30 linhas. O PR traz critério de reversão e diz o que não verificou.

**Testes rodados aqui:** `tests.test_forge_check_git_em_lote` e `tests.test_conferida_por_branch`, 23 testes, OK. Suíte e mutação lidas do CI. Os tempos de antes e depois são a medida do autor; não os refiz.

- ci: 67d392f7b8b1c2e6e296624886767a500b71fac5 verde
