### Corrigido
- O `forge-mutante` parado pelo SIGTERM ou pelo SIGHUP (o segundo plano que o fim do turno encerra) sai com `sem veredito · a rodada parou pelo sinal` e quantos mutantes ficaram prontos, apaga as cópias e fecha o log de prova com `rc=`; antes saía mudo, sem `rc=` no log, e o SIGHUP deixava a cópia em $TMPDIR (MUTANTE-SEM-VEREDITO-EM-CASOS-DE-BORDA, E1.1282).
