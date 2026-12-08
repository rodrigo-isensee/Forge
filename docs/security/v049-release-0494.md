---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-release-0494
commit: 5ddafdcbba22a318906a8f92aaf7d31936f2ae40
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049-release-0494 (marca da 0.49.4, PR 1342, E1.1084)

- ci: 5ddafdcbba22a318906a8f92aaf7d31936f2ae40 verde

Escopo: `d5922d2c..5ddafdcb` (base = merge-base com `origin/develop`). O diff toca 18 arquivos: `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` (só `version`, 0.49.3 para 0.49.4), `CHANGELOG.md` (seção `## [0.49.4] - 2026-12-08`, 20 linhas) e os 15 fragmentos apagados de `changelog.d/` (fica só o `README.md`). Nenhum código, hook, workflow, dependência ou arquivo protegido muda. `5ddafdcb..fe4377df` só soma `docs/reviews/` e `docs/qa/`.

Gatilhos: nenhum no diff da marca (texto de versão); os controles da leva já passaram pelo portão de cada item.

## Conferência
- CHANGELOG contra fragmentos: as 15 linhas novas do `CHANGELOG.md` (5 Adicionado, 2 Alterado, 8 Corrigido) são, ordenadas, idênticas ao texto dos 15 fragmentos apagados (`diff` vazio).
- CHANGELOG contra PRs: os merges de primeiro pai após a marca da 0.49.3 até d5922d2c são 1319, 1320, 1324, 1325, 1327, 1329, 1331 a 1339 (15 itens) e 1328 (pareceres da promoção, sem fragmento). 1340 e 1341 estão OPEN, fora da marca.
- Afrouxa-regra: `gh pr view` dá o rótulo exatamente em 1327, 1324, 1320, 1332, 1336 e 1338; os outros nove e o 1328 não o têm. O corpo do PR 1342 lista os seis, cada um com o arquivo de controle tocado e o motivo declarado no PR.
- Os 15 itens têm parecer de segurança `aprovado` em `docs/security/v049-<item>.md`.
- `tests.test_forge.GuardaDeVersao` rodado aqui: 1 teste, OK.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. A marca não traz superfície nova: manifestos e changelog são texto lido pelo instalador e pelas pessoas, sem segredo (revisão manual das 22 linhas adicionadas).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, `gh pr view` e um teste afetado. A suíte vale pelo CI de 5ddafdcb: suíte 10/10, instalação, baterias, catraca e teto de pulados `success`. gitleaks, osv-scanner, semgrep, zizmor e actionlint estão fora do PATH (lacuna registrada); a marca não toca workflow nem dependência.
