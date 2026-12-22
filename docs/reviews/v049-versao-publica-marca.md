---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-versao-publica-marca
commit: 1dbe5d49cd6dbee354dd4caf1b2146703823e964
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-22
---
# Review: v049, o release.yml cria a ref `sem-guarda/vX.Y.Z` (PR 1652, corte PR-1c2)

Escopo: diff `b673bde2..1dbe5d49` (E1.3284): `.github/workflows/release.yml` (+9), ADR 0021 e o índice, `tests/test_ci_workflow.py` (+47), duas specs em `tests/mutantes/` e o fragmento do changelog. Arquivos dentro do que o cartão pede; 9 linhas de código, dentro do teto H1.

## Achados
- A1 (bloqueante) tests/test_ci_workflow.py:739 · As guardas novas do passo (release.yml:77-82) só têm teste que lê o texto do workflow; falta teste de comportamento do ramo de falha de cada uma, rodando o `run` em bash com gh falso, como já faz este arquivo na linha 333. Os mutantes morrem por assertIn de texto.
- A2 (bloqueante) .github/workflows/release.yml:80 · A guarda "sem tag anterior" (`[ -n "$anterior" ] ||`, sai sem marca) não tem mutante declarado; o pedido de controle pede um por linha de guarda mudada. Declarar na spec `-2.json`, morto por teste de comportamento (A1).

## Sondas

## Parecer
Reprovado. O comportamento está certo: rodei o `run` do passo extraído do workflow, sob `bash -e`, num repositório descartável com `gh` falso, e os cinco casos saíram como a ADR 0021 diz (abaixo). O que falta é a prova disso na suíte, que a regra do pedido de controle exige (A1, A2).

- A1 · `tests/test_ci_workflow.py:739` · os cinco testes da classe `MarcaSemGuardaNaRelease` conferem trechos do texto (ordem, `assertIn`, ausência de `xargs`/`strip`); trocar a guarda por outra forma equivalente, ou quebrá-la de um jeito que o texto não prevê, passa. · Sugestão: um teste por ramo, no molde do `PASSO_PUBLICACOES` (linha 333): repositório temporário com tag `v` anterior, `CHANGELOG.md` com a seção, `gh` falso que registra os argumentos; esperar POST no caso feliz e "sem marca" sem POST em: linha indentada, versão fora do formato, sem tag anterior, diff que toca `bin/`; e rc diferente de 0 com POST recusado (marca existente). Os mutantes já declarados passam a morrer por esses testes. · bloqueia (requisito).
- A2 · `.github/workflows/release.yml:80` · guarda sem mutante (as demais linhas 73, 77, 78, 81 e 82 têm). · Sugestão: mutante `[ -n "$anterior" ] ||` → `true ||` em `tests/mutantes/v049-versao-publica-marca-2.json`. · bloqueia (requisito).

Conferência por leitura (checklist `engineering-practices`):
- Escopo e ADR: faz o que E1.3284 pede, nada além. A ADR 0021 traz alternativas recusadas, "Por que o existente não basta" e critério de reversão com leitura datada (`R-DECISAO`); "proposta" no índice com o 0020 reservado.
- Correção: a ref só nasce depois do `gh release create` com rc 0; o `exit 0` de tag existente vem antes; a versão passa pelo `fullmatch` antes de virar nome de ref; `sem-guarda-cabe` com rc 1 ou 2 cai em "sem marca" (falha fechada); POST sem força. Nenhuma interpolação `${{ }}` no `run`. Outros leitores de tags (`forge_dora.py:36`, `forge_versoes.py:100`, `forge_sempre_atual.py:534`) filtram por `v*` ou `fullmatch`, então `sem-guarda/v…` não entra como versão.
- Sondas de comportamento (provam o código, não um bloqueante, por isso fora do bloco): feliz → `gh api -X POST … ref=refs/tags/sem-guarda/v0.1.1`, rc 0; `  Guarda: não` indentada → "sem marca", sem POST; diff que toca `bin/forge-changelog` → "sem marca", sem POST; sem tag anterior → "sem marca", sem POST; POST recusado com 422 → rc 1.
- Devops (parecer em `docs/devops/v049-versao-publica-marca.md`, aprovado) cobre permissões, rerun e injeção; cito sem refazer. Segurança: o parecer do `security-engineer` é do portão dele.
- Commits: dois, Conventional Commits em português, coerentes.

Verificadores: `python3 -m unittest tests.test_ci_workflow.MarcaSemGuardaNaRelease`: 5 testes OK. `bin/forge-mutante` nas duas specs: cinco mortos (linhas 73, 77, 78, 81, 82), todos por asserção de texto. Suíte: não rerrodada; o run de CI do `commit:` (50965000722) teve todos os jobs verdes, fora `bateria (pareceres)` (cancelado pelo envio do parecer de devops) e `bateria`.

- ci: 1dbe5d49cd6dbee354dd4caf1b2146703823e964 verde
