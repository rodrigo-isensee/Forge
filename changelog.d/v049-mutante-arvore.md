### Corrigido
- `forge-mutante --conferir` sem `--rev` lê a árvore de trabalho, não o HEAD: a correção da spec antes do commit deixa de reprovar em silêncio no `ConferirTodas`; árvore suja avisa no stderr, e `--rev HEAD` lê o commit (I-074).
- `forge-abrir-pr` confere as specs de mutante do commit do PR (`--rev HEAD`), não da árvore de trabalho: spec quebrada no commit e corrigida ou apagada só no disco segue barrando o PR.
