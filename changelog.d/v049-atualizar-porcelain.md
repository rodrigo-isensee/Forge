### Corrigido
- `forge atualizar` lista certo as mudanças não salvas com arquivo renomeado (o nome novo, não `velho -> novo`), com espaço ou aspas no nome (sem as aspas do `git status`) e com nome que não é UTF-8 (escapado, sem derrubar o comando); o arquivo novo entra mesmo com `status.showUntrackedFiles=no` na config, e `git status` com erro para sem mexer em vez de dar a árvore por limpa
