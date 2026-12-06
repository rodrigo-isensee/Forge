### Corrigido
- forge-mutante: sem a vez do semáforo, o teto de memória lê a folga real do cgroup (memory.max menos anon + kernel, sem o cache de arquivo) e a recusa diz qual limite passou, com o valor medido, a fonte e o mínimo (E1.543)
