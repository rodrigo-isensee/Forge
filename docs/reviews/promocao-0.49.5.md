---
tipo: review
contrato: 1
pedido: v049
branch: promocao/0.49.5
commit: ac420853bacc1a6b709e7330b20e1247725251fc
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-09
---
# Review: promoção da 0.49.5 para a homolog (PR 1372, v049 E1.1236)

Promoção sem commit próprio: o head da branch é a `develop` no commit da marca. Não revisei de novo o código de cada item (brief 690); conferi a composição, os pareceres de cada item, as linhas "sem volta" do pedido e o CI do head.

## Composição
- `promocao/0.49.5` = `origin/develop` = `ac420853bacc1a6b709e7330b20e1247725251fc` (merge do #1370, marca da 0.49.5).
- `origin/homolog` (6a8c5b73, merge do #1347) tem a mesma árvore (c3811256) do seu 2.º pai 9fb03eb3, a marca da 0.49.4, que é ancestral do head e 1.º pai do primeiro item; `git diff origin/homolog 9fb03eb3` vazio e `git log HEAD..origin/homolog --no-merges` vazio: a homolog não tem commit fora da develop.
- `git log --first-parent origin/homolog..ac420853`: 21 merges de PR, nenhum commit direto. São os 20 itens da tabela do corpo do #1370 (#1340, #1345, #1348 a #1358 sem o #1347, #1360 a #1364, #1368, #1369) e a marca #1370. Os demais 141 commits do intervalo são das branches desses 21 PRs.
- Cada um dos 21 merges traz os três pareceres (review, QA, segurança) com `parecer: aprovado` e `pedido: v049` na árvore do merge (`docs/reviews`, `docs/qa`, `docs/security`, com o nome da branch).

## Linhas "sem volta" (docs/pedidos/v049.md)
- Com a linha no head mesclado ou com só commits de parecer depois dela: #1348, #1349, #1354, #1355 (0a2e55de), #1358, #1360, #1361, #1362, #1363 (769a2cb9), #1364 (4ad5d75f), #1368 (a783b180), #1369 (b6581bbf) e a marca #1370 (d7b4d56a). Nos quatro em que o head mesclado difere do sha da linha, `git log <sha>..<head>` mostra só os três commits de parecer.
- Sem a linha, aceitos pela DECISÃO DO DONO de 09/12 07:50 (item 2): #1340, #1345, #1350, #1351.
- Sem a linha e sem aceite registrado: #1352, #1353, #1356, #1357, mesclados pela conta do dono às 10:47 a 10:50Z, no mesmo minuto dos comandos do dono registrados na decisão de 07:50, cada um no head da entrega conferida e com os três pareceres aprovados (A1).

## CI
- ci: ac420853bacc1a6b709e7330b20e1247725251fc verde
- Check-runs do sha lidos pelo `gh api`: todos `completed`, nenhum `failure` nem `cancelled`; suíte 1/10 a 10/10, instalação, bateria (passos, python 3.14, verificações longas, pareceres) em `success`; `catraca (conferência verde, falta rótulo)` em `success`, esperando só o rótulo do dono.

## Achados
- A1 (recomendado) docs/pedidos/v049.md:3515 · #1352, #1353, #1356 e #1357 entraram na develop sem a linha NNNN sem volta e sem aceite do dono registrado, ao contrário de #1340 a #1351 (item 2 de 07:50); pareceres aprovados no head mesclado. Pedir ao dono o aceite, no PR homolog→main.

## Parecer
Aprovado. Entre a homolog e o head só há os 20 itens da 0.49.5 e a marca (#1370), sem commit fora deles; cada item tem os três pareceres aprovados e o CI do head está verde, fora a catraca, que espera o rótulo do dono. O A1 é de registro, não de código: os quatro merges foram feitos pela conta do dono no head conferido; vai ao Jarvis para levar ao dono junto do PR da main.
