### Alterado
- Hook conformidade: a linha crítica só de leitura (grep, cat, sed -n, git log/show/diff, gh pr checks/view/diff, echo) com `$?`, `$NOME` ou `${NOME}` deixa de ser recusada; escrita, atribuição, opção com variável e saída para arquivo seguem recusadas (v048 E14.511).
