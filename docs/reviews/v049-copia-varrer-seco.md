---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-varrer-seco
commit: e564db6b4380098787ff1cc9c54c1786ee6f0f8c
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049, forge-copia varrer --seco (PR #1291, E1.800; review E1.810)

Li o diff `29074b2c..e564db6b`: 5 commits e 8 arquivos. São eles `bin/forge-copia` (+99 −8), `bin/forge-testes` (o mapa), `tests/test_forge_copia_varrer.py` (11 testes), as specs `tests/mutantes/v049-copia-varrer-seco{,-2,-3}.json` (22 mutantes), um mutante realinhado em `v049-copia-limpar-seco.json` e o fragmento em `changelog.d/`. A referência é a PR-3 do desenho `docs/arquitetura/limpeza-clones-velhos.md` (condições 2 e 3; A3, A4, A7, A8 e A10).

- ci: e564db6b4380098787ff1cc9c54c1786ee6f0f8c verde

`gh pr checks 1291` no head `e564db6b`: passaram as 10 partes da suíte, `instalação (python 3.14)`, `bateria (verificações longas)`, `bateria (python 3.14)`, `bateria (passos)`, `teto de pulados`, `catraca` e `catraca (conferência)`. Só `bateria (espera parecer)` está pendente, à espera do parecer. Os jobs ignorados são os de push na develop.

## O que foi conferido
1. **Escopo da PR-3.** O `varrer --seco` lista cada entrada de `wt/` (no projeto, `.forge/wt`) com `sairia` ou `fica` e o motivo, e reusa o `avaliar()` da PR-2. O `varrer` sem `--seco` e o `varrer` com destino são recusados. Fora do `--seco`, nada muda nos outros modos.
2. **Ordem das guardas.** Nome com `-` e nomes protegidos (`PROTEGIDOS`), depois `lstat` da entrada e do `.git` (link nunca seguido), depois o principal. Só então vem a leitura da config com `--no-includes` e a lista positiva (`fullmatch`, e o teste do `gc.autoDetach` prova que um prefixo não basta). Por fim, o origin normalizado, o commondir e a trava da worktree. Até aí só roda `git config` e `rev-parse`, como o desenho pede.
3. **Testes.** `python3 -m unittest tests.test_forge_copia_varrer`: 11 testes, OK. O retrato (inode, tamanho, mtime) prova que nada foi apagado nem renomeado. Os casos hostis de A7 conferem a marca `pwned`.
4. **Mutantes.** `bin/forge-mutante` nas três specs `tests/mutantes/v049-copia-varrer-seco*.json`: os 22 mutantes morreram. `--cobertura --base 29074b2c` não mostra guarda sem mutante. O mutante da guarda do `--seco` fora do limpar e do varrer (`bin/forge-copia:518`, em `v049-copia-limpar-seco.json`) só teve o `de` realinhado. Não o rerrodei porque a máquina estava acima do teto do semáforo, e a cobertura o dá como declarado.
5. **`bin/forge-testes`.** O `test_forge_copia_varrer` entrou no `MAPA` de `bin/forge-copia` e no `FORGE_CHECK`, ao lado do `test_forge_copia`, cuja `Base` ele herda. O mapa está certo e foi exigido pelo `test_testes_tocados`.
6. **Tamanho (H1).** O código soma cerca de 99 linhas em `bin/forge-copia` e 4 linhas de mapa, com um comportamento só.
7. **Regras.** `R-CUSTO`: os testes usam um gh falso, sem rede. `R-NEUTRO` está respeitado. O fragmento está em `changelog.d/` e o `CHANGELOG.md` não foi tocado. Os commits seguem os Conventional Commits em português, e cada item do Entregar do autor tem commit.

## Achados
- A1 (bloqueante) bin/forge-copia:378 · O varrer chega ao avaliar() (:477), que roda git sem core.hooksPath=/dev/null. Um hook em .git/hooks da cópia roda no fetch do PR mesclado (:308), ver S1. O A7 do desenho pede o prefixo blindado em todo git.
- A2 (recomendado) bin/forge-copia:465 · Na worktree, o escopo local é a config do principal. Com core.hooksPath nele, toda worktree fica por "config fora da lista", com motivo enganoso. Falha segura; vira cartão: na worktree, conferir só o config.worktree.

## Sondas
- S1 · clone wt/c1 com PR mesclado e branch remota apagada, hook reference-transaction que cria uma marca, e varrer --seco · espera: marca ausente · obtido: "sairia 'c1'" e a marca criada

## Parecer
**Reprovado** no head `e564db6b4380098787ff1cc9c54c1786ee6f0f8c`. As guardas novas estão certas e na ordem do desenho, os testes provam que nada é apagado e os 22 mutantes morrem. Mas o reuso do `avaliar()` leva o varrer a rodar git na cópia sem a blindagem que o A7 exige, e a sonda S1 mostra um hook da cópia executado por uma varredura "seca". A correção é de uma linha (o prefixo `g` do `avaliar`), com um teste do hook plantado que cai antes. A2 é recomendado e vira cartão.
