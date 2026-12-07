### Corrigido
- forge-check entrega recusa como prova de mutação todo log da rodada dirigida pelo --base (linha `base= mb=`): ela deixa mutante `fora do diff:` (sonda S2 do PR 1277) e corta os testes do mutante (sonda S3 do PR 1288); a prova é a spec inteira (v049 E1.781)
