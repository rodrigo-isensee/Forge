### Corrigido
- `forge-mutante` diz a verdade também com nome estranho de arquivo: a quebra de linha no nome não cria linha falsa na saída da `--conferir` nem da `--cobertura`; a spec de nome fora do UTF-8 na árvore de trabalho, que saía sem conferência, é recusada como no commit; e a spec com inteiro enorme é recusada com o nome dela (v052 E900.1080).
