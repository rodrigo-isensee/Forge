---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-release-0499
commit: e26ea159fc0d563c79aebafe9170d40539dd80ba
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049, marca da 0.49.9 (PR 1503, E1.2278)

## Escopo lido
- `gh pr view 1503 --json headRefOid` = d98f1121, que só acrescenta `docs/security/v049-release-0499.md` sobre o `Revisar-sha` e26ea159 (`git diff --name-only e26ea159 d98f1121`).
- `git diff --stat 4239f5ca e26ea159`: 23 arquivos, 28 inserções e 44 remoções; só `CHANGELOG.md`, `.claude-plugin/plugin.json`, `dev/.claude-plugin/plugin.json` e 20 fragmentos `changelog.d/v049-*.md` apagados. Nenhum arquivo de controle tocado.

## Checklist
1. Fragmentos: os 20 apagados são todos os que havia na base (`git ls-tree 4239f5ca changelog.d/`, fora o `README.md`), e `changelog.d/` fica só com o `README.md`. Cada linha `- ` de cada fragmento está, igual, entre as linhas acrescentadas ao `CHANGELOG.md` (21 de 21, 0 faltando; o `v049-copia-clone-base.md` traz 2 entradas, uma em Adicionado e outra em Corrigido, e cada uma caiu na sua seção). A seção `## [0.49.9] - 2026-12-15` tem 21 entradas (7 Adicionado, 4 Alterado, 10 Corrigido), entra abaixo de `[Não publicado]` e nenhuma linha antiga do `CHANGELOG.md` muda (0 remoções nele).
2. Versão: 0.49.8 -> 0.49.9 em `.claude-plugin/plugin.json` e em `dev/.claude-plugin/plugin.json` (o segundo declarado pela E1.2276), um patch na série das releases, como na 0.49.8.
3. Corpo do PR, itens: `git log --first-parent ac9fee9e..4239f5ca` (ac9fee9e é o merge do #1482, anexo da 0.49.8) dá 20 merges, os mesmos 20 PRs da tabela, e as 20 branches batem 1 a 1 com os 20 fragmentos apagados. Contador 20 de 20 (diretriz 34).
4. Tabela de afrouxa-regra: os rótulos lidos por `gh pr view` nos 20 PRs dão `afrouxa-regra` em #1486, #1496, #1447, #1491 e #1498, os cinco da tabela, e nenhum outro. A coluna de arquivo de controle bate com o diff de cada merge (`git diff <merge>^1 <merge>`): #1486 `bin/forge-check`; #1496 `bin/forge-testes`; #1447 `.github/workflows/ci.yml` e `bin/forge-check`; #1491 `bin/forge-check` e `tests/catraca.py`; #1498 `.github/workflows/diario.yml`. Conferi no diff as duas leituras de "aperta" que pesam no PR da main: o #1447 põe `mutacao-lista` e `mutacao` no `needs` e no `success` do agregador, e o #1498 só põe `timeout 900` por spec e falha fechado sem `timeout`. Os dois afrouxamentos reais (#1486 em `R-REVIEW` e #1496 na verificação local do autor) ficam nomeados para o PR da `main`.
5. Testes: release sem código; a suíte inteira rodou no CI do `Revisar-sha` (abaixo), sem rerrodar.
9. Commit único da marca, Conventional Commits em português, com a etapa.

## CI
- ci: e26ea159fc0d563c79aebafe9170d40539dd80ba verde
- run 49455708953 (CI, headSha e26ea159): suíte 10/10, instalação, mutação (lista e specs do diff), bateria (passos, verificações longas, python 3.14, pareceres, suíte verde), teto de pulados e árvore já provada em success; Catraca 49455708908 e Obsoletas 49455708914 em success. O head d98f1121 repete tudo verde, só com `bateria (espera parecer)` pendente.

## Parecer
Aprovado. A marca junta exatamente os 20 fragmentos desde a 0.49.8, sem perder nem duplicar entrada, sobe os dois manifestos e traz no corpo a lista dos 20 PRs e a tabela de regras afrouxadas conferida contra os rótulos e os diffs.
