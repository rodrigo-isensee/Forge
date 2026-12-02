### Corrigido
- `preparar-estacao.sh --container` cria antes todo caminho que o isolamento do Bash esconde (a lista de leitura negada dos settings; pasta 0700, arquivo 0600, atalho nunca para o nada, atalho para fora do home não é seguido) e termina provando um comando dentro do isolamento; `jarvis` e `jarvis-forge` fazem a mesma prova na abertura e param com o comando de conserto (v048 E14.1373)
