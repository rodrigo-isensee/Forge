### Corrigido
- `forge-fechar --promover`: o passo P6 só conta o check obrigatório da rodada do próprio PR de promoção e relê a base e o head dele antes do merge; o check verde de outra rodada do mesmo commit não promove mais a versão (v049 E1.4176).
- `forge-fechar`: no passo 6 e no P6, o check verde de outra rodada não tira mais da conta o check vermelho ou cancelado do próprio PR, e cada parada sobre a rodada diz o próximo passo; com o PR fechado, manda reabri-lo antes de repetir o comando (v049 E1.4221).
