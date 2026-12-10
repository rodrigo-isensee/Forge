---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-release-0495
commit: d7b4d56aced0a703f1e5f0d280fd6d4806287c88
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-09
---
# Review: v049 (E1.1231, PR 1370, marca da 0.49.5)

- ci: d7b4d56aced0a703f1e5f0d280fd6d4806287c88 verde

## O que foi conferido
- Diff `10e29be6..d7b4d56a`, um commit: 23 arquivos, só `.claude-plugin/plugin.json`, `dev/.claude-plugin/plugin.json`, `CHANGELOG.md` e 20 fragmentos apagados de `changelog.d/` (sobra o `README.md`); nenhum código muda.
- Versão: os dois manifestos passam de 0.49.4 para 0.49.5 e batem entre si e com a seção `## [0.49.5] - 2026-12-09`, logo abaixo de `## [Não publicado]` (vazia).
- Fragmentos sem perda nem duplicata: os 20 criados em `495f6eff..10e29be6` (merge do #1342 até a base) são os 20 apagados; o texto de cada um aparece uma vez na seção nova, na seção do tipo do fragmento (6 Adicionado, 3 Alterado, 11 Corrigido = 20 entradas).
- PRs da leva: 24 merges de primeiro pai desde o #1342; os 20 da tabela do corpo e #1341, #1343, #1344, #1346, sem fragmento nesta leva, como o corpo declara.
- Abertos fora: #1365, #1366 e #1367 seguem abertos; os fragmentos das três branches não estão na base nem no `CHANGELOG.md` (busca do texto: 0 ocorrências).
- Afrouxa-regra do período: pelos rótulos dos PRs mesclados na `develop` depois de 2026-12-08T23:53:35Z (merge do #1342) são exatamente #1340, #1345, #1350, #1353, #1356, #1357, #1362, #1363 e #1364, os nove do corpo; o único afrouxamento real declarado é o #1363 (`R-TETO`, decisão do dono). A marca não toca arquivo protegido.
- `teto: excedido` no corpo com motivo: marca sem código próprio (H8).
- Testes afetados, `FORGE_SUITE_PROCS=1`: `tests.test_changelog tests.test_changelog_contagens tests.test_forge.GuardaDeVersao`, 108 OK.
- CI do head d7b4d56a (check-runs do sha pelo `gh api`): todos concluídos `success` ou `skipped` (jobs de push na develop), suíte 10/10 e `instalação` inclusos; só `bateria (espera parecer)` pendente, que espera os pareceres.

## Parecer
Aprovado no head d7b4d56a: a marca junta os 20 itens mesclados desde a 0.49.4 sem perda nem duplicata, as versões batem nos dois manifestos e no `CHANGELOG.md`, os PRs abertos ficaram fora e o corpo lista os nove afrouxa-regra do período (`R-FLUXO`, `R-REVIEW`).
