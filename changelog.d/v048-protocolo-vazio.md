### Corrigido
- Hook `conformidade`: o `cat-file` da lista fechada roda com `GIT_NO_LAZY_FETCH=1`, sem busca preguiçosa, e não lança transporte nenhum da config da cópia. A lista `GIT_ALLOW_PROTOCOL` não fechava: `none` liberava o transporte `none` e o vazio libera o de nome vazio, e o `alias.remote-<nome>` da cópia roda sem nada no PATH (A6 da segurança no #944, A1 no #995).
