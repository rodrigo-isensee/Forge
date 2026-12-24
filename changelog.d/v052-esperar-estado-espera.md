### Corrigido
- esperar-estado: o laço do PR decide pelas linhas pendentes do `gh pr checks`, não pelo código de saída. Com uma falha e checks ainda pendentes, segue esperando; quando só falta o parecer ou o rótulo, sai com `fim=checks:3`; e a espera tem prazo (20 repetições, 50 min) (v052 E900.16)
