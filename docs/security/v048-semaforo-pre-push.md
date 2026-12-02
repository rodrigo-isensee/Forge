---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-semaforo-pre-push
commit: 973c61e48f1bf4c61693382e790b4625d6bdb466
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 (E14.1326, proposta em patch do semáforo da rodada pesada no envio local)

- ci: sem PR (proposta em patch; o CI roda no PR depois que o dono aplicar)

Lido: `docs/propostas/v048-semaforo-pre-push.patch` no 973c61e4 (função `semaforo_pesado` e a chamada no `.githooks/pre-push`, o teste `tests/test_pre_push_semaforo.py`, os mutantes e o fragmento de changelog), mais o que o evento sintético alcança: `hooks/pesado.py` (`principal`, `esperar_a_vez`, `mesma_sessao`, `pid_da_sessao`), `hooks/_comum.py` (`executar`, `Hook.trava`, `Hook.run`), `hooks/_maquina.py`, os leitores do `pesado.json` (`hooks/agentes.py:532`, `bin/forge_sempre_atual.py:76`) e o `.claude/settings.json` (sandbox). O patch foi aplicado com `git apply` numa extração da develop (Base-sha 268766ea) em pasta temporária fora do repositório; nenhuma cópia do repositório recebeu o arquivo travado.

## Gatilhos
Gatilhos: controle do Forge (`.githooks/pre-push`, hook `pesado`, R-TETO, R-VERIFY).

## Achados
- A1 (recomendado) docs/propostas/v048-semaforo-pre-push.patch:15 · A espera do semáforo não tem teto no envio: as flocks de `Hook.trava` e `_maquina.trava` não têm prazo e o bash adia o trap TERM até o filho sair, então o `kill <pid>` que o hook anuncia só para depois (S1: 6,8 s após o TERM). Pôr `timeout` e esperar em segundo plano.
- A2 (recomendado) docs/propostas/v048-semaforo-pre-push.patch:17 · não explorável: no sandbox do Forge o semáforo fica inerte (escrita negada em `~/.forge/maquina`; OSError, sai 0) e, fora dele, o `--suite` da própria sessão espera a vez dela (S3); não reabrir o denyWrite para fazê-lo valer.

## Sondas

## Detalhe dos achados
O foco do brief, conferido:

1. **Ausente, link simbólico ou com erro não barra nem pula.** O `.githooks/pre-push` não usa `set -e` e o código de saída do `semaforo_pesado` é descartado; a guarda `[ -f ] && [ ! -L ] || return 0` só decide se chama. O teste novo cobre ausente, link e saída 3 (6 testes OK) e o `forge-mutante` matou M1 a M5. Sonda S2 (teste vermelho com semáforo que sai 0 e que sai 3): `rc=1` e "testes do Forge falharam" nos dois, então o semáforo não pula a checagem. `hooks/pesado.py` diretório não passa no `-f`. `PWD` com caractere de controle gera JSON inválido, que o `executar` registra e libera (sai 0). Nada que o semáforo grava toca a árvore de trabalho fora de `.forge/run/` (ignorado pelo `.gitignore` que o `Hook.run` cria), então a prova (`anotar`) não muda; a trava 9 é fechada para o filho (`9>&-`).
2. **O evento sintético não contorna outra trava.** É só `PreToolUse`: a vez só se solta no Post (`solta`), que o envio nunca manda, e a de outra sessão viva só é regravada quando `ocupada` é falso (dono morto, vencida ou mesma sessão e mesmo agente). A saída (o `systemMessage`) vai para o stderr e nunca chega a um runtime como decisão; o `pesado` nunca recusa. Os outros leitores do `pesado.json` só apertam com a vez viva (`agentes.pesado_livre` segura o registro de escrita; `forge_sempre_atual` adia a troca de versão). O `tool_input.command` é literal e o `cwd` é o `PWD` escapado (barra e aspas), sem campo injetável. Código do `hooks/pesado.py` da árvore enviada roda com a mesma confiança da suíte, que já roda dali: nenhuma fronteira nova. No sandbox do Bash, `.forge/`, `.git/forge/run` e `~/.forge/maquina` são negados (`.claude/settings.json`), então o envio de agente não consegue gravar vez nenhuma (S4: `OSError: [Errno 30] Read-only file system: '/root/.forge/maquina/.trava'` no `erros.log`, rc 0).

A1. Evidência: `.githooks/pre-push:643` depois do patch (o pipe para `python3 hooks/pesado.py` em primeiro plano). O `pesado` espera até `ESPERA_S` (240 s) no laço e bloqueia sem prazo nas flocks de `Hook.trava` (`hooks/_comum.py:2745`) e `_maquina.trava` (`hooks/_maquina.py:50`); no Claude Code o `timeout` do hooks.json corta isso, no envio nada corta. O trap `parar` está armado, mas o bash só o roda quando o filho em primeiro plano sai. Caminho: sem atacante; um hook preso na flock da máquina deixa o envio parado segurando a trava da suíte, e o `kill` anunciado não age. Severidade baixa. Correção mínima: `... | timeout -k 5 300 python3 -s -E hooks/pesado.py 9>&- >&2 &` seguido de `semaforo_pid=$!; wait "$semaforo_pid" || true`, com o `parar` matando também `semaforo_pid`; um teste com semáforo que dorme e TERM no meio. Esforço P. Dono: o dono do `.githooks/pre-push` (arquivo travado, quem aplica o patch).

A2. Evidência: S4 (sandbox, pasta real da máquina) e S3 (fora do sandbox, `FORGE_PESADO_ESPERA_S=6`: o PreToolUse real do `.githooks/pre-push --suite` grava a vez com o pid da sessão; o envio, pela casca do Bash, tem outro `pid_da_sessao` e espera os 6 s inteiros, "segue sem a vez", com a vez `toolu_real` intacta). Não é contorno: fechado nos dois casos. Fica como informação ao dono: a mitigação de R-TETO pelo envio só vale no terminal do dono (o pid da vez é o do `git`, que sai no fim do envio); para valer nos agentes, a correção não pode abrir a escrita do estado de controle ao Bash do sandbox, que deixaria qualquer comando forjar ou apagar vezes. Severidade informativa. Dono: o autor da proposta.

Rodado aqui: `python3 -m unittest tests.test_pre_push_semaforo -v` (6 OK) e `forge-mutante tests/mutantes/v048-semaforo-pre-push.json` (M1 a M5 morreram), na extração com o patch aplicado; sondas S1 a S4 com o hook real em repositórios descartáveis em pasta temporária. A suíte inteira fica para o CI do PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do patch e do código alcançado, o teste novo, o `forge-mutante` e sondas locais; o delta não traz credencial, dependência nem workflow.
