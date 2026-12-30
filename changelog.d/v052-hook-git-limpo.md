### Corrigido
- hook de parecer: na promoção, o hook lê o remoto pelo mesmo git das outras ferramentas, com a rede e a credencial do usuário; o origin fora do endereço esperado, conferido como a leitura do remoto o usa, é recusado com o arquivo, a causa e a correção; a leitura que falha por falta de credencial ou por prazo vencido diz qual das duas foi (v052 E900.954)
- endereço do `origin` no hook de parecer e no `forge-check parecer publicar`: só vale a forma https ou ssh que o git lê do mesmo jeito (v052 E900.954)
