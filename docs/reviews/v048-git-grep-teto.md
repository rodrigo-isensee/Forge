---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-git-grep-teto
commit: ba74f871906f1a97883b12f973b1bab590d50acf
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-03
---
# Review: v048 (E14.1496, PR 1150, E14.1473 teto de 5 s do git grep)

1.ª rodada, head ba74f871 sobre a develop em 800ed5e4 (1 commit, `fix(forge-check)`).

## CI
- ci: ba74f871906f1a97883b12f973b1bab590d50acf verde

`gh pr checks 1150`: todos `pass` no head (runs 47116568795 e 47118711323, `headSha` ba74f871), as 10 partes da suíte, a instalação, o teto de pulados, `catraca` e `catraca (conferência)`; o rótulo `afrouxa-regra` está no PR (bin/forge-check é controle). Suíte não rerrodada.

## O que li
- `bin/forge-check`: `versoes_que_citam` (corte `GREP_DIRETO_ATE = 50`), `lote_do_git`, `blobs_das_pastas`, `subcomando_do_git` e a mensagem de tempo esgotado em `main`.
- `tests/test_forge_check_versoes_citam.py` (18 testes), as 3 specs `tests/mutantes/v048-git-grep-teto*.json`, a guarda do `rev-list` que falha reescrita em `tests/mutantes/v048-entrega-pareceres-certos-6.json` (o trecho mudou de forma, a guarda é a mesma), `bin/forge-testes` (módulo novo em `FORGE_CHECK`), `tests/apoio_volta_unica.py` e a prova em `tests/provas/v0479-corpus-custo.md`.

## Conferência
- Correção: o filtro por blob é um superconjunto do grep (`-F` sem quebra de linha: o padrão em alguma linha equivale ao `in` sobre o blob; `--all-match` pede os dois), e o grep final, restrito a `:(literal)` dos caminhos que citam, é o mesmo oráculo de antes: mesma saída e mesma ordem. Pathspec com `/` final não casa arquivo (sonda abaixo), então ignorar a pasta que é arquivo segue o grep. Gitlink fora, como o grep. Tamanho do hash pelo id (SHA-1 e SHA-256). Falha fechada (2) no `rev-list`, no `--batch-check` e no lote fora do pedido.
- Equivalência no histórico real: comparei a função nova com o grep antigo (sem teto) com as 4 pastas juntas e cada uma: a 60 commits, 3 branches reais e a `v048` (até 48.501 versões), e a 250 commits, as 3 branches reais; 35 casos IGUAL, nenhum diferente. Tempo a 250 commits, 4 pastas, máquina carregada: 42,7 a 56,0 s no grep antigo e 1,6 a 2,9 s no novo.
- Sonda: `git grep ... HEAD -- docs/reviews/` com `docs/reviews` arquivo dá rc=1; sem a barra, casa (o comentário do autor procede).
- Testes do item: `python3 -m unittest tests.test_forge_check_versoes_citam`: 18 testes, OK.
- Mutantes: `bin/forge-mutante --processos 1` nas 3 specs `tests/mutantes/v048-git-grep-teto*.json` e em `tests/mutantes/v048-entrega-pareceres-certos-6.json`: 31 mortos (23 e 8), nenhum sobrevivente; `--cobertura --base 800ed5e4`: toda guarda mudada coberta (só a nota `spec editada` da spec reescrita, esperada).
- Tamanho (H1): cerca de 90 linhas em `bin/forge-check`, dentro das 150; um comportamento.
- Custo do corpus: +960 passos (+0,014%), subprocessos iguais, dentro da alçada do time (até +0,5%); a prova registra a alternativa sempre ligada (+536736 passos) e por que o corte em 50 a evita. Conferido.
- Changelog: fragmento `changelog.d/v048-git-grep-teto.md` presente.

## Achados
- A1 (recomendado) bin/forge-check:3601 · o grep final ainda percorre todas as árvores e cresce com os caminhos que citam: com a branch `v048` a 250 commits esgotou os 5 s. Como o `in` sobre o blob já equivale ao `-F`, o `<commit>:<caminho>` pode sair do mapa (fora modo 120000), sem o grep.
- A2 (recomendado) bin/forge-check:3651 · a pilha refaz a mesma subárvore em cada commit (a pasta igual em 230 commits é percorrida 230 vezes); guardar por árvore a lista (caminho relativo, blob) corta esse laço em Python.

## Sondas

## Parecer
Aprovado. Faz o que o E14.1473 pede (mesma saída do grep, sem esgotar os 5 s na leva longa, corpus no grep direto), com falha fechada, testes do ramo de falha de cada guarda, 31 mutantes mortos e CI verde no head. A1 e A2 são melhoria de custo, não defeito: as branches reais do Forge (`melhoria/<slug>`) ficaram bem abaixo do teto na sonda; viram cartão depois do merge. Pendência do autor citada no brief (log do pronto sem a linha `head=`) não é do review.
