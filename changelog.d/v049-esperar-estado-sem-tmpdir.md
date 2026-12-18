### Corrigido
- skill esperar-estado: o cache do gh (XDG_CACHE_HOME) vai num caminho literal sob /tmp, como o scratchpad da sessão, no lugar de ${TMPDIR:-/tmp}, que a conformidade recusa ao lado de gh pr create (18 recusas falsas em 17/12); o hook não muda (v049 E1.2684)
