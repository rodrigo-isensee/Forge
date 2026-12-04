### Adicionado
- Hook medir-maquina: a cada chamada de ferramenta, no máximo a cada 5 min, anota hora, memória do cgroup e carga em ~/.forge-contrib/medidas-maquina.tsv (teto de 128 KiB, sem processo em segundo plano); `medir-maquina.py --quedas` lista as lacunas acima de 10 min (v048 E14.1484).
