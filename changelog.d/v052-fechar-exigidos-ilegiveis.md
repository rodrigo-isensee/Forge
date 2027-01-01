### Corrigido
- O `forge-fechar` deixa de seguir calado quando não lê os checks que a branch de destino exige: falha de rede, limite de uso ou resposta ilegível para com a causa, e falta de permissão segue com aviso, no fechamento e na promoção (v052 E900.1604)
- A parada do `forge-fechar` por trava trocada diz quando o PR já saiu do rascunho, e a ajuda diz quando o código 6 depende de `--esperar-rotulo` (v052 E900.1604)
