### Corrigido
- forge-fechar: o merge do passo 6 espera o mergeStateStatus CLEAN do head conferido (BLOCKED e UNKNOWN esperam até o --espera; outro estado, head diferente ou leitura que falha param sem merge), e a releitura do PR e da base vem depois dessa espera (v049 E1.478)
