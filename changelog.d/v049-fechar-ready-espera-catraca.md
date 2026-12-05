### Corrigido
- forge-fechar: depois do `gh pr ready`, o passo 6 espera a rodada nova da `catraca` do head ficar verde (no prazo do `--espera`) antes do merge; o merge deixa de falhar com "Required status check catraca is expected" e de pedir a 2.ª rodada (v049 E1.347).
