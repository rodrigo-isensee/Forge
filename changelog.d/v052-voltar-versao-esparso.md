### Corrigido
- `forge voltar-versao`: registra a volta mesmo quando o checkout esparso, ligado depois da atualização, deixa uma pasta de dentro do `.forge/` fora do cone; antes parava no `git add` (v052 E900.330).
- `forge voltar-versao`: registra só o conteúdo que o git já tinha; o arquivo marcado para o git não olhar, ou cujo conteúdo guardado no ponto de retorno nunca esteve nele, fica fora do registro e é citado na mensagem (v052 E900.373).
