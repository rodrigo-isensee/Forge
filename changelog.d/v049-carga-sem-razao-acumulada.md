### Corrigido
- O forge-mutante, o hook pesado e o teto de agentes deixam de ver a máquina parada como estrangulada: sem leitura anterior válida do cpu.stat, a carga compara dois instantes do nr_throttled no próprio processo, a 1 s um do outro, e não mais a razão nr_throttled/nr_periods acumulada desde o início do cgroup (DEFEITO-MUTANTE-CARGA-ACUMULADA).
