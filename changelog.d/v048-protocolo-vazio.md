### Corrigido
- Hook `conformidade`: o `GIT_ALLOW_PROTOCOL` do `cat-file` da lista fechada passa de `none` para valor vazio; `none` liberava um transporte chamado `none` (`remote.<nome>.vcs=none`), o vazio não libera nenhum (A6 da segurança, #944).
