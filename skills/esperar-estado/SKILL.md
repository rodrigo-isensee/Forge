---
name: esperar-estado
description: Espera pelo estado (o PR, com saída em MERGED ou CLOSED; o envio em segundo plano, na linha rc= do log), com teto de 170 s por chamada. Use ao esperar um PR ou um comando em segundo plano.
---

# Esperar pelo estado

Espere o PR, não os checks: um laço sobre eles (`gh pr checks --watch`) não termina.

## Regras
1. **Espere o estado do objeto, não o processo.** O PR fica `MERGED` ou `CLOSED`; o envio grava `rc=` no log.
2. **Uma chamada do Bash, em primeiro plano, de no máximo 170 s** (aos 180 s a ferramenta a manda ao segundo plano): 5 voltas de 30 s. Não use `timeout` com `sh -c`, nem `--watch`, nem `run_in_background` para esperar, salvo a regra 6. No teto, sai `fim=teto` com código 1 (os outros, 0): repita-a.
3. **PR:** a cada volta, leia o estado (`gh pr view <n> --json state --jq .state`); fora de `OPEN`, saia. Em `OPEN`, valem as linhas `pending` do `gh pr checks <n>`, não o código dele: falha com check pendente não encerra, e o que espera parecer ou rótulo não segura. PR recém-aberto, sem checks, é pendente (4 voltas seguidas: `fim=sem-ci`).
4. **Envio longo (ou comando de mais de 170 s) num subagente:** o segundo plano morre quando o turno acaba. Lance-o com o `run_in_background`, com log de caminho literal que termina na linha `rc=`, e espere-o no mesmo turno (abaixo), sem `pgrep -f` (`qa-testing/comandos.md`). **Nunca encerre o turno nem devolva o relatório com um processo em segundo plano pendente.**
5. **Trava `pesado` (R-TETO):** espere o sumiço de `.forge/run/pesado.json` ou o `desde` dele mais o teto da trava; nunca por `kill -0` no pid gravado (`envio-longo.md`).
6. **CI longo (uns 20 min) na sessão principal:** lance `forge-vigiar-ci 123` (`envio-longo.md`) com o `run_in_background` e siga com outro trabalho. No `fim=erro: nenhum check depois de 20 leituras`, o CI não nasceu: siga a linha `fim=sem-ci` e relance. O subagente não (regra 4): repete a chamada da regra 2.

## O laço do PR
Troque `123` pelo PR; rode no repositório:

```bash
n=123; fim=""; sem=0; for i in $(seq 1 5); do e=$(gh pr view "$n" --json state --jq .state 2>/dev/null) || { fim=erro; break; }; [ "$e" = OPEN ] || { fim="$e"; break; }; s=$(gh pr checks "$n" 2>&1 | awk -F'\t' '{print} $2=="pass"{o=1} NF>1&&$2!~/^(pass|pending|skipping)$/{f=o=1} $2=="pending"{if($1~/^bateria( \(pareceres\))?$|^bateria \((espera|suíte verde, falta) parecer\)$|\((espera|conferência verde, falta) rótulo\)$/)e=1;else p=1} END{exit(p||e&&!o?8:f||!o?1:e?3:0)}'); c=$?; case $s in *"no checks reported"*) c=8; sem=$((sem+1));; *) sem=0;; esac; [ "$sem" -lt 4 ] || { fim=sem-ci; break; }; [ "$c" -eq 8 ] || { fim="checks:$c"; break; }; sleep 30; done; echo "fim=${fim:-teto}"; [ -n "$fim" ]
```

## A saída do laço
| Saída | O que fazer |
|---|---|
| `fim=MERGED` | Integrado: limpeza e relatório; não espere check. |
| `fim=CLOSED` | Fechado: relate; não reabra sozinho. |
| `fim=checks:0` ou `3` | Testes verdes; no `3`, falta parecer ou rótulo: relate. |
| `fim=checks:1` | Erro, sem `pass`, check reprovado ou desconhecido: leia `gh pr checks <n>`. |
| `fim=sem-ci` | Sem rodada em 2 min: leia `gh pr view <n> --json mergeStateStatus`. `DIRTY` (conflito): traga a base e envie. Senão, `gh run list --branch <branch>`. |
| `fim=erro` | `gh` não leu o estado (rede, credencial, número): relate. |
| `fim=teto` | Repita até 20 vezes (50 min) e relate os pendentes. Se já há falha, leia o log e reenvie no fim. |

Cache do `gh` só de leitura: `XDG_CACHE_HOME=/tmp/claude-<uid>/s/<sessão>/scratchpad`, sem variável.

## O envio longo
Lance com o `run_in_background`; `<envio>` é o comando e `<log>`, o caminho absoluto de um log próprio (sem `$TMPDIR` nem `$?` sem aspas, que a `conformidade` recusa ao lado do envio):

`<envio> > <log> 2>&1; echo "rc=$?" >> <log>`

No mesmo turno, em primeiro plano, espere o log (caminho literal 3 vezes, `envio-longo.md`):

```bash
for i in $(seq 1 5); do grep -q '^rc=' <log> 2>/dev/null && break; sleep 30; done; echo "fim=$(grep -m 1 '^rc=' <log> 2>/dev/null || echo teto)"; test -f <log> && grep -q '^rc=' <log>
```

`fim=rc=0` é sucesso; outro `fim=rc=<n>`, leia o log e `--help` (3 do fechamento: sucesso com pendência). `fim=teto`: ainda roda; repita (regra 4). `bin/forge-fechar <pedido> --ref <branch> --espera <s>` longo: `envio-longo.md`.
