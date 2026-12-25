### Corrigido
- forge-copia: o `limpar` e o `varrer` deixam a cópia que tem arquivo marcado `assume-unchanged` ou `skip-worktree` no índice, cuja edição o `git status` não mostra e a limpeza apagava; a recusa diz o arquivo e como tirar a marca, e a cópia com sparse-checkout passa a ficar (E900.107)
