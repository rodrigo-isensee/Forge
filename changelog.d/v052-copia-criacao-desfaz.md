### Corrigido
- `forge-copia clone` e `worktree`: a criação parada no meio (SIGTERM, SIGHUP ou Ctrl-C), também no `--instalar`, não deixa mais a pasta, o registro da worktree nem a branch pela metade; sai só o que a chamada criou, e o destino que outra criação já ocupa é recusado (v052 E900.1029)
