---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-release-0497
commit: 66caf3246281726ef31ab322f12900276d08a2d1
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-12
---
# Review: v049, marca da 0.49.7 (PR 1425, E1.1703)

## Escopo lido
- Antes de começar: `gh pr view 1425 --json headRefOid` = 66caf3246281726ef31ab322f12900276d08a2d1, o próprio `Revisar-sha`; nenhum commit depois dele.
- `git diff --name-status 3b5cb8d9 66caf324`: 23 arquivos, só `CHANGELOG.md`, `.claude-plugin/plugin.json`, `dev/.claude-plugin/plugin.json` e 20 fragmentos `changelog.d/v049-*.md` apagados; `changelog.d/` fica só com o `README.md`. Nenhum arquivo de controle tocado.

## Checklist
1. Faz o que a etapa pede: seção `## [0.49.7] - 2026-12-12` com 20 entradas (9 Adicionado, 5 Alterado, 6 Corrigido), contadas por `awk` na seção; o texto da primeira linha de cada um dos 20 fragmentos apagados está no `CHANGELOG.md` (0 faltando). Versão 0.49.6 -> 0.49.7 nos dois manifestos, como no PR 1395.
2. Regras: `R-FLUXO` (base `develop`, PR em rascunho, cortado no merge do #1418); não edita entrada antiga do `CHANGELOG.md`; o patch na série das releases bate com SemVer da casa.
3. Corpo do PR: lista os 20 PRs (#1394 a #1420, fora #1404, #1405 e #1409). A exclusão confere: #1409 (`release --anexar` dos v051 à 0.49.6) foi mesclado às 18:45 de 11/12, antes da promoção #1410 e do PR da main #1411 (release 0.49.6), logo #1404, #1405 e #1409 já saíram na 0.49.6.
4. Regras afrouxadas: os rótulos `afrouxa-regra` na `develop` entre #1394 e #1420 são #1397, #1401, #1405, #1409 e #1412; os dois v051 já foram na 0.49.6, e o corpo lista os três restantes, com o #1412 como afrouxamento real da ADR 0019 (D-3 do dono), pronto para o PR da main.
5. Testes: release sem código; a suíte inteira roda no CI (abaixo), sem rerrodar.
9. Commit único, Conventional Commits em português, com a etapa.

## CI
- ci: 66caf3246281726ef31ab322f12900276d08a2d1 verde
- `gh pr checks 1425` no head (run 49053000831, headSha 66caf324): suíte 10/10, instalação, bateria (passos, verificações longas, python 3.14, pareceres), catraca e conferência, teto de pulados e árvore já provada verdes; só `bateria (espera parecer)` pendente, que espera este parecer.

## Parecer
Aprovado. A marca junta exatamente os 20 fragmentos desde a 0.49.6, sobe os dois manifestos e o corpo traz a lista e as regras afrouxadas para o PR da main.
