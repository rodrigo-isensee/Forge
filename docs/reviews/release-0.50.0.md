---
tipo: review
contrato: 1
pedido: release-0.50.0
branch: melhoria/v049-release-0500
commit: a4b38727d7f8195f2ef0cc2f2f61aa002f69b5c4
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: release-0.50.0, marca da 0.50.0 (PR 1544, E1.5)

## Escopo lido
- `gh pr view 1544 --json headRefOid` = a4b38727, o `Revisar-sha`, base `develop`, em rascunho.
- `git diff --stat e0218fbe a4b38727`: 25 arquivos, 30 inserções e 47 remoções; só `CHANGELOG.md`, `.claude-plugin/plugin.json`, `dev/.claude-plugin/plugin.json` e 22 fragmentos `changelog.d/v049-*.md` apagados. Nenhum arquivo de controle tocado.

## Checklist
1. Fragmentos: os 22 apagados são todos os da base, e `changelog.d/` fica só com o `README.md`. As 23 linhas `- ` dos fragmentos são, iguais e sem sobra, as 23 linhas acrescentadas ao `CHANGELOG.md` (`diff` das duas listas ordenadas: vazio); o `v049-copia-deps-modelo.md` traz 2 entradas, e cada entrada caiu na seção do seu fragmento (10 Adicionado, 7 Alterado, 6 Corrigido). A seção `## [0.50.0] - 2026-12-15` entra abaixo de `[Não publicado]`, com 0 remoções no `CHANGELOG.md`.
2. Versão: 0.49.9 -> 0.50.0 em `.claude-plugin/plugin.json` e em `dev/.claude-plugin/plugin.json`, iguais (minor, a série segue).
3. Corpo do PR, itens: `git log --first-parent 80ee33d4..e0218fbe` (80ee33d4 é o merge do #1503, marca da 0.49.9) dá 23 merges: os 22 PRs da tabela e o #1507 (pareceres da 0.49.9, sem fragmento, como o corpo diz). As 22 branches batem 1 a 1 com os 22 fragmentos apagados. Contador 22 de 20 (diretriz 34). O corte em e0218fbe, com o #1541, está declarado no corpo como decisão reversível do time sobre a ordem do dono das 21:39, com o caminho de volta escrito; o escopo E1 do pedido já fixa os 22 fragmentos de e0218fbe.
4. Tabela de afrouxa-regra: os rótulos lidos por `gh pr view` nos 23 PRs dão `afrouxa-regra` em exatamente os 14 da tabela (#1497, #1499, #1500, #1501, #1505, #1509, #1511, #1512, #1513, #1531, #1532, #1533, #1534, #1536), e nenhum outro. A coluna de arquivo de controle bate com o diff de cada merge (`git diff <merge>^1 <merge>`), fora a omissão de `bin/forge-testes` em três linhas (A1), que é só o registro do teste novo no mapa de módulos. Os quatro afrouxamentos reais (#1505 em `R-SEGURANCA`, #1513 em LIMPEZA-AO-FIM-DO-ITEM, #1534 e #1536 em `R-CONFORMIDADE`) ficam nomeados para o PR da `main`; a leitura do diff de cada um é da E2.1.
5. Testes: release sem código; a suíte inteira rodou no CI do `Revisar-sha` (abaixo), sem rerrodar.
9. Commit único da marca, Conventional Commits em português, com a etapa.

## CI
- ci: a4b38727d7f8195f2ef0cc2f2f61aa002f69b5c4 verde
- run 49687953303 (CI, headSha a4b38727, completed success): suíte 10/10, instalação, mutação (lista e specs do diff), bateria (passos, verificações longas, python 3.14, pareceres, suíte verde), teto de pulados e árvore já provada em pass; Catraca 49687953099 (conferência e catraca) em pass; só `bateria (espera parecer)` pendente, à espera deste parecer.

## Achados
- A1 (recomendado) bin/forge-testes:175 · no corpo do PR 1544, a tabela das regras afrouxadas omite `bin/forge-testes` (registro do teste no mapa) nas linhas de #1497, #1499 e #1532; completar a coluna ao copiar a tabela para o PR da `main` (E3.2).

## Parecer
Aprovado. A marca junta exatamente os 22 fragmentos desde a 0.49.9, sem perder nem duplicar entrada, sobe os dois manifestos e traz no corpo a lista dos 22 PRs e a tabela das regras afrouxadas, conferida contra os rótulos e os diffs.
