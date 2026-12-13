---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-release-0496
commit: 197317d1802e725bc3c20e3dc21ee8e32d803c65
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-10
---
# QA: v049 marca da 0.49.6 (PR 1395, E1.1510)

- ci: 197317d1802e725bc3c20e3dc21ee8e32d803c65 verde

Marca de release sem código próprio: o QA confere a junção do changelog, as duas versões, o escopo do diff e a lista de regras afrouxadas do corpo do PR (R-QA, classe C). Sem suíte nem mutação: a suíte roda no CI do PR (`gh pr checks 1395`, head 197317d1 confirmado por `gh pr view`: todos verdes, fora `bateria (espera parecer)`, que espera este parecer).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| 20 fragmentos entram sem perda nem duplicata | CT-01: 20 arquivos apagados de changelog.d/ no diff 34899e71..197317d1; a linha `- ` de cada fragmento (lida em 34899e71) aparece exatamente 1 vez, literal, na seção `## [0.49.6] - 2026-12-10`: faltam=0, 20 entradas na seção; os cabeçalhos `###` dos fragmentos (2 Adicionado, 6 Alterado, 12 Corrigido) batem com os da seção | perda, duplicata | passou |
| nenhuma linha antiga do CHANGELOG.md alterada | CT-02: `git diff 34899e71 197317d1 -- CHANGELOG.md` sem linha removida (só 25 inseridas) | reescrita de versão anterior | passou |
| versão igual nos dois manifestos e no CHANGELOG.md | CT-03: `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` 0.49.5 -> 0.49.6, única linha mudada em cada um; seção 0.49.6 no CHANGELOG | manifesto divergente | passou |
| nada além da marca | CT-04: 23 arquivos (3 M: 2 manifestos e CHANGELOG.md; 20 D: fragmentos); `changelog.d/` fica só com README.md; um commit sobre a base 34899e71 | arquivo de código ou controle na marca | passou |
| corpo lista as regras afrouxadas do período | CT-05: `gh pr list --state merged --base develop --label afrouxa-regra`, mesclados depois do #1370 (2026-12-09T20:03:41Z): #1366, #1367, #1378, #1382, #1390 (5; os demais são de antes do #1370); `gh pr view` de cada um mostra o rótulo; o #1370 não o tem; igual à tabela do corpo | PR do rótulo omitido ou a mais | passou |
| CI do head | CT-06: `gh pr checks 1395`, head 197317d1: bateria (passos, pareceres, verificações longas, python 3.14), instalação, suíte partes 1 a 10, teto de pulados, catraca e catraca (conferência) em pass; só `bateria (espera parecer)` pendente (espera este parecer) | check vermelho ou pendente | passou |

## Observações
- A marca não toca arquivo protegido (CT-04), coerente com o corpo ("não afrouxa regra").
- A avaliação de fora pendente (41 versões) é aviso do `forge-changelog release`, fora desta etapa.
