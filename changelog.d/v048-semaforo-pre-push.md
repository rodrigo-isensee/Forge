### Adicionado
- .githooks/pre-push: fora do sandbox do Bash, a rodada pesada do envio pede a vez ao semáforo do hook `pesado` (carga e memória; espera com teto de 300 s e nunca falha) antes dos testes; no sandbox (pasta da máquina só leitura), sem teste a rodar ou só com parecer, não pede [afrouxa-regra: ADR 0003 item 1] (O7-SEMAFORO-PESADO PR4, E14.1315)
