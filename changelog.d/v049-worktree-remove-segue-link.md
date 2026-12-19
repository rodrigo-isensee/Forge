### Corrigido
- forge-copia varrer --apagar: a worktree sai como o clone, por troca de nome e rmtree pelo descritor, e a pasta de administração dela depois, pelo descritor, conferida antes; nunca `git worktree remove` nem `prune`, que apagavam pelo caminho e seguiam uma subpasta trocada por link no meio da remoção (WORKTREE-REMOVE-SEGUE-LINK, v049 E1.2830, A13).
