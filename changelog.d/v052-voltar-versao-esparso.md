### Corrigido
- `forge voltar-versao`: registra a volta mesmo quando o checkout esparso, ligado depois da atualização, deixa uma pasta de dentro do `.forge/` fora do cone; antes parava no `git add` (v052 E900.330).
- `forge voltar-versao`: registra só o conteúdo que o projeto tinha antes da atualização; o que difere dele, o arquivo marcado para o git não acompanhar e o ponto de retorno sem o commit de antes ficam fora do registro, no disco, e são citados na mensagem (v052 E900.373, E900.395).
