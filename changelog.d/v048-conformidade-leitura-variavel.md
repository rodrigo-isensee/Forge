### Alterado
- Hook conformidade: a linha crítica só de leitura (grep, cat, sed -n, git log/show/diff, gh pr checks/view/diff, echo) com `$?` ou com `$TMPDIR`/`${TMPDIR}` no início da palavra deixa de ser recusada; outros nomes (`$_`, `$IFS`, posicionais, nome solto), `<`, heredoc, escrita, atribuição, opção com variável e saída para arquivo seguem recusados (v048 E14.511, E14.581).
