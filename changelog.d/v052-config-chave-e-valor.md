### Corrigido
- hook `conformidade`: a leitura do `git config` segue a ordem do git: as opções vêm antes da chave, e toda palavra depois dela conta como valor; a opção que o hook não conhece conta como gravação, e a dica diz que `--worktree` vem antes da chave; as leituras seguem aceitas (v052 E900.685, E900.724)
