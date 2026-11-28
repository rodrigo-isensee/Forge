---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-pr-pareceres-da-branch
commit: b171fa4e2e664cf7a4b730da78e83d3ff8bcef2b
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048, FORGE-CHECK-PARECER-POR-BRANCH (E14.69)

1ª rodada completa no head b171fa4e (base develop adc1d8b0, PR #978 em rascunho). Diff lido inteiro: `bin/forge-check` (`branch_do_pr`, `branch_dos_pareceres` e as duas chamadas no `pr_da_cli`), o fragmento `changelog.d/v048-pr-pareceres-da-branch.md`, `tests/test_pr_pareceres_da_branch.py`, as três specs novas e as duas realinhadas.

## Achados
- A1 (bloqueante) bin/forge-check:1692 · no HEAD solto o branch_do_pr dá a base develop ao pr, mas o revalida do parecer delta (bin/forge-check:4206) segue com base_sem_flag_do_pr sem branch e lê o diff literal; a fonte única pr × delta (A1 E34.10) diverge e tests/test_meta85_revalida.py:81 fica vermelho
- A2 (bloqueante) bin/forge-testes:167 · o módulo novo tests/test_pr_pareceres_da_branch.py usa o forge-check e não entrou no mapa FORGE_CHECK; tests/test_testes_tocados.py:987 falha no CI (parte 1/5) e local; sem ele o --listar não aponta o teste do item
- A3 (recomendado) bin/forge-check:1734 · branch_do_pr repete o for-each-ref e o filtro de HEAD e bases que branch_do_sha já faz; uma leitura só (branch_do_sha devolvendo as branches de trabalho) tira a regra duplicada
- A4 (recomendado) bin/forge-check:1705 · no caminho sem base, a branch já vem do branch_do_pr da linha 1692; a recomputação por branch_da_ref/branch_do_sha ficou sem efeito e pode sair
- A5 (recomendado) bin/forge-check:1754 · o branch: tirado do texto do parecer não passa por validação de nome antes de ir ao gh como argumento posicional; o mesmo A2 da segurança, citado sem refazer

## Sondas
- S1 · python3 -m unittest tests.test_meta85_revalida.RevalidaSoQuemBarrou.test_fora_da_branch_de_trabalho_revalida_pelo_diff_literal · espera: OK (como na develop adc1d8b0) · obtido: FAIL no b171fa4e, o pr sem `docs/reviews/p1.md: commit: desatualizado`
- S2 · python3 -m unittest tests.test_testes_tocados.MapaDoForgeCheck.test_mapa_lista_todo_modulo_que_usa_o_forge_check · espera: OK · obtido: FAIL, faltam no mapa FORGE_CHECK ['test_pr_pareceres_da_branch']

## Parecer
Reprovado. O núcleo está certo e no escopo do E14.60: a branch da ref e a única branch no sha seguem antes dos pareceres; duas branches de trabalho no sha, o git que falha, `branch:` duplo, vazio ou de base do fluxo e a falta da base caem na falha fechada de antes (o `None`, o mais recente do pedido). O parecer da própria branch segue exigido (`test_parecer_da_propria_branch_desatualizado_ainda_reprova`), e o filtro por branch é mais estreito que a regra anterior, então o portão não afrouxa. As duas specs antigas (M55 do lote-l08, M1 da v047) só trocam o `de` para a linha nova; o `para` do M1 da v047 acompanha o `de` mantendo a mesma mutação (`is None` → `is not None`), e os dois morrem no b171fa4e.

O que reprova são dois defeitos provados pelo CI do próprio head (run 46185427575):
- **A1** (o mesmo A1 da segurança): o comportamento novo no HEAD solto muda a base do `pr` e não a do `revalida:`, que a docstring de `base_sem_flag_do_pr` (bin/forge-check:1657) declara fonte única dos dois. Sugestão: o `revalida_do_parecer` (bin/forge-check:4206) passar a branch de `branch_do_pr` ao `base_sem_flag_do_pr`, e o teste da linha 81 virar o caso novo (HEAD solto com o `branch:` único dos pareceres simula a develop nos dois), com o caso antigo mantido para o HEAD solto sem pareceres no diff. Mudar a expectativa de um teste de achado de segurança pede o destaque no PR.
- **A2**: incluir `test_pr_pareceres_da_branch` na tupla `FORGE_CHECK` de `bin/forge-testes`.

CI do head b171fa4e: `suíte (python 3.12, parte 1/5)` e `parte 2/5` vermelhas (as falhas das S2 e S1); `catraca (conferência)` espera o rótulo do R-CONFORMIDADE (bin/forge-check), fora da conta. Sem CI verde, não aprova (PARECER-LE-O-CI).

Verificadores rodados à mão no b171fa4e: `bin/forge-mutante --cobertura --base adc1d8b0` (rc=0, toda condição mudada com mutante declarado); M1 a M17 das três specs novas, M55 do lote-l08 e M1 da v047, todos mortos (1 processo); `tests.test_pr_pareceres_da_branch` com os dois testes das specs realinhadas, 8 testes OK. Tamanho: 35 linhas de código em `bin/forge-check`, dentro do H1.
