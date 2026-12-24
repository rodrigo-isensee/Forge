### Corrigido
- O hook que salva o trabalho ao parar o agente não abre mais repositório aninhado em nenhum passo. O que era salvo segue salvo, inclusive a troca de commit do aninhado. Quando nada é salvo e há aninhado no escopo, o hook grava uma linha no `salvar.log`, no lugar do erro que ia ao `erros.log` (v049 E1.3676, E1.3698).
