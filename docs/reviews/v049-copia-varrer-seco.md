---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-varrer-seco
commit: 99639bd3e1b5355b39fe5a5b5d02ee6d5c1f4005
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049, forge-copia varrer --seco (PR #1291, E1.800; review E1.810, revalidação E1.821)

Volta 1. A 1.ª rodada (`9e7154a7`, head `e564db6b`) reprovou por A1: o varrer chegava ao `avaliar()`, que rodava git na cópia sem `core.hooksPath=/dev/null`, e a sonda S1 mostrou um hook da cópia executado numa varredura seca. Esta rodada lê só o delta (H3, `R-REVIEW`).

- delta lido: `forge-check parecer delta` · intervalo `e564db6b..99639bd3` · no domínio `bin/forge-copia`, `tests/mutantes/v049-copia-varrer-seco-3.json`, `tests/test_forge_copia_varrer.py` (1 commit, `99639bd3`)
- ci: 99639bd3e1b5355b39fe5a5b5d02ee6d5c1f4005 verde

`gh pr checks 1291` no head `99639bd3`: passaram as 10 partes da suíte, `instalação (python 3.14)`, `bateria (verificações longas)`, `bateria (python 3.14)`, `bateria (passos)`, `bateria (pareceres)`, `teto de pulados`, `catraca` e `catraca (conferência)`. Só `bateria (espera parecer)` está pendente, à espera deste parecer.

## O que foi conferido no delta
1. **A1 corrigido.** `BLINDADO` (`bin/forge-copia:70`) é o prefixo único: `--no-lazy-fetch`, `--no-optional-locks`, `core.fsmonitor=false`, `core.hooksPath=/dev/null` e `protocol.ext.allow=never`. Ele é usado no `tomado` (:137), no `avaliar` (:380, que faz o fetch do PR mesclado) e no `conferir_entrada` (:460). Os três prefixos diferentes de antes viraram um, e o `--no-lazy-fetch` (git 2.53 aqui) substitui a variável. As outras chamadas de git sem o prefixo rodam no repositório principal ou na cópia que o próprio `clone` acabou de criar, fora do caminho do varrer e do limpar.
2. **Testes do hook plantado.** São três: `test_a7_hook_da_copia_nunca_roda_no_varrer` (a S1 deste review), `..._com_refspec_do_pr` (a S2 da segurança, com `pre-auto-gc` e `post-checkout`) e `..._no_limpar`. Com o `bin/forge-copia` de `e564db6b`, os 3 falharam (a marca foi criada). No head, `python3 -m unittest tests.test_forge_copia_varrer` passou nos 14 testes. O teste confere o comportamento (a marca `pwned` ausente e a linha `sairia 'c1'`, que prova que o fetch rodou), não o texto da fonte.
3. **Mutante novo de `tests/mutantes/v049-copia-varrer-seco-3.json` (a guarda `bin/forge-copia:70`).** Ele tira `core.hooksPath=/dev/null` do `BLINDADO` e tem os 3 testes acima. O `bin/forge-mutante` não rodou porque o semáforo deu a máquina acima do teto (load1/nproc 1.00). Por isso apliquei o `de`→`para` da spec à mão, uma ocorrência, e rodei os 3 testes: os 3 falharam, então o mutante morre. `--cobertura --base e564db6b` não lista guarda sem mutante.
4. **Tamanho e regras.** O delta tem 5 linhas de código líquidas, com um comportamento só. O commit está em Conventional Commits em português e cobre o item do autor. `R-CUSTO` também foi conferido: os testes usam o gh falso.

## Achados
- A2 (recomendado) bin/forge-copia:467 · Na worktree, o escopo local é a config do principal. Com core.hooksPath nele, toda worktree fica por "config fora da lista", com motivo enganoso. Falha segura; vira cartão: na worktree, conferir só o config.worktree (mantido da 1.ª rodada).

## Parecer
**Aprovado** no head `99639bd3e1b5355b39fe5a5b5d02ee6d5c1f4005`. O A1 está fechado: todo git que o varrer e o limpar rodam na cópia passa pelo `BLINDADO`. Os três testes de hook plantado caem no código de `e564db6b` e passam no head, e o mutante da guarda `bin/forge-copia:70` morre. O CI do head está verde. A2 segue recomendado e vira cartão depois do merge.
