---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-release-0495
commit: d7b4d56aced0a703f1e5f0d280fd6d4806287c88
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: v049-release-0495 (marca da 0.49.5, PR 1370, E1.1233)

- ci: d7b4d56aced0a703f1e5f0d280fd6d4806287c88 verde

Escopo: `10e29be6..d7b4d56a` (base = merge do #1369, ancestral do head). O diff toca 23 arquivos: `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` (só `version`, 0.49.4 para 0.49.5), `CHANGELOG.md` (seção `## [0.49.5] - 2026-12-09`, 25 linhas) e os 20 fragmentos apagados de `changelog.d/` (fica só o `README.md`). Nenhum código, hook, workflow, dependência ou arquivo protegido muda. `d7b4d56a..53ac453c` só soma `docs/qa/` e `docs/reviews/`.

Gatilhos: nenhum no diff da marca (texto de versão); os controles da leva já passaram pelo portão de cada item.

## Conferência
- Fragmentos contra CHANGELOG: cada linha `- ` dos 20 fragmentos de `10e29be6:changelog.d/` aparece exatamente uma vez na seção 0.49.5 e uma vez no `CHANGELOG.md` inteiro, sob o mesmo `###` do fragmento; a seção tem 20 entradas (6 Adicionado, 3 Alterado, 11 Corrigido). Sem perda nem duplicata; o resto do arquivo não muda (o diff só insere).
- Versão: 0.49.5 nos dois manifestos e no cabeçalho da seção, logo abaixo de `[Não publicado]`; `tests.test_forge.GuardaDeVersao` rodado aqui: 1 teste, OK.
- PRs da leva: merges de primeiro pai em `495f6eff..10e29be6` são 1340, 1341, 1343 a 1346, 1348 a 1358, 1360 a 1364, 1368 e 1369; batem com a tabela do corpo (1341, 1343, 1344 e 1346 sem fragmento próprio, como declarado).
- Afrouxa-regra: `gh pr list --state merged --base develop` dá o rótulo, depois do 1342, exatamente em 1340, 1345, 1350, 1353, 1356, 1357, 1362, 1363 e 1364 (o 1338, também rotulado, é ancestral do 1342 e ficou na 0.49.4). A lista do corpo bate. O único afrouxamento real declarado, R-TETO no 1363, tem a DECISÃO DO DONO de 2026-12-09 08:08 (1a) no pedido.
- Abertos: os heads de 1365 (43fc4cc1), 1366 (480738f7) e 1367 (b2c26f49) não são ancestrais do d7b4d56a, e a entrada do fragmento de cada um não está no `CHANGELOG.md` do head.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. A marca não traz superfície nova: manifestos e changelog são texto lido pelo instalador e pelas pessoas, sem segredo (revisão manual das 27 linhas adicionadas).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, conferência por script local dos fragmentos contra a seção, `gh pr list`/`gh pr view`, `git merge-base --is-ancestor` e um teste afetado. A suíte vale pelo CI de d7b4d56a (check-runs lidos por `gh api`): suíte 10/10, instalação, baterias (passos, verificações longas, python 3.14, pareceres), catraca, catraca (conferência) e teto de pulados `success`; os jobs de push na develop `skipped`; só o status `bateria (espera parecer)` pendente, que espera os pareceres. gitleaks, osv-scanner, semgrep, zizmor e actionlint estão fora do PATH (lacuna registrada); a marca não toca workflow nem dependência.
