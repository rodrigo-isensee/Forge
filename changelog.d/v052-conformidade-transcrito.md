### Corrigido
- O hook `conformidade` aplica as regras de `~/.claude/` também à pasta que `CLAUDE_CONFIG_DIR` aponta (Write, Edit, Bash e git), e a do `~/.claude.json` ao arquivo de mesmo nome dentro dela; a pasta de sempre continua protegida com qualquer valor da variável (v052 E900.1419).
