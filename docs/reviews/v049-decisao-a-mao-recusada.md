---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-a-mao-recusada
commit: 5a5fffa3be0dd8255d3fb8eea20225e5de189501
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-19
---
# Review: v049 (E1.2924, PR 1579, revalidação da volta E1.2892 e do merge E1.2920)

## Achados
- A1 (recomendado) tests/mutantes/v049-decisao-a-mao-recusada-7.json:64 · segue da rodada anterior, sem mudança no delta: a isenta de `meu.st_nlink > 1` é velha (o `forge-mutante --cobertura` já a dá coberta por mutantes declarados). Tire-a da spec na próxima mexida.

## Parecer
Aprovado no head `5a5fffa3`, revalidação da volta E1.2892 (merge da develop) e do merge E1.2920. afrouxamento real: não.

- ci: 5a5fffa3be0dd8255d3fb8eea20225e5de189501 verde
  run 50490145965 (headSha conferido): suíte 3.12 nas 10 partes, mutação das specs do diff (`v049-decisao-a-mao-recusada*.json` e as duas do `v048-historico-sem-remover-selo`), instalação, verificações longas e catraca (conferência) verdes.

**Delta lido** (`forge-check parecer delta docs/reviews/v049-decisao-a-mao-recusada.md`, intervalo `fd516a36..5a5fffa3`, sem o que veio da base; no domínio: `bin/forge-testes`, `tests/test_testes_tocados.py`). Nada fora dele foi relido.

**Volta E1.2892:** no intervalo, a branch tem só os três pareceres da rodada anterior (review, QA, segurança) e o merge da develop `32992f74`. Esse merge não traz código novo da branch. O conflito dele no `bin/forge-testes` (o `--remerge-diff` conferido) foi resolvido pelos dois lados: ficaram as entradas `test_hist_parecer_sha_nao_commit` e `test_pareceres_status_replay` da develop e `test_decisao_a_mao_recusada` da branch.

**Merge E1.2920 (`5a5fffa3`):** o único conflito foi de novo no `bin/forge-testes`, na tupla `FORGE_CHECK`. A resolução une as duas listas: `test_forge_copia_worktree_link`, que veio da develop, e `test_decisao_a_mao_recusada`, da branch. O diff contra a develop (`685b1958..5a5fffa3 -- bin/forge-testes`) ficou só com o que é da branch: a entrada na `FORGE_CHECK`, a entrada em `RODAM_OS_HOOKS` e a linha do `bin/forge_dono.py` no `MAPA`. Nenhuma entrada da develop se perdeu. Todos os módulos citados existem em `tests/`. A mudança em `tests/test_testes_tocados.py` no intervalo vem da develop: é a entrada `test_forge_copia_worktree_link`, que entrou sem conflito.

**Rodado nesta revisão:** `python3 -m unittest tests.test_decisao_a_mao_recusada tests.test_testes_tocados`, com 263 testes OK (1 pulado). O `forge-testes --listar bin/forge-testes` pede a suíte completa, e quem a roda é o CI, verde acima.

**Teto (H1):** o delta não tem código novo da branch, só a resolução de conflito.

**Afrouxamento real: não.** Nenhuma guarda muda no delta e nenhum item de `invariantes` muda. A tupla só ganha módulos.
