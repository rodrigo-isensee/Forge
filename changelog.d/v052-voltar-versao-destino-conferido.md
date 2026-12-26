### Corrigido
- `forge voltar-versao` confere cada destino antes de copiar e só grava dentro da pasta `.forge/` do projeto; fora dela, ou onde há uma pasta no lugar do arquivo, recusa, diz os caminhos e o que fazer. Na recusa depois de criar a branch da volta, ela é apagada e você fica na branch ou no commit de antes.
