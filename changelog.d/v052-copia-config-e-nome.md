### Corrigido
- `forge-copia varrer --apagar`: o `extensions.worktreeConfig` do repositório principal vale como o git o lê (`yes`, `on` e `1` também), e o valor que o git não entende faz a worktree ficar (v052 E900.919)
- `forge-copia limpar` e `varrer`: o caminho da cópia no motivo sai com a quebra de linha e o caractere de controle escapados, e o nome de uma pasta não forja mais uma linha `sairia` (v052 E900.919)
