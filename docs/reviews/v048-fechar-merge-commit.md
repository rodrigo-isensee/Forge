---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-merge-commit
commit: f8f451eb5b30d8ce50af5be59a4ae800b9ed4438
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.393, PR #1014, 1ª rodada, FECHAR-MERGE-COMMIT E14.391)

## Escopo lido
- Diff `1d11afba..f8f451eb` (2 commits): `bin/forge-fechar` (9 linhas, abaixo do teto H1), fragmento `changelog.d/v048-fechar-merge-commit.md`, spec `tests/mutantes/v048-fechar-merge-commit.json`, classe nova `MergeCommitNaDevelop` em `tests/test_forge_fechar.py` e 8 arquivos de teste do fechamento realinhados.
- Decisão: DECISÃO DO DONO de 29/11 (nota datada da ADR 0012, `R-FLUXO`): develop e homolog só por merge commit. O caso `origin/develop` passa de `--squash` a `--merge`; o resto do fechamento fica igual (a promoção já usava `--merge` com título e corpo próprios; `mesclar_direto` segue preso ao head com `--match-head-commit`).

## Checklist (regras de leitura)
1. Faz o pedido, nem mais nem menos: um comportamento só (método do passo 6 na develop); os comentários do cabeçalho e de `mesclar_direto` acompanham.
2. Fluxo: alinha o script ao `R-FLUXO` vigente e ao hook `parecer`, que recusa `--squash` na develop; base main segue recusada (`R-MAIN`).
3. Consumidores do título: `forge-contador` (aceita `Merge pull request #N` ou `(#N)` no fim) e `forge-placar` (`PR_DO_MERGE`) já leem o título padrão do merge commit; o corpo do agregado (`corpo_do_merge`, sem a linha `Parecer:` forjada) segue por `--body`.
4. Limpeza: a conta de ancestralidade do clone (`merged_heads`) fica mais forte com merge commit (o head da branch vira ancestral da develop); nada a mudar.
5. Testes realinhados: cada troca é a mesma string exata com `--merge` no lugar de `--squash` (assertEqual/assertIn com o sha conferido, `startswith` com o mesmo prefixo); nenhum afrouxa o que conferia. O docstring do agregado troca "squash" por "merge" sem mudar a asserção.
6. Teste novo: merge real (lista exata de `gh pr merge`, um só, preso ao sha, e a linha do passo 6) e dry-run (anuncia `--merge`, sem `--squash` nem `--rebase`).
7. Commits: Conventional Commits em português; o segundo mantém o nome do teste do fluxo completo (catraca).

## Verificadores
- ci: f8f451eb5b30d8ce50af5be59a4ae800b9ed4438 verde
- Testes afetados, rodados aqui: `MergeCommitNaDevelop` e os 9 módulos do fechamento tocados, 191 testes, OK.
- Mutantes: `bin/forge-mutante tests/mutantes/v048-fechar-merge-commit.json --base 1d11afba --processos 1`: M1 morreu (bin/forge-fechar:224), M2 morreu (bin/forge-fechar:1060), rc=0.

## Parecer
Aprovado. Mudança mínima e correta, que cumpre a decisão do dono de 29/11 sem tocar o resto do fechamento; os testes antigos realinhados não afrouxam, e a guarda é coberta por dois mutantes mortos.
