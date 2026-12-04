### Corrigido
- Hook agentes: a reserva de agente gravada noutro namespace de PID (container recriado) sai quando a última vida do namespace dono passa de meia hora, sem esperar o prazo de ~1h30; no sandbox do Bash e com vida recente, fica (I-241).
