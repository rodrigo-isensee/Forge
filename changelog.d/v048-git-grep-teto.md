### Corrigido
- forge-check pr contra a main não esgota mais os 5 s do git em versoes_que_citam: cada árvore e cada blob distinto das pastas de parecer se leem uma vez e o git grep recebe só os caminhos que citam o veredito e a branch (a mesma saída); a mensagem de tempo esgotado mostra o subcomando do git (E14.1473)
