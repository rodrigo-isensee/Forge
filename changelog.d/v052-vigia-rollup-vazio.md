### Corrigido
- forge-vigiar-ci: PR aberto sem check nenhum por 20 leituras seguidas (cerca de 10 min no intervalo padrão) sai `fim=erro: nenhum check depois de 20 leituras` e 2, em vez de esperar para sempre; um check qualquer zera a conta, e check pendente ou exigido ausente seguem sem teto (v052 E900.143)
