### Corrigido
- Teste do prazo do P3 sem execução (`test_fechar_p3_sem_execucao`) deixa de cair no CI: o prazo vai a 6 s e o limite a 5 s, que desconta a resolução de 1 s do `$SECONDS` do `forge-fechar` e ainda reprova a carência de 2 s (v049 E1.2285).
