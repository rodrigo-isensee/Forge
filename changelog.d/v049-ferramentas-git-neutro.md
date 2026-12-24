### Corrigido
- O `forge-testes`, o `forge-mutante` e a leitura dos erros da fábrica leem o git pelo mesmo caminho protegido do `forge-check`. Submódulo de pasta não vazia, que eles deixam de abrir, vira aviso; a troca de commit dele continua contando como mudança (v049 E1.3700). A busca da base, no `forge-testes` e no `forge-check pronto`, segue o mesmo caminho e traz só a base (v049 E1.3733).
