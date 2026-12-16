### Corrigido
- o `brief selar` calcula Base-sha e Revisar-sha no repositório declarado na linha `Repositório:` do cabeçalho (gravada pelo `brief gerar --codigo-em`), validado como o `--codigo-em`; sem a linha, nada muda (issue 1524); a cópia do corpo (`git -C <repo> worktree add`) sem a linha ou noutro repositório reprova, e o Revisar-sha regravado leva junto o sha e a branch do parecer da cópia
