### Corrigido
- A recusa da promoção (`forge-fechar --promover`, de verdade e no ensaio) passa a dizer o passo P2 e o que corrigir na marca, no lugar do texto do fechamento de um item (v052 E900.1573)
- A cópia da marca só conta a pasta de ganchos dos arquivos de configuração que o git lê de fato: o do sistema, ignorado por `GIT_CONFIG_NOSYSTEM`, não tira mais o gancho de envio (v052 E900.1573)
- Com `--raiz-pedidos`, a busca dos pareceres citados passa a ler o pedido primeiro na pasta pedida, como o `forge-check pr` (v052 E900.1573)
