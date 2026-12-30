### Corrigido
- `forge-copia`: parada no meio (SIGTERM, terminal fechado ou Ctrl-C), a ferramenta encerra também os processos que ela abriu, e só eles; antes, um `git ls-remote` preso na rede seguia vivo (v052 E900.980)
- `forge-copia limpar --seco` e `varrer --seco`: o ensaio não grava mais na cópia os objetos do PR mesclado; o veredito segue o da rodada real (v052 E900.980)
