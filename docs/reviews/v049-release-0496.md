---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-release-0496
commit: 197317d1802e725bc3c20e3dc21ee8e32d803c65
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-10
---
# Review: v049 (E1.1509, PR 1395, marca da 0.49.6)

- ci: 197317d1802e725bc3c20e3dc21ee8e32d803c65 verde

## O que foi conferido
- Diff `34899e71..197317d1`, um commit: 23 arquivos, só `.claude-plugin/plugin.json`, `dev/.claude-plugin/plugin.json`, `CHANGELOG.md` e 20 fragmentos apagados de `changelog.d/` (sobra o `README.md`); nenhum código muda e nenhuma linha do `CHANGELOG.md` sai.
- Versão: os dois manifestos passam de 0.49.5 para 0.49.6 e batem entre si e com a seção `## [0.49.6] - 2026-12-10`, logo abaixo de `## [Não publicado]` (vazia).
- Fragmentos sem perda nem duplicata: as 20 linhas `- ` dos fragmentos apagados (lidas em `34899e71`) e as 20 linhas acrescentadas no `CHANGELOG.md`, ordenadas, são idênticas (`diff` vazio); cada uma está na seção do tipo do fragmento (2 Adicionado, 6 Alterado, 12 Corrigido).
- PRs da leva: os mesclados na `develop` depois de 2026-12-09T20:03:41Z (merge do #1370) são os 22 da tabela do corpo, #1366 a #1393 sem #1368 a #1372 e #1377; #1374 e #1376 sem fragmento, como o corpo declara; 22 merges de primeiro pai em `ac420853..34899e71`.
- Afrouxa-regra do período: pelos rótulos (`gh pr list --label afrouxa-regra` e `gh pr view`), os mesclados na `develop` depois do #1370 são exatamente #1366, #1367, #1378, #1382 e #1390, os cinco do corpo; #1372 (homolog) e #1377 (main) são da promoção, fora da `develop`. A marca não toca arquivo protegido.
- `teto: excedido` no corpo com motivo: marca sem código próprio (H8).
- CI do head 197317d1 (runs 48666390246 e 48666389738, `headSha` 197317d1, `gh pr checks 1395`): todos `pass` ou `skipping` (jobs de push na develop), suíte 10/10 e `instalação` inclusos; só `bateria (espera parecer)` pendente, que espera os pareceres. Sem suíte nem mutação locais (brief).

## Parecer
Aprovado no head 197317d1: a marca junta os 20 itens mesclados desde a 0.49.5 sem perda nem duplicata, as versões batem nos dois manifestos e no `CHANGELOG.md`, nada além da marca entrou e o corpo lista os cinco afrouxa-regra do período (`R-FLUXO`, `R-REVIEW`).
