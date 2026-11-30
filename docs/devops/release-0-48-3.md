---
tipo: revisao-devops
contrato: 1
pedido: release-0.48.3
branch: melhoria/release-0-48-3-pareceres
commit: d2e949a4be52ff1719cafc328c68c3531e11f03a
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-11-30
---
# Review de devops: release-0.48.3 (origin/main..d2e949a4, E2.3)

## Achados
- A1 (recomendado) scripts/preparar-estacao.sh:1 · actionlint e zizmor ausentes na estação deste review: espera.yml e o passo `arvore` do ci.yml não passaram por eles aqui; conferir que o CI ou a estação os rodam.

## Detalhes
Aprovado. Sem PR para esta branch: a suíte inteira fica para o CI do PR; não afirmo CI verde, valem os PQ dos autores (PRs 1015 e 1041, pareceres de devops `docs/devops/v048-ci-sem-repetir.md` e `docs/devops/v048-espera-amarela.md`, aprovados).

Leva: 23 PRs (1003 a 1046) mais a marca. A leva toca infraestrutura em quatro arquivos, nenhum Dockerfile, compose ou IaC:
- `.github/workflows/espera.yml` (novo, #1041): `permissions: contents: read` no topo; `actions: read` e `statuses: write` só no job; sem ação de terceiros, sem checkout, entrada do evento só por `env:` (nada interpolado em `run:`); `timeout-minutes: 45`, `concurrency` por classe do evento com cancelamento; só PR do mesmo repositório e fora do Dependabot; grava só o contexto `bateria (espera parecer)` e `catraca (espera rótulo)`, nunca `bateria` nem `catraca`; falha da API é vermelho (falha fechada). `runs-on: ubuntu-26.04`, repositório público: sem custo (`R-CUSTO`). shellcheck do `run`: rc 0.
- `.github/workflows/ci.yml` (#1015, CI-SEM-REPETIR): entradas novas (`BASE_SHA`, `ANTES`, `ACAO`) passam por `env:`; reaproveita a suíte só em `synchronize` de PR da `develop`, do mesmo repositório, com o diff desde `github.event.before` limitado a pareceres `.md` de docs/{reviews,qa,security,devops} não citados em tests/, run anterior concluído com artefato `base-<sha>` não expirado e os 6 jobs da suíte em success; qualquer dúvida deixa `provada=false` e a suíte roda inteira. Os testes que leem docs rodam sempre. Upload-artifact fixado por SHA (v7.0.2), retenção de 7 dias, arquivo de poucos bytes: dentro da franquia (`R-CUSTO`). Sem escrita na `main` (`R-MAIN`), sem `continue-on-error`, `[skip ci]` nem check desligado (`R-VERIFY`). O ganho é de minutos, não custo.
- `scripts/ci-reaproveita.py` (novo): filtros de JSON, falha fechada (vazio em qualquer exceção); `py_compile` ok.
- `.claude-plugin/plugin.json` (e `dev/`): 0.48.2 para 0.48.3, conferido com a marca (#1046); o `CHANGELOG` e os fragmentos são do `tech-lead`.

Nomes dos checks exigidos (`bateria`, `catraca`, `bateria (python 3.14)`) não mudaram; `catraca.yml` não mudou na leva. Os hooks (`conformidade.py`, `pesado.py`, `vigia.py`, `agentes.py`) e `.githooks` não são pipeline: o parecer de cada um é do code review e da segurança.

## Regras afrouxadas na leva (rótulo `afrouxa-regra`, para o PR da main)
- #1011 HOOK-PROPRIA-COPIA: subagente grava só na própria cópia (título: "aperta o controle").
- #1015 ci.yml: envio de PR com a mesma árvore de código reaproveita a suíte verde do head anterior (ordem do dono de 29/11).
- #1020 R-SEGURANCA: recomendado não explorável pelo revisor sem outra volta vira cartão nas três fontes (decisão do dono de 28/11 11:47 C).
- #1031 R-REVIEW: reprovado já respondido pelo autor fica em espera amarela (ordem do dono de 29/11).
- #1032 forge-check: escopo da entrega reconhece spec -N, fragmento da marca e caso do teste declarado (defeito).
- #1036 R-CONFORMIDADE: leitura com variável libera, escrita segue recusada (ordem do dono de 27/11).
- #1039 pre-push do modelo: proposta de falha fechada sem dirname (rótulo; o título não traz o destaque).
- #1040 R-TETO, parte pesado: o pesado espera a vez e segue, sem recusa (decisão do dono de 29/11, opção 1b).
- #1041 espera de parecer ou rótulo em andamento (amarela), nunca verde (rótulo; o título não traz o destaque).

Sem rótulo nos demais 14 PRs. Dos nove, só o #1015 muda o comportamento do pipeline em si (reaproveitamento descrito acima, que fecha em falha).

## Custo e rollback
Sem recurso pago, sem runner fora do padrão. O espera.yml usa 2 jobs de até 45 min por evento de PR (matriz CI e Catraca), mas o repositório é público (`gh repo view`: PUBLIC), sem cobrança; se virar privado, esse polling passa a consumir minutos: reavaliar. Volta: reverter o PR do arquivo (#1041 remove espera.yml; #1015 volta ao `provada` de antes, sem migração).
