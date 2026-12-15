---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-pareceres-recalcula
commit: 28d1f8e3d34600f620e6297ec65b69969f367485
parecer: reprovado
revisor: forge:devops-engineer
data: 2026-12-15
---
# Parecer de devops: v049, E1.2271 (PR 1501: pareceres.yml reexecuta o job de pareceres no evento status)

Gatilho: toda mudança em `.github/` (`R-REVIEW`); workflow novo com `actions: write`. Escopo: diff `develop...28d1f8e3` (`.github/workflows/pareceres.yml`, `tests/test_pareceres_recalcula.py`, spec de mutantes, fragmento do changelog), lido junto o job `pareceres` de `ci.yml:641-772`. O head remoto `d87447b3` só soma o parecer de segurança.

- ci: 28d1f8e3d34600f620e6297ec65b69969f367485 verde

## Achados
- A1 (bloqueante) .github/workflows/pareceres.yml:51 · o run é buscado por `head_sha` do status, mas o parecer vai no commit revisado (ancestral) e o head do PR já andou com o parecer de outro portão: acha o run velho, não o do head. O recálculo falha no fluxo paralelo normal (Z10).
- A2 (recomendado) .github/workflows/pareceres.yml:54 · parecer que chega com o rerun em andamento sai verde sem nada fazer e se perde, se publicado após a leitura do job: o próprio rerun do parecer anterior cria essa janela. Ao menos `::warning::` com o rerun à mão; a espera segue vedada.
- A3 (recomendado) .github/workflows/pareceres.yml:17 · comentário errado: com `cancel-in-progress: false` o Actions mantém 1 em curso e 1 pendente, e o pendente é cancelado por um mais novo. Inofensivo (o último basta), mas o texto e `test_so_repositorio...` pedem "um em curso, o último pendente".
- A4 (recomendado) tests/test_pareceres_recalcula.py:20 · o `gh` falso ignora o `--jq`: a guarda de fork (`pareceres.yml:52`) e o `FILTRO_JOB` (`pareceres.yml:43`) não rodam em teste algum (A1 e A2 da segurança). Testar com `jq` real sobre JSON de run e de jobs.
- A5 (recomendado) .github/workflows/pareceres.yml:28 · `github.event.repository.full_name == github.repository` vale sempre no evento `status` (sempre do próprio repositório); a defesa real é a guarda do `head_repository` na linha 52. Tirar ou reescrever o comentário.
- A6 (recomendado) scripts/preparar-estacao.sh:1 · `actionlint` e `zizmor` ausentes nesta estação (só `shellcheck`): o workflow novo, com `actions: write`, não foi lido por eles aqui. Ferramenta ausente é achado; quem instala é o script.

## Detalhes
**Fluxo no evento `status` (A1).** O evento roda o arquivo da `main`, com `github.event.sha` igual ao commit que recebeu o status. O `forge-check parecer publicar` grava o status no `Revisar-sha`, que pode ser ancestral do head (ADR 0019). Prova no PR 1501: `parecer-seguranca` está em `28d1f8e3`, o head é `d87447b3`, e a API devolve runs distintos para cada um (`gh api repos/<repo>/actions/workflows/ci.yml/runs -f head_sha=<sha> -f event=pull_request`):
- `28d1f8e3` -> run 49449095479 (velho, completo);
- `d87447b3` -> run 49451062390, o que decide o merge (`bateria (suíte verde, falta parecer)` e `bateria (espera parecer)` pendente).
Um status de parecer em `28d1f8e3` reexecutaria o job do run velho, e o `bateria (pareceres)` do head ficaria parado em espera, que é o que o fluxo veio resolver (#1438). O job do `ci.yml` já lê os statuses de todos os commits do PR (`ci.yml:715-720`), então basta reexecutar o run do head atual. Correção mínima: da `sha` do status, resolver os PR abertos (`repos/$REPO/commits/$SHA/pulls`, mantendo o de base `develop` e o `head.repo` do próprio repositório) e buscar o run por `pull.head.sha`; sem PR aberto, sair sem fazer nada. Teste com o par ancestral/head.

**Fila por head.** O grupo `pareceres-<sha>` serializa só os passos curtos do próprio workflow; o `rerun` volta na hora, então a fila não ordena a releitura do job (A2). Vários pareceres em seguida: o primeiro reexecuta, os que chegam durante a releitura saem em "ainda não terminou". Aceitável como limite declarado só se o log avisar (A2).

**Efeito só depois da release na `main`.** Confirmado: o evento `status` roda o arquivo da branch padrão, então o PR não ativa o fluxo nem prova o efeito antes da release (`R-MAIN`); a prova viva só vem depois. O teste só cobre o script com `gh` falso. Até lá o rerun à mão segue valendo, sem regressão (o workflow novo não altera o `ci.yml`).

**Run em andamento.** O filtro `status == completed` (linha 54) é correto: a API recusa rerun em run vivo, e o risco é só o descrito em A2. O filtro do jq (linha 43), rodado por mim com `jq` real sobre quatro formas de lista de jobs, devolve o id do job de pareceres quando ele falhou ou quando o agregador está em "falta parecer", e nada quando está verde; a guarda de fork devolve vazio para `head_repository` de outro repositório.

**Segurança do pipeline (conferido, sem achado).** `permissions` do job só `actions: write`, topo `contents: read`; sem checkout, sem ação de terceiros, sem segredo além do token do run; entradas do evento só por `env:`; `timeout-minutes: 3`; id do job só com dígitos; um único `POST`, só no job de pareceres. `R-MAIN`: não escreve na `main`. `R-VERIFY`: sem `continue-on-error` nem pulo de check. `R-CONFORMIDADE`: não toca proteção, ruleset nem segredo.

**Ferramentas.** `shellcheck` presente (o CI cobre o script, SC2016 resolvido em `28d1f8e3`); `actionlint` e `zizmor` ausentes (A6). A suíte não foi rodada: o CI do head cobre.

## Custo e rollback
R-CUSTO: repositório público, runner padrão, no máximo um job de poucos segundos por status de parecer verde, mais um rerun do job de pareceres (menos de 1 minuto). Rollback: remover `pareceres.yml`; o `ci.yml` não muda e o rerun à mão volta a ser o caminho. Mudança de workflow em arquivo protegido: avise o `tech-lead` do rótulo `afrouxa-regra`, se a catraca o pedir.

## Provas
- `gh pr checks 1501` no head `d87447b3`: tudo verde (suíte 10/10, instalação, verificações longas, mutação das specs do diff, teto de pulados, `bateria (pareceres)`, `bateria (suíte verde, falta parecer)`); pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam este parecer e o rótulo. O run do `Revisar-sha` (49449095479) concluiu em success, fora os jobs de push na develop, pulados.
- O `d87447b3` difere do `28d1f8e3` só por `docs/security/v049-pareceres-recalcula.md`.
