### Corrigido
- `forge atualizar`, `forge-upgrade` e a atualização da abertura aceitam o projeto limpo que tem filtro do git na própria config, também logo depois de criar a cópia ou trocar de branch, sem rodar o filtro na conferência; arquivo que só mudou de data segue recusado, e um `git status` antes resolve (v052 E900.276).
