### Corrigido
- `forge atualizar` e a abertura pelo atalho: a busca da develop do projeto usa o ssh, a credencial e o proxy do usuário, nunca os que a config da cópia define; a develop é pedida pelo nome inteiro, e a cópia que troca o endereço do remoto (`url.<endereço>.insteadOf`) é recusada com o que fazer; quem tinha a chave só na cópia a grava com `git config --global` (v052 E900.991)
