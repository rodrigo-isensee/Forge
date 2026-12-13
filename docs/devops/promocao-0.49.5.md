---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: promocao/0.49.5
commit: ac420853bacc1a6b709e7330b20e1247725251fc
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-09
---
# Review de devops: promoção da 0.49.5 para a homolog (PR 1372)

Escopo: o head ac420853 é a `develop`; confere a composição da leva, a origem das mudanças em `.github/` e o CI do head. O código de cada item não é revisado de novo.

## Conferência
- Composição: a homolog (6a8c5b73) é a promoção 0.49.4, cujo segundo pai 9fb03eb3 é ancestral do head. Entre 9fb03eb3 e ac420853 há 21 commits no primeiro pai, todos merges de PR, nenhum commit solto: os 20 itens da 0.49.5 (#1340, #1345, #1348 a #1358, #1360 a #1364, #1368, #1369) e a marca (#1370). A árvore difere da homolog em 136 arquivos, os mesmos nas duas bases.
- `.github/`: só `.github/workflows/ci.yml` muda, vindo do #1340 (commits 952ba7d3, 6223dcae e 43fb2a0f). O #1340 tem parecer de devops aprovado em `docs/devops/v049-catraca-publicacoes-ci.md` (commit 0b708abf), e `.github/` não mudou entre esse commit e o head do PR (bc6163c9). Nenhum Dockerfile, compose ou IaC muda.
- ci: ac420853bacc1a6b709e7330b20e1247725251fc verde
- Check-runs do head: todos concluídos, `success` ou `skipped` (os jobs de push na develop e de PR se excluem). Nenhum `failure`, `cancelled` ou pendente. `catraca (conferência verde, falta rótulo)` está verde: a catraca espera o rótulo do dono.
- Fora do escopo deste parecer e já tratado: o registro do aceite do dono para as junções #1352, #1353, #1356 e #1357 (achado dos pareceres de review e QA).

## Resumo
Aprovado. Sem commit fora dos 20 itens e da marca; a mudança de workflow veio de um PR com parecer de devops; CI do head verde. `actionlint` e `zizmor` ausentes na estação seguem como o recomendado do parecer do #1340, sem relação com esta promoção.
