---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-release-0497
commit: 66caf3246281726ef31ab322f12900276d08a2d1
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-12
---
# QA: marca da 0.49.7 (PR 1425, E1.1704)

- ci: 66caf3246281726ef31ab322f12900276d08a2d1 verde

`gh pr checks 1425` no head: concluídos e verdes (suíte 1 a 10 de 10, python 3.14, instalação, passos, pareceres, verificações longas, teto de pulados, catraca (conferência), árvore já provada); pendente só `bateria (espera parecer)`, que espera este parecer. Antes de começar: `headRefOid` do PR = 66caf324, sem commit depois.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Só CHANGELOG.md, os 2 manifestos e os fragmentos mudam | `git diff --name-status 3b5cb8d9..HEAD`: 20 D (fragmentos) e 3 M (CHANGELOG e os 2 plugin.json) | arquivo fora do conjunto | ok |
| Seção [0.49.7] com 20 entradas | contagem das linhas de entrada da seção: 20 | número de entradas | ok |
| 20 fragmentos apagados, entradas batem com eles | texto das 20 linhas removidas de changelog.d/ comparado ao da seção: sem diferença; changelog.d fica só com README.md | entrada perdida ou trocada | ok |
| 20 entradas batem com os 20 PRs | `forge-contador --ref origin/develop`: `0.49.7: 20 de 20` | contagem | ok |
| Versão 0.49.7 nos 2 manifestos e no CHANGELOG | os dois plugin.json em 0.49.7 (antes 0.49.6); cabeçalho [0.49.7] | manifestos desalinhados | ok |
| Corpo lista os 20 itens e a regra afrouxada (PR 1412, D-3) | leitura do corpo do PR: tabela com ADR 0019 (seção 3 e CA3) e a nota de que a marca não toca arquivo protegido | afrouxamento sem registro | ok |
| CI do head | `gh pr checks 1425` | check vermelho | ok |

Vermelho antes do verde e mutantes: não se aplicam (sem teste novo nem regra de código no diff; só texto e versão). Suíte inteira não rerrodada: vale o CI do head (G3).
