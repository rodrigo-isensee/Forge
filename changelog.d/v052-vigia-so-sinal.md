### Corrigido
- forge-vigiar-ci: os status de espera do espera.yml não contam como check nas leituras sem check; o PR aberto só com eles, cujo CI não nasceu, sai com erro e código 2 depois de 20 leituras, em vez de esperar para sempre; com um check do CI ao lado, segue sem teto (v052 E900.180)
