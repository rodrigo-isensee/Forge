---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-arvore
commit: 38656bb603d5d8a88918ac0edba5cbfd65ba878f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049-mutante-arvore (PR 1177, E1.201)

Revalidação (H3, R-REVIEW) do review de código no head 38656bb6, só pelo delta ee59089e..38656bb6 (volta 1, depois das reprovações da segurança e do QA no ee59089e). Quem revisa é outra instância, não a do autor. Delta lido com `forge-check parecer delta docs/reviews/v049-mutante-arvore.md` (revalida: sim; `bin/forge-abrir-pr` mudou depois do parecer). Ele traz o `bin/forge-abrir-pr:58` (1 linha), `tests/test_forge_abrir_pr.py` (1 teste com S2 e S3), `tests/test_forge_mutante.py` (1 teste com S1 a S3), o AT11 em `tests/mutantes/v049-mutante-arvore-2.json` e uma linha em `changelog.d/v049-mutante-arvore.md`. Os pareceres de QA e de segurança no delta são de outros papéis e ficaram fora desta leitura.

- ci: 38656bb603d5d8a88918ac0edba5cbfd65ba878f verde
- ci, detalhe: `gh pr checks 1177` rc 0. Os runs 47297787620 e 47297854362 têm `headSha` 38656bb6 e conclusão `success`: as 10 partes da suíte, passos, verificações longas, python 3.14, instalação, teto de pulados e `catraca (conferência)` em `pass`.
- testes do delta: rodei `python3 -m unittest tests.test_forge_abrir_pr.AbrirPr.test_spec_quebrada_no_commit_e_mexida_so_na_arvore_sai_1_sem_gh tests.test_forge_mutante.Conferir.test_rev_head_le_a_spec_quebrada_do_commit_mesmo_corrigida_ou_apagada_na_arvore`: 2 testes OK.
- mutantes: `bin/forge-mutante tests/mutantes/v049-mutante-arvore-2.json --base ee59089e` saiu rc 0, com AT9, AT10 e AT11 mortos (o AT11 em `bin/forge-abrir-pr:58`). `bin/forge-mutante --cobertura --base ee59089e` também saiu rc 0. A carga ficou abaixo de 8 nas duas conferências (5,07 e 6,13).

## O delta
- `bin/forge-abrir-pr:58`: agora o portão chama `--conferir --base mb --rev HEAD` e julga as specs do commit que vai no PR, não as da árvore de trabalho. Isso resolve o A1 (recomendado) da 1.ª rodada na parte do código. O docstring "no HEAD" em `scripts/varredura-divida.py:69`, fora do delta, segue no cartão que saiu daquele achado.
- O AT11 tira o `--rev HEAD`, e o teste novo do `forge-abrir-pr` o mata nos dois ramos. S2: a spec corrigida só na árvore passaria. S3: a spec apagada só na árvore sairia da lista. Nos dois casos o teste exige rc 1, a linha `aparece 0 vezes` e nenhuma chamada ao `gh`. O mutante é testado pelo comportamento, não pela leitura do texto da fonte.
- O teste do `forge-mutante` prova as mesmas três sondas no `--rev HEAD` direto. Cada subteste restaura `tests` com `git checkout`, então um caso não contamina o próximo.
- O texto do changelog bate com o que mudou. Os 3 commits seguem Conventional Commits em português, com escopo e etapa.

## Parecer
Aprovado. O delta faz o que a volta pedia, nem mais nem menos: uma linha de código, que é uma guarda com mutante próprio, morto por teste de comportamento do ramo de falha. O CI do head está todo verde. Não há bloqueante novo.
