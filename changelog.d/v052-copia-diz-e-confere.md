### Corrigido
- `forge-copia varrer --enviadas`: a ajuda diz que o critério entra no lugar do fim do item, e não que soma a ele (v052 E900.957)
- `forge-copia clone` e `worktree` com `--papel`: o nome de cópia que o hook do Forge recusaria na primeira escrita ganha um aviso já na criação, com um nome que serve (v052 E900.957)
- `forge-copia`: a conferência da base de objetos usa também o topo do repositório de onde a ferramenta roda e vale para tudo o que há dentro da base; na dúvida, segue sem ela (v052 E900.957)
- `forge-copia deps --selar`: o tempo em que a espera ainda estava em escrita não conta no prazo da que ficou completa, que não sai mais no primeiro erro passageiro (v052 E900.957)
