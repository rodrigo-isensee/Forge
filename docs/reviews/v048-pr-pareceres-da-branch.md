---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-pr-pareceres-da-branch
commit: 501d68aa964687611cf48d567a276e9b22224f9d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048, FORGE-CHECK-PARECER-POR-BRANCH (E14.69), volta 1 (E14.94)

Revalidação do delta b171fa4e..501d68aa (PR #978 em rascunho). Delta lido: `forge-check parecer delta docs/reviews/v048-pr-pareceres-da-branch.md` deu `revalida: sim (este parecer barrou: o último parecer não é aprovado)`; li o diff de `bin/forge-check`, `bin/forge-testes`, `tests/test_meta85_revalida.py`, `tests/test_pr_pareceres_da_branch.py` e as specs de mutantes tocadas.

- ci: 501d68aa964687611cf48d567a276e9b22224f9d verde

## Achados
- A6 (recomendado) bin/forge-check:1759 · branch_de_trabalho_valida aceita `HEAD` (check-ref-format passa em refs/heads/HEAD), que branches_de_trabalho exclui; incluir "HEAD" na recusa deixa as duas regras iguais

## Conferência dos achados da 1.ª rodada
- **A1 (resolvido):** `parecer_delta` (bin/forge-check:4223) passa a mesma `branch_do_pr` ao `base_sem_flag_do_pr`; o pr e o revalida voltam à fonte única do A1 E34.10. A expectativa de `tests/test_meta85_revalida.py:81` não afrouxou: o caso antigo (HEAD solto, código da develop, pr que barra e revalida pelo diff literal) segue igual no parecer sem `branch:`, que é a regra de antes; o caso com `branch:` único virou teste próprio (`test_head_solto_com_a_branch_dos_pareceres_simula_a_base_como_o_pr`), o comportamento do E14.60 aceito na 1.ª rodada. M23 morre se o delta voltar ao `None`; M33 (v0478) segue morrendo pela linha nova.
- **A2 (resolvido):** `test_pr_pareceres_da_branch` está na tupla `FORGE_CHECK` (bin/forge-testes:167); `MapaDoForgeCheck` OK local e partes 1/5 e 2/5 verdes no CI.
- **A3 (resolvido):** `branches_de_trabalho` é a leitura única do for-each-ref para `branch_do_sha` e `branch_do_pr`; equivalência conferida: git que falha ou sem sha dá None, duas branches dão None, nenhuma vai aos pareceres, uma é a dela.
- **A4 (resolvido):** a recomputação sem efeito saiu do caminho sem base; a branch vem do `branch_do_pr` da linha 1692 (M56 do lote-l08 realinhado, morre).
- **A5 / A2 da segurança (resolvido no que pedia):** `branch_de_trabalho_valida` recusa hífen inicial, `origin/`, `refs/`, base do fluxo e o que o `git check-ref-format` recusa; o argumento ao git começa por `refs/heads/`, sem injeção de opção. Teste com subtestes para os seis nomes e o caso válido; M18 a M20 e M9 morrem. O `HEAD` que escapa é o A6, sem gatilho provado.
- **Recomendados:** linha morta removida; M5 e M12 agora afirmam o `None` por valor (o `para` devolve uma branch, não exceção); contagem de testes conferida (21 testes OK nos três módulos tocados).

## Parecer
Aprovado. O delta faz o que os achados pediam, sem escopo extra, e o portão não afrouxa: a única expectativa mudada mantém a regra antiga coberta pelo caso sem `branch:`, e o filtro novo de nome só estreita o que vira branch.

Verificadores rodados à mão no 501d68aa: `bin/forge-mutante --cobertura --base b171fa4e` rc=0 (toda guarda mudada com mutante declarado, a apagada isenta com motivo); M1 a M25 das quatro specs do pedido, M33 da v0478 e M56 do lote-l08, todos mortos (1 processo); `tests.test_pr_pareceres_da_branch`, `tests.test_meta85_revalida` e `tests.test_testes_tocados.MapaDoForgeCheck`, 21 testes OK.

CI do head 501d68aa (run 46190770247): suíte partes 1/5 a 5/5, bateria (passos), (python 3.14), (verificações longas) e instalação verdes. `bateria (pareceres)` espera este parecer; `catraca` e `catraca (conferência)` (run 46190846829) esperam o rótulo `afrouxa-regra` do dono pelo R-CONFORMIDADE (mudança em bin/forge-check), fora da conta.
