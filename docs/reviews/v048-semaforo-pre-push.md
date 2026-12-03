---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-semaforo-pre-push
commit: f0f238ab9d9d55a35cd0fbfceb01a730c0a9741f
parecer: aprovado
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

## Revalidação da volta 1 (E14.1347, head fd3ebc14)
Delta lido: `forge-check parecer delta docs/reviews/v048-semaforo-pre-push.md` (973c61e4..fd3ebc14; no domínio, só `docs/propostas/v048-semaforo-pre-push.patch`). Patch aplicado de novo numa cópia limpa da `develop` (268766ea) fora do repositório, por `git archive`; o arquivo travado não foi escrito em cópia do repositório.

- ci: sem PR (proposta em patch; o CI roda no PR depois que o dono aplicar)
- shellcheck `.githooks/pre-push` com o patch: sem saída.
- testes do patch: `python3 -m unittest tests.test_pre_push_semaforo -v` na cópia: 9 testes, OK (15,5 s).
- mutantes: `bin/forge-mutante tests/mutantes/v048-semaforo-pre-push.json` na cópia: M1 a M8 morreram (M7 e M8 por erro do teste declarado sob o mutante).
- A1 resolvido: `semaforo_pesado` sai com `return 0` quando a pasta da máquina não é gravável, com teste (pai que é arquivo) e mutante M6; o comentário e o fragmento dizem o alcance (fora do sandbox). A S1 refeita no sandbox do Bash, com o `pesado.py` real: rc=0, sem `sem_pid` e nenhum erros.log criado em ~/.forge/maquina.
- A2 resolvido: o comentário explica o `-s -E` no lugar do `-I`.
- Teto de 300 s e `parar` que encerra o semáforo: corretos, com teste de comportamento cada (M7, M8). A vez segue com o hook: o `&` direto, sem subcasca, deixa o `getppid()` do pesado.py no pid do hook.

### Achados da volta 1
- A3 (recomendado) docs/propostas/v048-semaforo-pre-push.patch:37 · FORGE_SEMAFORO_ESPERA_S não numérico: `5s` dá erro de aritmética do bash, a linha aborta, o semáforo fica solto ao lado da suíte e sem `wait`; `abc` vira teto 0 com aviso falso de teto. Valide (`[[ $teto =~ ^[0-9]+$ ]] || teto=300`).

### Sondas da volta 1
- S2 · hook com o patch, FORGE_SEMAFORO_ESPERA_S=5s, envio dirigido · espera: teto padrão ou aviso claro · obtido: `pre-push: line 655: 5s: value too great for base`, rc 0, semáforo não esperado

Aprovado: os bloqueantes fecharam; o A3 vira cartão depois do merge (a variável só é posta à mão e o envio segue aberto). O código passou a cerca de 30 linhas, dentro do H1.

## Revalidação do patch aplicado pelo dono (E14.1378, head a8476ae5)
Delta lido: `forge-check parecer delta docs/reviews/v048-semaforo-pre-push.md` (desatualizado por `.githooks/pre-push`; o delta é o commit a8476ae5 do dono, 4 arquivos, 306 linhas).

- igual ao patch aprovado: `git apply --cached docs/propostas/v048-semaforo-pre-push.patch` sobre a árvore de a8476ae5~1 dá a árvore 71fe8d12, a mesma de a8476ae5; o patch não mudou desde fd3ebc14 (o head aprovado) e, entre fd3ebc14 e a8476ae5~1, só entrou `docs/security/v048-semaforo-pre-push.md`.
- ci: sem PR; a suíte inteira fica para o CI do PR, e este parecer não afirma CI verde.
- no head: `python3 -m unittest tests.test_pre_push_semaforo`: 9 testes, OK (14,0 s); `shellcheck .githooks/pre-push`: sem saída.
- A3 segue recomendado (cartão depois do merge), sem mudança.

Aprovado: o commit do dono é o patch aprovado, idêntico na árvore, e nada mais mudou.

## Revalidação do conserto do CI (E14.1405, head f0f238ab)
Delta lido: `forge-check parecer delta docs/reviews/v048-semaforo-pre-push.md` (a8476ae5..f0f238ab; no domínio, só `bin/forge-testes` e `tests/test_pre_push_semaforo.py`, 1 + 2 linhas). O `.githooks/pre-push` não mudou.

- ci: f0f238ab9d9d55a35cd0fbfceb01a730c0a9741f verde
- leitura do CI: `gh pr checks melhoria/v048-semaforo-pre-push`, rc=0, run 46909421529 no head; suítes 1/10 a 10/10, instalação e catraca verdes.
- `tests/test_pre_push_semaforo.py`: o `AMBIENTE` passa por `sem_manutencao` (`tests/ambiente_git.py`), o ponto único que já serve o `test_pre_push_parecer_curto`; a função junta as chaves sem perder as do chamador, então reaplicá-la é inócuo. Correto e sem duplicar mecanismo.
- `bin/forge-testes`: a linha nova do MAPA liga `hooks/pesado.py` a `RODAM_OS_HOOKS`, `test_pre_push_semaforo` e `test_pesado_fila`; `bin/forge-testes --listar hooks/pesado.py` lista os dois.
- no head: `python3 -m unittest test_pre_push_semaforo test_pesado_fila` (em `tests/`): 16 testes, OK (13,8 s).
- sem guarda nova nem mudada no delta: nenhum mutante a declarar. A3 segue recomendado, sem mudança.

Aprovado: o delta conserta o CI sem tocar o comportamento aprovado.
