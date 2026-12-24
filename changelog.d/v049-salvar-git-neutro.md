### Corrigido
- O hook que salva o trabalho ao parar o agente não abre mais repositório aninhado ao ler e gravar a cópia. O que era salvo segue salvo, inclusive a troca de commit do aninhado; mudança só no conteúdo dele, que nunca entrou no commit, deixa de gerar erro no `erros.log` (v049 E1.3676).
