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
# Review: promoção da 0.49.5 para a homolog (PR 1372, v049 E1.1236, revalidação E1.1243)

Promoção sem commit próprio: o head revisado é a `develop` no commit da marca. Não revisei de novo o código de cada item (brief 690); conferi a composição, os pareceres de cada item, as linhas "sem volta" do pedido e o CI do sha.

## Composição
- `promocao/0.49.5` revisada = `origin/develop` = `ac420853bacc1a6b709e7330b20e1247725251fc` (merge do #1370, marca da 0.49.5).
- `origin/homolog` (6a8c5b73, merge do #1347) tem a mesma árvore (c3811256) do seu 2.º pai 9fb03eb3, a marca da 0.49.4, que é ancestral do head e 1.º pai do primeiro item; `git diff origin/homolog 9fb03eb3` vazio e `git log HEAD..origin/homolog --no-merges` vazio: a homolog não tem commit fora da develop.
- `git log --first-parent origin/homolog..ac420853`: 21 merges de PR, nenhum commit direto. São os 20 itens da tabela do corpo do #1370 (#1340, #1345, #1348 a #1358 sem o #1347, #1360 a #1364, #1368, #1369) e a marca #1370. Os demais 141 commits do intervalo são das branches desses 21 PRs.
- Cada um dos 21 merges traz os três pareceres (review, QA, segurança) com `parecer: aprovado` e `pedido: v049` na árvore do merge (`docs/reviews`, `docs/qa`, `docs/security`, com o nome da branch).

## Linhas "sem volta" (docs/pedidos/v049.md)
- Com a linha no head mesclado ou com só commits de parecer depois dela: #1348, #1349, #1354, #1355 (0a2e55de), #1358, #1360, #1361, #1362, #1363 (769a2cb9), #1364 (4ad5d75f), #1368 (a783b180), #1369 (b6581bbf) e a marca #1370 (d7b4d56a). Nos quatro em que o head mesclado difere do sha da linha, `git log <sha>..<head>` mostra só os três commits de parecer.
- Sem a linha, aceitos pela DECISÃO DO DONO de 09/12 07:50 (item 2): #1340, #1345, #1350, #1351.
- Sem a linha, aceitos pela DECISÃO DO DONO de 09/12 17:32 (docs/pedidos/v049.md:281, confere=seguro; a de 17:30, em :3770, diz o mesmo): #1352, #1353, #1356, #1357, mesclados pela conta do dono às 07:47 a 07:50 locais (10:47 a 10:50Z), cada um no head da entrega conferida e com os três pareceres aprovados.

## CI
- ci: ac420853bacc1a6b709e7330b20e1247725251fc verde
- Check-runs do sha lidos pelo `gh api`: todos `completed`; os executados em `success` (suíte 1/10 a 10/10, instalação, bateria, bateria (passos, python 3.14, verificações longas, pareceres), catraca e catraca (conferência)); os `skipped` são os nomes de matriz e os jobs só de push.

## Revalidação (E1.1243)
- Delta lido: só o A1 da 1.ª rodada. Resolvido: a DECISÃO DO DONO de 17:32 aceita as quatro junções e autoriza o rótulo; o PR 1372 tem o rótulo `afrouxa-regra` e a linha `teto: excedido` no corpo. O sha revisado não mudou (ac420853).

## Head do PR 1372 (f321a81f): "Nada pula degrau" vermelho
- O run 48397131578 no head f321a81f falha em `bateria (passos)` com R-FLUXO "promocao/0.49.5 fora da tabela de promoções": `promocao_aceita` (tests/catraca.py, PROMOCOES) exige o head do ramo promocao/X.Y.Z ancestral da develop do servidor, e f321a81f não é, pelos commits de parecer (QA, review, devops, segurança e este) sobre ac420853. `bateria` é obrigatório: o PR 1372 não mescla assim.
- Bloqueia o merge do PR 1372, não este parecer: o código aprovado é ac420853, com CI verde. As promoções anteriores (#1347, #1326, #1305, #1275) mesclaram com o head igual à marca, sem commit de parecer no ramo.
- Conserto (sem `--force`, R-VERIFY): guardar os pareceres (este e os de QA, devops e segurança) num PR próprio para a develop; fechar o PR 1372 e apagar o ramo remoto promocao/0.49.5; rodar `bin/forge-fechar release-0.49.5 --promover ac420853bacc1a6b709e7330b20e1247725251fc`, que recria o ramo na marca e abre o PR novo. O rótulo `afrouxa-regra` no PR novo pede a autorização do dono de novo (a de 17:32 cita o número 1372), e o corpo leva a linha `teto: excedido`.

## Parecer
Aprovado no ac420853. O A1 da 1.ª rodada (quatro junções sem linha "sem volta" nem aceite) foi resolvido pela DECISÃO DO DONO de 09/12 17:32; o resto da 1.ª rodada vale sem mudança: entre a homolog e o head só há os 20 itens da 0.49.5 e a marca (#1370), cada item com os três pareceres aprovados, e o CI do sha está verde. O PR 1372 não mescla com o head atual (seção acima): o conserto põe o ramo de promoção de volta na marca, sem mudar o código aprovado.

Histórico: 1.ª versão (1af6657b) aprovada com o A1 recomendado; 5dac4ef1 o passou a bloqueante (critério mudou: requisito do brief 690); esta revalidação (E1.1243) o dá por resolvido.
