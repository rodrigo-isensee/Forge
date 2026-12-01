### Corrigido
- O índice das regras (`docs/regras/README.md`, R-WIP) dizia que as tarefas pesadas rodam uma por vez; agora segue o `R-TETO` em vigor: rodam pela carga e memória da máquina (o `pesado` espera a vez e nunca falha). A invariante protegida em `tests/config.json` acompanha o texto (v048 E14.1082).
