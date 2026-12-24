### Corrigido
- O `ls-remote` e o `fetch` do git que o `bin/forge-check` chama usam o ssh, a credencial e o proxy do usuário e do ambiente. O comando de ssh, o ajudante ou programa de senha, o apelido e o `uploadpack` definidos só na config da cópia deixam de valer neles; se o comando falhar, uma linha diz o nome da chave e como passá-la para a config do usuário (v052 E900.61).
