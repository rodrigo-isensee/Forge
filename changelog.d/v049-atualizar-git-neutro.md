### Corrigido
- `forge atualizar` e `forge-upgrade` conferem do mesmo jeito se há mudanças não salvas; submódulo com mudança continua aparecendo, e se o git não conseguir ler o estado eles param ou avisam em vez de dar a cópia por limpa (v049 E1.3677).
- `forge atualizar` com mudança dentro de um submódulo diz qual é a pasta e como resolver nela, sem sugerir salvar ou desfazer no projeto; depois da troca do plugin, só volta o arquivo de nome exato (v049 E1.3708).
- `forge-upgrade` conclui e grava a versão quando só o commit de um submódulo difere entre as branches, e avisa numa linha que essa diferença não entrou na branch nova (v049 E1.3737).
