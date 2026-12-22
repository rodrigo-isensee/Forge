---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-versao-publica-marca
commit: 9d9050ca33da15b6a2b1afa50b6b293bc68b6d7d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-22
---
# Review: v049, o release.yml cria a ref `sem-guarda/vX.Y.Z` (PR 1652, corte PR-1c2)

Escopo: diff `b673bde2..9d9050ca` (E1.3284): `.github/workflows/release.yml`, ADR 0021 e o índice, `tests/test_ci_workflow.py`, duas specs em `tests/mutantes/` e o fragmento do changelog. Arquivos dentro do que o cartão pede e dentro do teto H1.

## Revalidação (volta 1)
Delta lido: `forge-check parecer delta docs/reviews/v049-versao-publica-marca.md`, intervalo `1dbe5d49..9d9050ca`, no domínio `.github/workflows/release.yml`, `tests/test_ci_workflow.py` e `tests/mutantes/v049-versao-publica-marca-2.json`.

- A1 da 1.ª rodada resolvido: a classe `MarcaSemGuardaExecutada` (8 testes) roda o `run` do passo em `bash -e`, com git real e `gh` e `forge-changelog` falsos. Cobre o caso feliz, a linha diferente da exata (6 variantes), sem tag anterior, `sem-guarda-cabe` com rc 1 e 2, a tag anterior como a maior abaixo da atual com `v*` forjada acima, a ordem numérica sobre a léxica, a marca já existente (com e sem guarda) e o POST recusado.
- A2 da 1.ª rodada resolvido: a guarda "sem tag anterior" (`release.yml:85`) tem mutante declarado em `tests/mutantes/v049-versao-publica-marca-2.json`, e as linhas novas ou mudadas (75, 76, 81, 84, 87) também; todos morrem por teste de comportamento, não por texto.
- Lógica nova conferida por leitura: a marca existente dá `exit 1` antes de qualquer `exit 0` de "sem marca", como a ADR 0021 (item 4) já diz; o rerun segue caindo no `exit 0` de tag existente, antes disso. A tag anterior por `sort -V` e `awk` é a maior abaixo da atual, como `tag_anterior` do `forge-changelog`; o `grep` sem saída fica absorvido pelo grupo que termina em `echo "$tag"`, então tirar o `|| true` não quebra sob `bash -e` (o passo não declara `shell`, sem `pipefail`).
- Bloqueante novo no delta: nenhum.

Verificadores: `python3 -m unittest tests.test_ci_workflow.MarcaSemGuardaExecutada tests.test_ci_workflow.MarcaSemGuardaNaRelease`: 13 testes OK. `bin/forge-mutante --processos 1 tests/mutantes/v049-versao-publica-marca-2.json`: os nove mutantes morreram (linhas 73, 75, 76, 81, 84, 85, 87). `bin/forge-mutante --cobertura --base 1dbe5d49cd6dbee354dd4caf1b2146703823e964`: rc 0, linhas 75, 76 e 84 cobertas. Suíte não rerrodada: o run 50969408240 do `commit:` teve todos os jobs verdes (suíte 10/10, mutação das duas specs, instalação), fora `bateria (pareceres)` (cancelado pelo envio do parecer de devops) e `bateria`.

- ci: 9d9050ca33da15b6a2b1afa50b6b293bc68b6d7d verde

## Parecer
Aprovado no head 9d9050ca. A1 e A2 da 1.ª rodada estão resolvidos e o delta não traz nada novo.

Conferência por leitura da 1.ª rodada (1dbe5d49), que continua valendo:
- Escopo e ADR: faz o que E1.3284 pede, nada além. A ADR 0021 traz alternativas recusadas, "Por que o existente não basta" e critério de reversão com leitura datada (`R-DECISAO`); "proposta" no índice com o 0020 reservado.
- Correção: a ref só nasce depois do `gh release create` com rc 0; o `exit 0` de tag existente vem antes; a versão passa pelo `fullmatch` antes de virar nome de ref; `sem-guarda-cabe` com rc 1 ou 2 cai em "sem marca" (falha fechada); POST sem força. Nenhuma interpolação `${{ }}` no `run`. Outros leitores de tags (`forge_dora.py:36`, `forge_versoes.py:100`, `forge_sempre_atual.py:534`) filtram por `v*` ou `fullmatch`, então `sem-guarda/v…` não entra como versão.
- Devops (parecer em `docs/devops/v049-versao-publica-marca.md`) cobre permissões, rerun e injeção; cito sem refazer. Segurança: o parecer do `security-engineer` é do portão dele.
- Commits: Conventional Commits em português, coerentes; os dois da volta separam a correção do teste.
