### Corrigido
- No clone que fica por marca no índice (assume-unchanged ou skip-worktree) ou por índice ilegível, a limpeza do forge-fechar manda conferir com git -C <pasta> ls-files -v, porque o git status não mostra a marca (v052 E900.250).
