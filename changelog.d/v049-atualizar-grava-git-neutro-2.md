### Corrigido
- forge-atualizar, forge-upgrade e atualização da abertura: gravar a migração, trocar de branch, buscar a develop e listar conflitos deixam os submódulos do projeto como estão (E1.3707)
- `forge voltar-versao` conclui quando a única pendência é um submódulo registrado que está em outro commit, e deixa a pasta dele como está; qualquer outra mudança não salva segue recusada, e se o git não conseguir ler o estado ele para sem mudar nada (E1.3935)
- `forge voltar-versao` avisa e sai com erro quando não consegue registrar os arquivos restaurados, e o ponto de retorno continua disponível (E1.3948)
- `forge voltar-versao` registra por nome só os arquivos que restaurou, e por isso conclui também em projeto que ignora a pasta `.forge` (E1.3953)
