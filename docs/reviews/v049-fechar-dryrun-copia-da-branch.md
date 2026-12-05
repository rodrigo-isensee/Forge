---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-dryrun-copia-da-branch
commit: edbb5701dbd1f27810a24010aa8e45b985c8a725
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (E1.398, PR 1212, dry-run do forge-fechar na cópia da própria branch)

## Revalidação (rodada 2, E1.409, head edbb5701)
Instância nova do tech-lead (a da rodada 1 encerrou), em cópia de revisão própria (`forge-copia clone --revisao`). Lido só o delta de `forge-check parecer delta`: intervalo `9dea3c61..edbb5701`, no domínio só `tests/test_forge_fechar.py` (os commits `6444774d`, `e64d35a8` e `27a63e56` são os três pareceres); `bin/forge-fechar` sem mudança.

- `test_dry_run_de_outra_copia_segue` ganhou `assertNotIn("null directory", r.stderr)`. Com o M1 (`return 0` trocado por `:`), a função segue com a árvore vazia e o `cd ""` da comparação (`bin/forge-fechar:2009`) escreve `cd: null directory` no stderr (conferido à mão no bash 5.3.9: `x=$(cd "" && pwd -P)` dá `bash: line 1: cd: null directory`, rc=1), mas a comparação falha e o código segue 0; a asserção de rc sozinha deixava o M1 vivo, a de stderr o mata. Teste de comportamento do ramo de falha, não leitura da fonte. M1 provado morto pelo autor (E1.404); mutante não rodado aqui (brief).
- A classe `DryRunNaCopiaDaBranch` foi para antes do `if __name__ == "__main__": unittest.main()`: rodando o arquivo direto, a classe definida depois do `main()` não entrava. Pelo `python3 -m unittest` ela já rodava; a mudança só corrige o ponto de entrada direto.
- Testes afetados no head: `LC_ALL=C.UTF-8 python3 -m unittest tests.test_forge_fechar` → `Ran 73 tests in 56.124s`, `OK`.
- ci: edbb5701dbd1f27810a24010aa8e45b985c8a725 verde
- `gh pr checks 1212` no head edbb5701 (CI run 47500087040, Catraca 47500086986, `headSha` conferido, `conclusion: success`): suíte 10/10, bateria (pareceres, passos, python 3.14, verificações longas, suíte verde falta parecer), instalação, teto de pulados, árvore já provada, catraca e catraca (conferência) verdes; só `bateria (espera parecer)` pendente, à espera do parecer.

Parecer da rodada 2: aprovado. O delta só fortalece o teste do M1 e corrige a posição da classe; nada novo no código de produção.

## Rodada 1 (E1.398, head 9dea3c61)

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
