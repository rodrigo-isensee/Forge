---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-release-0495
commit: d7b4d56aced0a703f1e5f0d280fd6d4806287c88
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-09
---
# QA: v049 marca da 0.49.5 (PR 1370, E1.1232)

- ci: d7b4d56aced0a703f1e5f0d280fd6d4806287c88 verde

Marca de release sem código próprio: o QA confere a junção do changelog, a versão e a lista de regras afrouxadas do corpo do PR (R-QA, classe C).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| 20 fragmentos entram sem perda nem duplicata | CT-01: 20 arquivos apagados de changelog.d/ no diff 10e29be6..d7b4d56a; cada linha `- ` de cada fragmento (lida em 10e29be6) existe na seção 0.49.5; 20 entradas, 20 distintas | perda, duplicata | passou |
| changelog.d/ fica só com o README | CT-02: `ls changelog.d` mostra só README.md; `[Não publicado]` vazio | sobra de fragmento | passou |
| versão igual nos dois manifestos e no CHANGELOG.md | CT-03: `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` em 0.49.5 (0.49.4 antes); seção `## [0.49.5] - 2026-12-09` | manifesto divergente | passou |
| lista de regras afrouxadas do corpo bate com os PRs de rótulo afrouxa-regra | CT-04: `gh pr list --state merged --base develop --label afrouxa-regra` depois do merge do #1342 (2026-12-08T23:53:35Z): #1340, #1345, #1350, #1353, #1356, #1357, #1362, #1363, #1364 (9), igual à tabela do corpo | PR do rótulo omitido ou a mais | passou |
| nenhum PR aberto entrou | CT-05: #1365, #1366 e #1367 seguem OPEN; nenhum dos números aparece no CHANGELOG.md; os 20 fragmentos são os de 10e29be6 | PR aberto na leva | passou |
| testes afetados | CT-06: `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_changelog tests.test_changelog_contagens tests.test_forge.GuardaDeVersao`: 108 testes, OK | versão e changelog | passou |

## Cenários e resultado real
- Diff 10e29be6..d7b4d56a: 23 arquivos (2 manifestos, CHANGELOG.md, 20 fragmentos apagados); nenhum arquivo de controle tocado.
- Os 20 fragmentos têm uma linha cada; todas presentes na seção: Adicionado (6), Alterado (3) e Corrigido (11).
- CI do head (`gh pr checks 1370`, headRefOid igual ao `commit:`): todos concluídos e verdes fora `bateria (pareceres)`, `bateria` e `catraca`, que esperam o parecer; sem vermelho. A suíte inteira (10 partes) passou no CI; não rerrodada.
- Vermelho antes do verde e mutação: n/a, sem teste novo nem código de regra no diff.
