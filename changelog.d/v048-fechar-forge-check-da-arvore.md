### Corrigido
- forge-fechar: fora do modo de teste usa o forge-check ao lado do próprio script (a mesma árvore) quando ele existe e é executável, e o do PATH (o do plugin instalado, de outra versão) só sem ele; o log grava a linha `forge-check usado: <caminho>`. O modo de teste (FORGE_FECHAR_TESTE=1, FORGE_CHECK) não muda (v048 E14.105).
