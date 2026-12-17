---
tipo: review
contrato: 1
pedido: release-0.50.1
branch: melhoria/v049-release-0.50.1
commit: 4d1093e719d018c5295fcff8239548b74dcca132
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: release-0.50.1, marca da 0.50.1 (PR 1565, E1.2)

## Escopo lido
- `gh pr view 1565 --json headRefOid` = 4d1093e7, o `Revisar-sha`, base `develop`, fora de rascunho.
- `git diff --stat 4e6ad767 4d1093e7`: 18 arquivos, 22 inserções e 32 remoções; só `CHANGELOG.md`, `.claude-plugin/plugin.json`, `dev/.claude-plugin/plugin.json` e 15 fragmentos `changelog.d/v049-*.md` apagados. Nenhum arquivo de controle tocado.

## Checklist
1. Fragmentos: os 15 apagados são todos os da base 4e6ad767, e `changelog.d/` fica só com o `README.md`. As 15 linhas `- ` dos fragmentos são, iguais e sem sobra, as 15 linhas acrescentadas ao `CHANGELOG.md` (`diff` das duas listas ordenadas: vazio); cada entrada caiu na seção do seu fragmento (3 Adicionado, 4 Alterado, 8 Corrigido). A seção `## [0.50.1] - 2026-12-16` entra abaixo de `[Não publicado]`, com 0 remoções no `CHANGELOG.md`.
2. Versão: 0.50.0 -> 0.50.1 em `.claude-plugin/plugin.json` e em `dev/.claude-plugin/plugin.json`, iguais (patch, versão nomeada pela ordem do dono).
3. Corpo do PR, itens: `git log --first-parent dac4e3ba..4e6ad767` (dac4e3ba é o merge do #1549, marca da 0.50.0, com `version` 0.50.0) dá 15 merges, os 15 PRs da tabela; as 15 branches batem 1 a 1 com os 15 fragmentos apagados (`diff` das listas: vazio). Contador 15 de 20 (`bin/forge-contador`), com o fechamento abaixo de 20 declarado no corpo como ordem do dono.
4. Tabela de afrouxa-regra: os rótulos lidos por `gh pr view` nos 15 PRs dão `afrouxa-regra` em exatamente os 5 da tabela (#1547, #1550, #1552, #1558, #1561), e nenhum outro. O #1533, também rotulado e mesclado em 16/12, é ancestral de dac4e3ba (já na 0.50.0) e fica fora com razão. Os cinco corpos trazem `Rótulo: sem afrouxamento real (catraca)`, como a coluna diz; a coluna de arquivo bate com `gh pr view --json files` nos #1547, #1550, #1552 e #1558; no #1561 ver A2.
5. Testes: release sem código; a suíte inteira rodou no CI do `Revisar-sha` (abaixo), sem rerrodar.
9. Commit único da marca, Conventional Commits em português, com a etapa.

## CI
- ci: 4d1093e719d018c5295fcff8239548b74dcca132 verde
`gh pr checks 1565` no head 4d1093e7: suíte 10/10, instalação (python 3.14), mutação (lista e specs do diff), bateria (passos, verificações longas, python 3.14, pareceres, suíte verde), teto de pulados, árvore já provada, catraca e catraca (conferência) em pass; só `bateria (espera parecer)` pendente, à espera dos pareceres.

## Achados
- A1 (recomendado) .claude-plugin/plugin.json:3 · o corpo do PR 1565 declara `teto: excedido, 330 linhas`, mas pela contagem do H1 a marca tem 0 linhas de código (só manifestos JSON, `CHANGELOG.md` e fragmentos; 54 linhas no total pelo numstat); corrigir ou tirar a linha no corpo.
- A2 (recomendado) CHANGELOG.md:13 · na tabela das regras afrouxadas, a linha do #1561 cita só `docs/qa/`; o documento do item é `docs/avaliacoes/auditoria-testes-2611-remocoes.md`; nomeá-lo ao copiar a tabela para o PR da `main`.

## Parecer
Aprovado. A marca junta exatamente os 15 fragmentos desde a 0.50.0, sem perder nem duplicar entrada, sobe os dois manifestos para 0.50.1 e traz no corpo a lista dos 15 PRs e a tabela das regras afrouxadas, conferida contra os rótulos e os arquivos de cada PR. Os dois achados são do texto do PR, não do diff, e não devolvem.
