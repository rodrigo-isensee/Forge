### Corrigido
- `forge-mutante --conferir` sem `--rev` lê a árvore de trabalho, não o HEAD: a correção da spec antes do commit deixa de reprovar em silêncio no `ConferirTodas`; árvore suja avisa no stderr, e `--rev HEAD` lê o commit (I-074).
