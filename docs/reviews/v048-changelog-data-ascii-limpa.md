---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-changelog-data-ascii-limpa
commit: f03ddcebcbd053ac97e15f0aff4c153a0648d49e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 · CHANGELOG-DATA-ASCII (E14.140, 1.ª rodada)

Diff contra o Base-sha `c6edfe25`: `bin/forge-changelog:208` (1 linha de código; H1 dentro do teto), teste em `tests/test_changelog.py`, mutante `tests/mutantes/v048-changelog-data-ascii.json` e fragmento `changelog.d/v048-changelog-data-ascii-limpa.md`.

## Verificações
- ci: f03ddcebcbd053ac97e15f0aff4c153a0648d49e verde
- checks lidos: (PR #986, run 46207200195: suíte 1/5 a 5/5, bateria passos/python 3.14/verificações longas, instalação e catraca (conferência) em pass; `bateria (espera parecer)` aguarda o parecer)
- mutante: `bin/forge-mutante tests/mutantes/v048-changelog-data-ascii.json` · o mutante da guarda `bin/forge-changelog:208` (devolve o `\d`) morreu
- teste afetado: `python3 -m unittest tests.test_changelog` · `Ran 101 tests ... OK`

## Leitura
1. Escopo: a troca de `\d` por `[0-9]` cobre ano, mês e dia na única guarda de data; nada mais muda no código. `bin/forge-changelog` não tem outro `\d`.
2. Guarda: `re.fullmatch` sem `$`, sem brecha de quebra de linha final; a mensagem segue `Data no formato AAAA-MM-DD.`.
3. Teste do ramo de falha por comportamento (subprocesso com `-I` e ambiente filtrado): dígito arábico-índico e largura total, recusa com rc=1, `CHANGELOG.md`, manifesto e fragmento intactos. Um mutante para a única linha de guarda mudada.
4. Commit único, Conventional Commits em português, com a etapa citada; fragmento de changelog presente (R-CONTRIB).

## Parecer
Aprovado. Correção mínima e coberta: o teste novo mata o mutante que devolve o `\d`, e o CI do head está verde fora dos checks que esperam parecer.
