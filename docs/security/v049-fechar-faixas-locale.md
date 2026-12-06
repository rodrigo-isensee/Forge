---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-faixas-locale
commit: 6282aa10c39b647f9c3f7d43c7055a1b327b9b51
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (E1.655, PR 1268, número que chega à aritmética do bash no forge-fechar), 1.ª rodada

- ci: 6282aa10c39b647f9c3f7d43c7055a1b327b9b51 verde

## Gatilhos
Gatilhos: controle que analisa entrada (conferência de número antes da aritmética), git fora do sandbox (GIT-NEUTRO, `GIT_CONFIG_COUNT`), trava por PR em pasta gravável pelo agente.

## Achados
- A1 (recomendado) bin/forge-fechar:173 · não explorável: quem dá o ambiente já roda código pelo BASH_ENV. A guarda aceita zero à esquerda; :140 lê `010` em octal: o fsmonitor neutro vai à GIT_CONFIG_KEY_010, que o git ignora, e a herdada vale (S1); `08` aborta sem die. Usar ^(0|[123456789][0123456789]{0,2})$.
- A2 (recomendado) bin/forge-fechar:2187 · não explorável: quem grava a trava já escolhe o ep. pid e ep aceitam zero à esquerda; :2188 lê `0100` como 64 (trava parece velha) e `09` aborta sem parar_trava (S2). Exigir o 1.º dígito de 1 a 9 ou fazer a conta com 10#$ep.

## Sondas

## Detalhe dos achados
Lido: o diff 6282aa10 contra a base d7841adc (`bin/forge-fechar` :171-173, :300, :2187; os 3 testes novos e as specs de mutante) e, no script inteiro, toda conferência `[0-9]` e todo `$(( ))` e `[ -lt/-ge ]` com valor de fora.

O que a mudança faz, sem achado:
- Dígito de outra escrita: reproduzido no bash 5.3.9 desta máquina; com `LC_ALL=en_US.UTF-8`, `[0-9]` casa U+0663 e U+FF13, e com `C` ou `C.UTF-8` não. A lista explícita `[0123456789]` não depende da colação. As 3 conferências pedidas a usam.
- Sinal, espaço e número enorme: as âncoras `^...$` recusam `+30`, `-30`, ` 30` e `30 `, e os tetos de tamanho seguram o número enorme (faixa `${#v} -le dig`, `GIT_CONFIG_COUNT` {1,3}, pid {1,10}, ep {1,12}, todos longe do estouro de 64 bits; ep de 12 noves dá idade negativa, e os dois ramos da trava param).
- Expansão dentro de `$(( ))`: só chega à conta valor que passou pela conferência ancorada, ou seja, só dígitos ASCII, sem nome de variável, `[`, `$` nem crase. A faixa normaliza com `10#` (:301). A guarda do `GIT_CONFIG_COUNT` (:173) roda antes do primeiro git.
- Testes: os 5 testes novos, rodados um por vez no head, deram OK nos 5. Testam o comportamento em en_US.UTF-8 e C por `subTest`. A pré-condição do locale é o A1 do review (`docs/reviews/v049-fechar-faixas-locale.md`), que não repito aqui.

Conferências de número que ficam com `[0-9]`, sem gatilho: nenhuma tem entrada de quem ataca que chegue à aritmética.
- :2294 (`mtime_lock`, vindo do `stat`, entra na conta): fonte local, e o A2 do review já a cita.
- :2029 (`-ge` sob o forge-contador): o `[` não avalia expressão e erra fechado.
- :2332 (versão do gh, `-lt`).
- :408, :615, :695, :742 (número de execução, que vai como argumento ou só é impresso).
- :1488, :1837, :2379, :2389 (número do PR, que vai como argumento do gh).
- :1716 (`seg` vem do `date +%s`).

A1. Evidência: bin/forge-fechar:173 aceita `010` e `08`; :140 faz `n=$((n + 1))` sem `10#`, e a :139 grava a chave com o texto cru (`GIT_CONFIG_KEY_$n`).
- Sonda S1: `git_ambiente` extraído da :134-163 e rodado com `GIT_CONFIG_COUNT=010` e as chaves 0 a 9 herdadas (a 3 com `core.fsmonitor=MARCA`).
  - Espera: o git lê `core.fsmonitor` vazio, como com `GIT_CONFIG_COUNT=10`.
  - Obtido: `GIT_CONFIG_KEY_010=core.fsmonitor`, contador 11, e `git config --get core.fsmonitor` dá `MARCA`. Com `10`, sai vazio.
  - Com `08`: `value too great for base` e o script cai sem a mensagem do die.
  - O parecer `v048-fechar-git-neutro` dizia "`010` fecha em falha (o git recusa com 128)", o que só vale sem as chaves herdadas.
- Caminho de ataque: exige controlar o ambiente do forge-fechar. Quem o controla já roda código antes da :1 pelo `BASH_ENV`; conferi que um script `#!/usr/bin/env bash` o executa. Sem ganho, portanto não explorável; a guarda é defesa em profundidade.
- Severidade: baixa. Correção mínima: `^(0|[123456789][0123456789]{0,2})$` na :173, mais um mutante e um teste com `010` e com `08`. Esforço P. Dono: autor do PR (tech-lead).

A2. Evidência: bin/forge-fechar:2187 aceita pid e ep com zero à esquerda; a :2188 faz `idade=$((agora - ep))` sem `10#`.
- Sonda S2: em `LC_ALL=en_US.UTF-8` com `set -euo pipefail`, conferência da :2187 e conta da :2188, `agora=1000`.
  - `ep=09`: `value too great for base`, rc 1, sem `parar_trava`.
  - `ep=0100`: idade 936, ou seja, 64 em octal.
- Caminho de ataque: a trava fica em `~/.forge-contrib/run/fechar-trava`, gravável pelo agente no sandbox. Quem a grava, porém, já pode pôr `ep=1` (trava velha, apagada) ou lixo (para como ilegível). O zero à esquerda não dá nada além disso. Não explorável.
- Severidade: baixa (a parada sai sem a frase de destravar). Correção mínima: `^[123456789][0123456789]{0,9}$` e `^[123456789][0123456789]{0,11}$` na :2187, ou a conta com `$((agora - 10#$ep))`; mais um teste com `09` e `0100`. Esforço P. Dono: tech-lead.

A1 e A2 são do mesmo grupo de defeito do E1.646 (a conta quebra sem a mensagem), não são a regressão dele: viram cartão depois do merge. Os dois vêm de antes do PR (o `[0-9]{1,3}` da develop também aceitava zero à esquerda).

## Riscos aceitos e ferramentas
Sem risco aceito.
- Ferramentas: leitura estática, as sondas S1 e S2 (bash e git locais, numa pasta temporária) e os 5 testes novos, um por vez.
- Não rodei a suíte inteira nem mutação local, conforme o brief: valem o CI do 6282aa10 (runs 47585909582 e 47585909564, verdes) e o CI do head dc13bc19, que só soma os pareceres de review e de QA.
- O shellcheck não foi rodado; o CI o roda na bateria.
