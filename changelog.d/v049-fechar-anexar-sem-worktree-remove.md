### Corrigido
- forge-fechar --corte: a marca é gravada e anexada numa cópia sem worktree ligada (repositório novo na pasta temporária, objetos por alternates), limpa pelo rm da pasta; sai o git worktree remove, que falhava no sandbox (o .git/worktrees é protegido) e deixava sobra (v049 E1.3107).
