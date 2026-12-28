### Corrigido
- `forge-fechar --dry-run`: o ensaio de uma branch confere o pedido antes do passo 1, como a rodada real, inclusive com `--raiz-pedidos`; o nome da branch ou o pedido que não existe sai com código 1, sem escrever nada, e a mensagem diz como repetir o comando. O texto do pedido e o nome da pasta não mudam a resposta (v049 E1.4242 e E1.4301).
