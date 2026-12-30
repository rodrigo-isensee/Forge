### Corrigido
- O hook `agentes` não aceita mais como "já criada" a cópia que lê objetos do git de outra pasta (`.git/objects` por link, link dentro dele ou `info/alternates` para fora da base da ferramenta): a recusa diz a causa e manda criar outra com `forge-copia clone`. O clone comum, a worktree e a cópia que usa a base de objetos do `forge-copia` seguem aceitos (v052 E900.981).
