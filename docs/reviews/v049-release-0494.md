---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-release-0494
commit: 5ddafdcbba22a318906a8f92aaf7d31936f2ae40
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049 (E1.1082, PR 1342, marca da 0.49.4)

- ci: 5ddafdcbba22a318906a8f92aaf7d31936f2ae40 verde

## O que foi conferido
- Diff `d5922d2c..5ddafdcb`: 18 arquivos, só `.claude-plugin/plugin.json`, `dev/.claude-plugin/plugin.json`, `CHANGELOG.md` e 15 fragmentos apagados de `changelog.d/` (sobra o `README.md`); nenhum código muda.
- Versão: os dois manifestos passam de 0.49.3 para 0.49.4 e batem entre si e com a seção `## [0.49.4] - 2026-12-08`.
- CHANGELOG contra os PRs: desde a marca da 0.49.3 (merge #1322) a `develop` recebeu 16 merges (primeiro pai): os 15 itens da tabela do PR e o #1328 (pareceres da promoção, sem fragmento). Os 15 fragmentos criados em `cb5bf17b..d5922d2c` são os 15 apagados, e o texto de cada um bate linha a linha com as 15 entradas novas do CHANGELOG (comparação ordenada, sem diferença).
- Fora da leva: #1340 e #1341 seguem abertos (`gh pr list`), sem fragmento na base `d5922d2c`.
- Afrouxa-regra do período: pelos rótulos (`gh pr view`) são exatamente #1327, #1324, #1320, #1332, #1336 e #1338, os seis listados no corpo com o motivo declarado; a marca não toca arquivo protegido.
- `teto: excedido` no corpo com motivo: marca sem código próprio (H8).
- Testes afetados, um por vez, `FORGE_SUITE_PROCS=1`: `tests.test_changelog` 102 OK; `tests.test_forge.GuardaDeVersao` 1 OK.
- CI do run 48184085251 (headSha 5ddafdcb, `pull_request`): todos os checks concluídos verdes, e2e (`instalação`) incluso; só `bateria (espera parecer)` pendente, que espera este parecer.

## Parecer
Aprovado no head 5ddafdcb: a marca junta exatamente os 15 itens mesclados desde a 0.49.3, as duas versões batem, os fragmentos sumiram, #1340 e #1341 ficaram fora e o corpo lista os seis afrouxa-regra do período (`R-FLUXO`, `R-REVIEW`).
