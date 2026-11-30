### Alterado
- forge-check entrega: a prova de mutação tem de trazer a linha `forge-mutante: pedido= rev=` da spec do diff e do head entregue, e a de pronto tem de mostrar testes rodados (não aceita suíte que não rodou); um log de outro pedido com `head=` colado não passa mais (v048 E14.728)
- forge-check entrega: na volta (`--desde`), as specs de mutante cobradas são as da branch inteira, não só as do delta; cada spec da branch tem de aparecer no log da mutação pelo `spec=<sha256>` do blob no head, e a rodada parcial (`só os ids:`) não vale como prova (v048 E14.773)
