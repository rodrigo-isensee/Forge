---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-vigiar-ci
commit: a27039a7ccf1430f180c2c14d4feeda271277298
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048, vigia do CI (O6 PR-2), 1ª rodada

E14.217 (tech-lead): [branch melhoria/v048-vigiar-ci] review do PR O6 PR-2 (vigia do CI), 1ª rodada no head a27039a7 (E14.217).

## Achados
- A1 (bloqueante) bin/forge-vigiar-ci:48 · Rollup vazio (PR recém-aberto ou push novo, checks ainda não registrados) dá fim=verde e 0 na hora: o uso anunciado é lançar logo após o envio. A skill esperar-estado (regra 3) já trata "no checks reported" como pendente. Sugestão: lista vazia = pendente, com teste.
- A2 (recomendado) bin/forge-vigiar-ci:21 · ESPERAM_PARECER não bate com o CI: "pareceres" não é status de nenhum workflow; em espera o job vira "bateria (espera parecer)" (verde) e o "bateria" exigido nem aparece no rollup; excluir "bateria" pendente dá verde antes do agregador concluir. Ver A1 do QA.
- A3 (recomendado) bin/forge-vigiar-ci:19 · "STALE" fica fora de QUEBRADO e de PENDENTE (vira verde); a catraca e o ci.yml tratam stale como não verde. Incluir em QUEBRADO.

## Sondas
- S1 · gh falso com {"state":"OPEN","statusCheckRollup":[]}; python3 -I bin/forge-vigiar-ci 123 --intervalo 0 · espera: continua esperando (pendente) · obtido: fim=verde, rc=0
- S2 · gh falso com rollup só de "cancela runs obsoletos do PR" COMPLETED/SUCCESS (o 1.º check a registrar no PR #991) · espera: continua esperando · obtido: fim=verde, rc=0

## Verificação
- Tamanho (H1): bin/forge-vigiar-ci com 76 linhas, um comportamento; dentro do teto.
- Testes do item: `python3 -m unittest tests.test_vigiar_ci`, 9 testes, OK.
- Mutantes: `bin/forge-mutante --processos 1` nas 3 specs, M1 a M18 morreram (M13 por erro, como declarado); `--cobertura --base 5e366f60` sem guarda descoberta.
- ci: run 46221229247 do a27039a7ccf1430f180c2c14d4feeda271277298 ainda em andamento na leitura (suíte e bateria pendentes); sem o verde, não aprovaria de qualquer forma.
- Perguntas do brief: a espera sem teto relê o `state` a cada volta e sai em MERGED (0) ou CLOSED (1), com teste (test_pr_fora_de_open_encerra); não prende em PR fechado. Agregadores fora da espera: os do conjunto ESPERAM_PARECER, só enquanto pendentes; os nomes não são os do CI (A2).

## Parecer
Reprovado por A1: a primeira leitura depois do envio pode vir sem checks e o vigia anuncia verde falso, que é justamente o aviso que ele existe para dar. Corrigir tratando o rollup vazio como pendente, com teste vermelho antes e mutante na nova guarda. A2 e A3 são recomendados (A2 coincide com o bloqueante do QA, que o autor corrige de qualquer forma). Reteste só do delta.
