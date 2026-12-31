### Corrigido
- `forge-check pr`: quando o git não lê o commit de um parecer conferido, a mensagem dá o comando que o busca pelo sha (`git fetch origin <sha>`), que traz também o commit de PR com a branch apagada; o veredito e o código de saída não mudam (v052 E900.1068).
