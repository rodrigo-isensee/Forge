### Corrigido
- forge-fechar: no passo 6, o `gh pr ready` que falha faz o script reler o PR uma vez (isDraft, state, mergedBy); se ele já está pronto segue para o merge, se já consta MERGED segue sem novo merge e registra quem mesclou, e só para se a releitura confirmar o erro (v048 E14.237).
