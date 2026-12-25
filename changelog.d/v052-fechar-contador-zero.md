### Corrigido
- o `forge-fechar` recusa o `GIT_CONFIG_COUNT` do ambiente com zero à esquerda, que o bash e o git leem como números diferentes, antes de rodar qualquer git; vazio, `0` e o número de até 3 dígitos seguem aceitos (v052 E900.110)
