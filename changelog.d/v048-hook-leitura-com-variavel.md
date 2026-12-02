### Corrigido
- Hook conformidade: a linha só de leitura com variável que a própria linha atribui (nome=valor, for), com cd literal, cache do gh no temporário, gh pr list, gh run list/view e git merge-base/rev-parse deixa de ser recusada; toda escrita com variável segue recusada, e sed -n com opção depois do script (-i, -e w) passa a ser recusado (v048 E14.1371).
