### Corrigido
- forge-fechar: na limpeza sem merge, o clone que fica por marca no índice (assume-unchanged ou skip-worktree) sai como pendência com o status e também com a conferência `ls-files -v` da pasta, porque o `git status` não mostra a marca; o status sugerido passa a levar `--ignored`, para mostrar o arquivo ignorado que segura a cópia (v052 E900.489, E900.504)
