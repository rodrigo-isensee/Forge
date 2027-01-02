### Corrigido
- o `forge-copia` parado por SIGTERM, SIGHUP ou Ctrl-C durante um comando com teto sempre encerra. Antes, se o sinal chegasse logo depois de a espera tomar a trava do processo filho, o filho morria e a ferramenta ficava presa, à espera da própria trava (v052 E900.1993)
- o comando com teto do `forge-copia` devolve o código certo também quando quem chama a ferramenta deixa o SIGCHLD ignorado, e não manda sinal a um número de processo já solto (v052 E900.2008)
