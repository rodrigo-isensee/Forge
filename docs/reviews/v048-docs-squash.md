---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-docs-squash
commit: 4ef303c40e50677ba3f4d19a4725321542e2b410
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.437, PR 1016, 1ª rodada, DOCS-SQUASH-RESTANTES da E14.403)

- ci: 4ef303c40e50677ba3f4d19a4725321542e2b410 verde

Base 6cf0da5065a7bbb0819913f2b48a4ae4808219c3, head 4ef303c4 (2 commits: fcd07bc29 docs, 4ef303c40 mapa do forge-testes). CI lido por `gh pr checks 1016`, run 46272178403 com `headSha` igual ao Revisar-sha, todos `pass` (os `skipping` são só os jobs de push na develop e a cobertura informativa).

## O que foi conferido
- `docs/fechamento-integrador.md` passo 6: `gh pr merge --merge --match-head-commit`, igual ao `metodo=--merge` do `bin/forge-fechar:224` para `origin/develop`; cita `R-FLUXO` pelo ID, sem copiar a regra.
- `docs/hooks.md` (flags do merge na integração): só merge commit na `develop` e na `homolog`, e o `parecer` recusa `--squash` e `--rebase`; bate com `hooks/parecer.py:16` e `:386`, com `docs/regras/R-FLUXO.md:18` e com a nota de 29/11 da ADR 0012. A frase antiga, que chamava o squash de método do repositório, saiu.
- As menções restantes a squash nos dois arquivos (passo 3, squash vazio de PR duplicado; linha 105; a lista de flags recusadas do `git merge`) descrevem caso ou trava, não chamam o squash de método.
- Teste `tests/test_docs_metodo_merge.py`: lê o método do script e exige que o passo 6 cite exatamente esse (lista de um item), não só a palavra. Mutantes manuais, revertidos depois: passo 6 com `--squash` (1 falha); `bin/forge-fechar` com `metodo=--squash` (2 falhas); hooks.md com a frase antiga de volta, mantendo a frase presa (1 falha). Os três mortos.
- `bin/forge-testes`: 2 linhas de tupla (LEITORES_DE_TEXTO e MAPA do `bin/forge-fechar`), sem guarda, portanto sem mutante declarado; tamanho por item (H1) dentro do teto.
- Afetados rodados à mão: `python3 -m unittest tests.test_docs_metodo_merge tests.test_testes_tocados.MapaCobreOQueOsTestesLeem`, 9 testes OK.
- Fragmento `changelog.d/v048-docs-squash.md` presente; `CHANGELOG.md` e versão intocados. Commits em Conventional Commits, um por mudança coerente.

## Parecer
Aprovado. Os guias passam a dizer o método que o script e o hook aplicam, citando `R-FLUXO` pelo ID, e o teste prende o passo 6 ao método do `bin/forge-fechar`, não a uma palavra solta.
