---
tipo: revisao-devops
contrato: 1
pedido: release-0.48.4
branch: melhoria/marca-0.48.4
commit: 4ba27e65bf5398069e46a346a48df7cb4ac61a00
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-11-30
---
# Review de devops: release-0.48.4 (marca, PR 1062, e leva contra a main)

- ci: 4ba27e65bf5398069e46a346a48df7cb4ac61a00 verde

## Achados
- A1 (recomendado) scripts/preparar-estacao.sh:1 · actionlint e zizmor ausentes na estação deste review: ci.yml e espera.yml não passaram por eles aqui; só shellcheck rodou nos corpos dos passos. Conferir que o CI ou a estação os rodam.

## Detalhes
Aprovado, sem bloqueante. Revisão por instância que não é a autora, em clone próprio com `+refs/pull/*/head`, head remoto 4ba27e65 (igual ao `origin/pr/1062`); leva = `origin/main..4ba27e65` (337 commits, 276 arquivos).

- Escopo de devops da leva: só `.github/workflows/ci.yml` (+42/-1: CI-SEM-REPETIR, reaproveita a suíte quando o envio só muda parecer) e `.github/workflows/espera.yml` (novo, 87 linhas: sinal amarelo de espera). Sem Dockerfile, compose ou IaC na leva.
- Permissões: `espera.yml` com `contents: read` no topo e `actions: read` + `statuses: write` só no job; escreve apenas os contextos `bateria (espera parecer)` e `catraca (espera rótulo)`, nunca `bateria` nem `catraca` (o check exigido continua do CI). `ci.yml` sem escrita nova.
- Gatilho e fork: `pull_request` (nunca `pull_request_target`); `espera` só roda com `head.repo == repository` e fora do dependabot; o reaproveitamento do `ci.yml` exige `HEAD_REPO = REPO`, ação `synchronize` e base `develop`.
- Entrada não confiável: `HEAD_SHA`, `BASE_SHA`, `ANTES`, `ACAO`, `ATUALIZADO` entram por `env:` e vão entre aspas; nada de `${{ }}` em `run:`. `shellcheck -s bash -S warning` limpo nos dois corpos.
- Falha fechada: dúvida (diff, API, artefato, partes diferentes de 6) deixa `provada=false` e a suíte roda inteira; só arquivo `docs/(reviews|qa|security|devops)/*.md` não citado em `tests/` conta como parecer. Na espera, erro de API é vermelho; estouro do teto não grava nada.
- Ações de terceiros: `upload-artifact@cf430e03 # v7.0.2`, o mesmo SHA já usado no `ci.yml`; artefato `base-<sha>-<tentativa>` com retenção de 7 dias, dentro da franquia. Concorrência por PR e classe do evento, `timeout-minutes: 45` na espera.
- `R-MAIN`, `R-VERIFY`: nada escreve na `main`, sem `continue-on-error`, sem `[skip ci]`, sem check desligado; `espera` não é check exigido nem entra em agregador.
- Marca: `plugin.json` 0.48.4 e `CHANGELOG.md` com `## [0.48.4] - 2026-11-30`; `changelog.d/` só com o README (fragmentos consumidos). Versão e CHANGELOG batem.
- CI do head: `gh pr checks 1062` rc=0, todos os jobs `pass` (suíte em 5 partes, teto de pulados, instalação, catraca, pareceres, espera); só pulados os jobs de push na develop, por desenho. Suíte mais longa 11m56s, run total 12m33s. O run `Espera` 46483730398, do mesmo head, terminou `failure` e foi seguido do 46483930981 em `success`; o log não pôde ser baixado nesta estação (cache do `gh` somente leitura), então a causa não foi verificada.

## Custo e rollback
Repositório público: minutos de Actions sem custo, sem serviço pago novo (`R-CUSTO`). `forge-cota-ci` não verificável nesta estação (HTTP 410/404 do billing); o dono confere em Settings > Billing. Volta: reverter o commit da marca e `ci.yml`/`espera.yml` (sem migração; o artefato `base-*` expira em 7 dias).
