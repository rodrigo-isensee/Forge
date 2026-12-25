### Corrigido
- forge-copia: o `limpar` e o `varrer` deixam a cópia que tem submódulo (gitlink) no índice, porque o `git status` do projeto não confere por inteiro o que há dentro dele; antes, só o `limpar` apagava essa cópia (o `varrer --seco` a anunciava como `sairia` e o `varrer --apagar` já a deixava); projeto com submódulo não tem cópia limpa apagada sozinha (E900.179)
