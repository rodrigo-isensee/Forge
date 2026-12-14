### Corrigido
- forge-fechar --promover: o P3 não espera o prazo inteiro (--espera-ci) quando o commit da marca não tem execução de CI de push porque a develop andou depois dela; carência de 2 intervalos e segue como no cancelado (o CI do PR de promoção decide). A marca no topo da develop espera como antes (v049 E1.2222, I-264).
