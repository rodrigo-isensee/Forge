---
tipo: qa
contrato: 1
pedido: v049
branch: promocao/0.49.5
commit: ac420853bacc1a6b709e7330b20e1247725251fc
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-09
---
# QA: promoção da 0.49.5 para a homolog (PR 1372, E1.1237)

- ci: ac420853bacc1a6b709e7330b20e1247725251fc verde

Promoção sem código próprio (classe C, `R-QA`): o QA confere o conteúdo da leva e o CI do head, sem rever o código de cada item.

## Achados
- A1 (bloqueante) docs/pedidos/v049.md:3515 · 4 dos 20 itens (#1352, #1353, #1356, #1357) entram sem linha "sem volta" no pedido; o registro diz "sem NNNN sem volta do Jarvis". A decisão do dono de 09/12 07:50 aceita #1340, #1345, #1350, #1351 e os rótulos, não essas 4 junções. Falta registro do dono (R-DECISAO).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Head é a develop ac420853 | CT-01: `git rev-parse HEAD` na cópia = ac420853; `gh pr view 1372` `headRefOid` igual; base homolog | head diferente do selado | passou |
| Entre a homolog e o head só há os 20 itens e a marca | CT-02: a árvore de origin/homolog é idêntica à de 9fb03eb (head da promoção 0.49.4); `git log 9fb03eb..HEAD --first-parent` dá 21 merges (#1370 e 20 itens: 1340, 1345, 1348 a 1358 sem 1359, 1360 a 1364 sem 1365 a 1367, 1368, 1369), igual ao corpo do PR 1370, e zero commit que não seja merge | commit solto, item a mais ou a menos | passou |
| Nenhum arquivo fora dos PRs | CT-03: os 136 arquivos de `git diff 9fb03eb HEAD` estão todos na união dos arquivos dos 21 merges (`comm -13` vazio) | arquivo sem dono | passou |
| Cada item com pareceres aprovados | CT-04: os 20 `docs/qa/v049-*.md` dos itens e o da marca existem com `parecer: aprovado`; os commits entre a entrega e o head do merge de #1370, #1369, #1368, #1364 e #1363 tocam só `docs/qa`, `docs/reviews` e `docs/security` | parecer ausente ou reprovado | passou |
| Cada item com a linha "sem volta" no pedido | CT-05: a linha existe para 12 dos 20 itens e para a marca (#1348, #1349, #1354, #1355, #1358, #1360, #1361, #1362, #1363, #1364, #1368, #1369, #1370); #1340, #1345, #1350 e #1351 foram junções da noite aceitas pela decisão do dono de 09/12 07:50 (2); #1352, #1353, #1356 e #1357 não têm linha nem aceite | merge sem o aceite do dono | falhou (A1) |
| CI do head verde fora a catraca | CT-06: `gh api .../commits/ac420853/check-runs`: nenhum run com conclusão diferente de success ou skipped; `gh pr checks 1372`: 23 pass, 17 skipping, 1 pending (`catraca (espera rótulo)`, falta o rótulo do dono) | check vermelho | passou |

## Cenários e resultado real
- O corpo do PR 1372 diz "sem commit próprio" e o head é o da marca: confere.
- A cópia de trabalho é `/root/.forge-contrib/wt/0.49.5-qa-engineer`; nada foi rerrodado (a suíte vale pelo check-run `bateria` do mesmo sha).
- Fora do escopo: o código de cada item (revisado no PR de cada um).
- Para aprovar na volta: o dono aceita ou ratifica as junções de #1352, #1353, #1356 e #1357 (ou o Jarvis grava a linha com a decisão dele); nenhum código muda.
