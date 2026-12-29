### Corrigido
- hook `conformidade`: perguntar qual é a pasta dos hooks com `git config core.hooksPath`, sem ação nem valor, deixa de ser recusado quando a linha inteira cabe numa lista curta de comandos que só leem; em qualquer outra linha, a decisão é a de antes (HOOK-CONFORMIDADE-FALSO-POSITIVO, v052 E900.646 e E900.677)
