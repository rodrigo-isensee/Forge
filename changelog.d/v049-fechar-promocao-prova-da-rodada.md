### Corrigido
- `forge-fechar --promover`: o passo P6 só conta o check obrigatório da rodada do próprio PR de promoção e relê a base e o head dele antes do merge; o check verde de outra rodada do mesmo commit não promove mais a versão (v049 E1.4176).
