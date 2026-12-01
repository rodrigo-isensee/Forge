### Corrigido
- Objeto vazio no `.git` depois de desligamento ou reinício (GIT-OBJETOS-VAZIOS-APOS-REINICIO, E14.1072): o `forge doutor` avisa ao abrir a sessão e, no terminal do dono, fora do Claude, apaga só os objetos soltos de 0 byte depois de um "s" próprio; dentro do Claude não há conserto, e o hook `conformidade` segue barrando o agente, agora com a recusa apontando esse caminho.
