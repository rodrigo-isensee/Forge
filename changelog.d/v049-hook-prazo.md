### Corrigido
- Hooks: o prazo de 3 s da decisão cresce com a carga de 1 min por núcleo (até 7,5 s, abaixo do timeout de 10 s com folga), e o prazo vencido segue recusando; sob carga alta o hook deixa de recusar chamada legítima por tempo (HOOK-PRAZO-SOB-CARGA, v049 E1.195).
