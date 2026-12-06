### Corrigido
- bin/forge-fechar com --esperar-rotulo e o P6 do --promover não ficam presos na espera do rótulo do dono: com a catraca parada no rótulo, saem na hora com a linha `esperando rótulo <head>` e o código 6, sem mesclar, e o mesmo comando retoma depois do rótulo (v049 E1.669, FECHAR-ESPERA-ROTULO-SEM-PARADA-E-RC3-FALSO).
