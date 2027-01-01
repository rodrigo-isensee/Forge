### Corrigido
- as guardas da trava e da máscara de segredo do `forge-fechar` têm teste que cai sem elas e quando a máscara cobre só parte do valor, e o teste que depende do locale reprova no CI, em vez de ficar verde sem provar, quando o locale falta, com o que fazer na mensagem (v052 E900.1591, E900.1611)
