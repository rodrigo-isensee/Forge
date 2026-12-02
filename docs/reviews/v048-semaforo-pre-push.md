---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-semaforo-pre-push
commit: 973c61e48f1bf4c61693382e790b4625d6bdb466
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048 (E14.1324), proposta em patch do semáforo da rodada pesada no pre-push

Escopo: só o delta de `docs/propostas/v048-semaforo-pre-push.patch` (alvo `.githooks/pre-push` sob trava; o dono aplica, decisão do dono 02/12, 1a). Patch aplicado numa cópia limpa da `develop` (Base-sha 268766ea) fora do repositório, por `git archive`, só para ler e rodar.

- ci: sem PR (proposta em patch; o CI roda no PR depois que o dono aplicar)
- testes do patch: `python3 -m unittest tests.test_pre_push_semaforo -v` na cópia: 6 testes, OK (2,2 s).
- mutantes declarados: `bin/forge-mutante tests/mutantes/v048-semaforo-pre-push.json` na cópia: M1 a M5 morreram (pre-push:641, 643, 645).

## Achados
- A1 (bloqueante) docs/propostas/v048-semaforo-pre-push.patch:13 · No sandbox do Bash (ADR 0009), onde roda o git push dos agentes, ~/.forge/maquina é só leitura: o pesado.py falha aberto, não pega vez e grava 1 OSError no erros.log por envio (S1). Restrinja o escopo declarado ao envio fora do sandbox e pule sem ruído, ou resolva a vez lá.
- A2 (recomendado) docs/propostas/v048-semaforo-pre-push.patch:15 · `python3 -s -E` diverge do `-I` que o hook usa no resto (comentário PREPUSH sobre bin/json.py); é preciso para o pesado.py importar _comum e _maquina, mas diga isso no comentário para o próximo leitor não trocar por `-I`.

## Sondas
- S1 · no sandbox do Bash, o evento do patch por stdin a `python3 -s -E hooks/pesado.py` · espera: vez gravada na fila da máquina · obtido: rc=0 e erros.log "pesado OSError: [Errno 30] Read-only file system: '/root/.forge/maquina/.trava'"

## Parecer
Reprovado por A1. O código (10 linhas) é pequeno, correto fora do sandbox e bem posicionado: depois da fila flock, antes de `inicio_s` (a espera não entra na duração), com `9>&-` para não herdar a trava e o curto e o nada fora. Mas o caso principal do Forge é o envio do agente, que roda no sandbox: lá o semáforo é inerte e só suja o erros.log, e o changelog promete que "a rodada pesada do envio pede a vez". Correção mínima: o comentário e o fragmento dizem o alcance real (envio fora do sandbox) e `semaforo_pesado` pula quando a pasta da máquina não é gravável, com um teste desse ramo; ou o autor propõe como a vez chega ao sandbox.

Tamanho: 10 linhas de código (H1, bem abaixo de 150); o teste com 128 linhas e 6 casos para 5 guardas está proporcional. Ele reusa o ambiente de `test_pre_push_parecer_curto`, roda o hook de verdade num repositório descartável e cobre o ramo de falha de cada guarda. O JSON dos mutantes (46 linhas) é o formato. Não peço corte.
