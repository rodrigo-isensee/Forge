### Corrigido
- `forge-copia`, em todos os modos: parada por SIGTERM, SIGHUP ou Ctrl-C, a ferramenta encerra antes o comando que ela abriu e os processos do grupo dele, com um prazo único de 3 s, e apaga a espera de dependências pela metade; o git preso no `ls-remote` não segue mais vivo, e o processo de outro dono não recebe sinal (v052 E900.1030)
- `forge-copia clone` e `worktree`: a criação que se desfaz tira também as pastas de cima que criou, deixa o registro que outra worktree tomou com o mesmo nome e, com terminal, encerra o que o `post-checkout` abriu (v052 E900.1267)
