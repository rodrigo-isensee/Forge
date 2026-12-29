### Corrigido
- forge-copia: o clone novo de um repositório com a pasta `.githooks` nasce com os hooks ligados, só na config da própria cópia, e a saída diz; sem a pasta, com `core.hooksPath` já dado pela config do usuário ou com a gravação falhando, a cópia segue e um aviso traz o comando. A cópia de revisão fica sem os hooks, que são código da branch revisada (v052 E900.678).
