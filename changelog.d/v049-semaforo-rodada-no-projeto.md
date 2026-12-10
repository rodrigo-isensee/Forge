### Corrigido
- O semáforo do hook pesado vale também num projeto: a rodada pesada do forge-mutante e do forge-testes, que pede a vez com --rodada, pega a vez quando o hook roda na pasta do projeto, e o PreToolUse comum do projeto continua filtrado pelos pesados da config (E1.1286, PR-1 de SEMAFORO-FORA-DO-CLONE-DO-FORGE).
