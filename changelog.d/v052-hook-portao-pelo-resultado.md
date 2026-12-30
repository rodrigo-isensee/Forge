### Corrigido
- o hook `conformidade` confere a linha `brief selado` ou `entrega conferida` nova no pedido também pelo resultado da edição, com a leitura do que o Edit grava; editar outra linha do pedido segue livre (v052 E900.1079).
- o hook `conformidade` confere as linhas protegidas do pedido também com a leitura da edição de texto novo vazio, que leva junto a quebra de linha seguinte; apagar trecho longe delas segue livre, e uma lista longa de edições custa menos (v052 E900.1075).
- o hook `conformidade` confere a decisão do dono no pedido também com a leitura da edição de texto novo vazio, a mesma da linha protegida; apagar trecho sem formar decisão segue livre (v052 E900.1076).
