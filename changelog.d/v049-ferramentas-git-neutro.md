### Corrigido
- O `forge-testes`, o `forge-mutante` e a leitura dos erros da fábrica leem o git pelo mesmo caminho protegido do `forge-check`. Submódulo de pasta não vazia, que eles deixam de abrir, vira aviso; a troca de commit dele continua contando como mudança (v049 E1.3700).
