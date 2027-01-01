### Corrigido
- O `forge-fechar` deixa de seguir calado quando não lê os checks que a branch de destino exige: falha de rede, limite de uso, resposta ilegível, lista de regras com 100 ou mais, ou ruleset sem permissão de leitura para com a causa, o estado do PR e o próximo passo. Só a proteção clássica sem permissão segue, com aviso. Vale no fechamento e na promoção (v052 E900.1604, E900.1625)
- A parada do `forge-fechar` por trava trocada diz quando o PR já saiu do rascunho, e a ajuda diz quando o código 6 depende de `--esperar-rotulo` (v052 E900.1604)
