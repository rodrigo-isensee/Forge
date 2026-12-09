### Adicionado
- scripts/abrir-pedido-release.py: abre o pedido release-X.Y.Z.md na pasta de pedidos com o corte do pedido da release anterior (Depende de: do maior release-*.md ou de --depende-de); nunca sobrescreve (sai 1), recusa versão fora da forma X.Y.Z, pasta inexistente ou simbólica e falta de origem (sai 2); não commita nem envia (RELEASE-ABRE-PEDIDO-PELA-FERRAMENTA, fatia 1).
