### Corrigido
- forge-fechar: antes do passo 1 e do P2 do --promover, busca no origin os refs/pull/<n>/head cujo sha é o `commit:` de um parecer do pedido (o release-<versão> aponta o head pré-squash do PR da marca) ou um `parecer conferido` do histórico, que o fetch comum não traz; falha só avisa e segue pelo sha40 (v048 E14.1080).
