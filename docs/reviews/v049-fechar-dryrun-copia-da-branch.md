---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-dryrun-copia-da-branch
commit: 9dea3c61a08b455761e67951295d3d724d189068
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (E1.398, PR 1212, dry-run do forge-fechar na cópia da própria branch)

Instância diferente do autor (entrega E1.381 e volta E1.394). Review em paralelo com QA e segurança no mesmo head, numa cópia de revisão própria (`forge-copia clone --revisao`).

## Escopo lido
- Diff `b75f9f54..9dea3c61`, três commits (Conventional Commits em português): `bin/forge-fechar` (+19/-8), `tests/test_forge_fechar.py` (+36), `tests/mutantes/v049-fechar-dryrun-copia-da-branch.json` (novo, M1 a M6), `tests/mutantes/v0481-fechar-ci-topo.json` (M4 realinhado), `changelog.d/v049-fechar-dryrun-copia-da-branch.md`. O terceiro commit (E1.394) volta `docs/fechamento-integrador.md` ao da base: o arquivo não aparece no diff contra a base.
- Código de produção: 19 linhas mudadas, um comportamento; dentro do teto H1.

## Checklist
1. Pedido (E1.381): o `--dry-run` passa a parar onde a rodada real para (cópia principal na própria branch), com a mesma mensagem e o código 1, sem mudar a rodada real. A conferência FECHAR-COPIA-CERTA virou a função `parar_na_copia_da_branch` (`bin/forge-fechar:2007`), chamada no começo do ensaio (`:2014`) e no lugar antigo da rodada real (`:2211`), ainda dentro do mesmo `if` da árvore existente e depois da conferência do lock: a ordem da rodada real não muda. Nem mais, nem menos.
2. Regras: fragmento em `changelog.d/`, versão e `CHANGELOG.md` intocados; `R-NEUTRO` ok; o comentário de cabeçalho do script ganhou a linha FECHAR-DRYRUN-COPIA-CERTA (documentação do contrato na mesma entrega).
3. Legível: a função tira a duplicação que o ensaio exigiria; a árvore do ensaio sai do mesmo `awk` sobre `git worktree list --porcelain` da rodada real (`:2201`), então as duas leem a mesma árvore.
4. Entradas: a guarda `[ -n "$1" ] && [ -d "$1" ]` cobre a branch fora de qualquer árvore (o ensaio no clone separado, FECHAR-DRYRUN-SEM-BRANCH, segue para a criação da branch local depois da conferência, sem árvore); `$ref` vazio não casa nenhuma linha e segue. Na rodada real a guarda repete o `if` externo, sem efeito.
7. Testes: `DryRunNaCopiaDaBranch` cobre os quatro ramos (para na cópia principal, `--sem-limpar` segue, branch fora de árvore segue, worktree ligada segue) e o primeiro compara rc e stderr do ensaio com os da rodada real, além de exigir nenhuma chamada a `gh`/`forge-check`. Guardas do diff com um mutante cada (M1 a M6), cada um com teste do ramo de falha por comportamento; o M4 da `v0481-fechar-ci-topo.json` segue a guarda movida (o `de` antigo não existe mais no arquivo).
9. Commits limpos, um por mudança coerente.
11/12. Sem teste de ausência nem falso de `git`/`gh` novo.

Observação, sem achado: o ensaio não modela a conferência do lock órfão, que já divergia antes deste PR; com lock e cópia principal ao mesmo tempo, o ensaio diz a cópia e a real diz o lock, ambos com código 1.

## Verificações
- Teste que falha antes: com o `bin/forge-fechar` da base `b75f9f54` na cópia de revisão, `python3 -m unittest tests.test_forge_fechar.DryRunNaCopiaDaBranch` → `FAILED (failures=1)`, `test_dry_run_na_copia_da_branch_para_como_a_rodada_real`: `AssertionError: 0 != 1`; com o do head → `OK` (arquivo restaurado, árvore limpa).
- Testes afetados no head: `python3 -m unittest tests.test_forge_fechar` → `Ran 73 tests in 45.385s`, `OK`.
- Mutantes: não rodados nesta máquina (brief; a spec roda no CI diário).
- ci: 9dea3c61a08b455761e67951295d3d724d189068 verde
- `gh pr checks 1212` no head 9dea3c61 (run 47497036587, `headSha` conferido, `conclusion: success`): suíte 10/10, bateria (passos, python 3.14, verificações longas), instalação, teto de pulados e catraca (conferência) verdes; só `bateria (espera parecer)` pendente, à espera do parecer. Shellcheck do shell tocado vale pelo CI.

## Parecer
Aprovado. A conferência de lugar passa a valer igual no ensaio e na rodada real, por uma função só, sem mudar a ordem da rodada real; o teste novo falha na base e passa no head, e cada guarda do diff tem mutante declarado com teste de comportamento.
