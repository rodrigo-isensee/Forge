### Corrigido
- forge-testes --afetados: o plano reduzido (acima de 1.000 testes) leva o test_ambiente_git quando o diff toca arquivo de bin/, hooks/ ou scripts/ que roda git, sem tirar vaga da regra do mapa (FORGE-TESTES-AFETADOS-DEIXA-DE-FORA-TESTE-BARATO, v049 E1.983)
