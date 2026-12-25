### Corrigido
- forge-copia: o `limpar` e o `varrer` deixam a cópia que tem submódulo (gitlink) no índice, porque o trabalho dentro dele não aparece no `git status` e a limpeza o apagava; projeto com submódulo não tem cópia limpa apagada sozinha (E900.179)
