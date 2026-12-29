### Adicionado
- bin/forge-testes: a rodada local como root (uid 0) avisa uma vez, no stderr, que falha de permissão de arquivo não aparece ali e que o CI roda sem root; no CI, com outro uid e no --listar nada é escrito, e o plano e o código de saída não mudam (SIMPLIFICA-CI, v052 E900.586)
