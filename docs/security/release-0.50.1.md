---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.50.1
branch: melhoria/v049-release-0.50.1
commit: 4d1093e719d018c5295fcff8239548b74dcca132
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: release-0.50.1, marca da 0.50.1 (PR 1565, E1.4)

## Gatilhos
Gatilhos: nenhum no diff da marca (só manifestos, changelog e fragmentos); a etapa confere que a tabela das regras afrouxadas não esconde nenhuma (R-CONFORMIDADE).

## Escopo lido
- `git diff --stat 4e6ad767 4d1093e7` (um commit, pai único 4e6ad767): 18 arquivos, só `.claude-plugin/plugin.json`, `dev/.claude-plugin/plugin.json` (0.50.0 -> 0.50.1, só a linha `version`), `CHANGELOG.md` (22 inserções, 0 remoções) e 15 fragmentos `changelog.d/v049-*.md` apagados. Nenhum arquivo de código, hook, workflow, regra, teste ou `tests/config.json` tocado.
- As 15 entradas dos fragmentos apagados (lidas em 4e6ad767) são, iguais e sem sobra, as 15 linhas acrescentadas ao `CHANGELOG.md` (`diff` das listas ordenadas: vazio).

## Tabela das regras afrouxadas
- `git log --first-parent dac4e3ba..4e6ad767` (dac4e3ba é o merge do #1549, marca da 0.50.0): 15 merges, os 15 PRs da tabela de itens do corpo.
- Rótulos lidos com `gh pr view` em cada um dos 15: têm `afrouxa-regra` exatamente #1558, #1550, #1547, #1552, #1561, os cinco da tabela. Os dez sem rótulo passaram a `catraca` e a `catraca (conferência)` no próprio PR (conferido nos que tocam `bin/`, `hooks/`, `scripts/`, `agents/` ou `skills/`: #1562, #1559, #1560, #1556, #1557, #1542, #1540).
- `gh pr list --state merged --label afrouxa-regra --base develop`: os rotulados de fora da faixa (#1536, #1533 e anteriores) já estão na 0.50.0 (`git merge-base --is-ancestor` dos merges de #1533 e #1536 com dac4e3ba: sim). A tabela não esconde nenhuma.
- Observação para a E3.2 (não é achado; sem caminho de ataque): na coluna "Arquivo de controle tocado", o #1561 grava o documento em `docs/avaliacoes/auditoria-testes-2611-remocoes.md` (a tabela diz `docs/qa/`), e o #1558 toca também `skills/checagem-do-brief/por-tema.md` e testes, além dos dois `bin/`. Vale corrigir a coluna na tabela do PR homolog -> main.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática por git e `gh`; sem varredura de segredo nem de dependência, porque o diff não traz código, dependência nem configuração. CI do PR: verde no head atual, fora da espera de parecer.
