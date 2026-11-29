---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-pr-pareceres-da-branch
commit: 14d80c85205c4154f8ee1cd8ff99a8bc43c1d5d7
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048, FORGE-CHECK-PARECER-POR-BRANCH (E14.69), volta 2 (E14.148)

Revalidação do delta da volta E14.136 do PR #978 (d130edf5..14d80c85: merge da develop c6edfe25 com o conflito de `bin/forge-testes` resolvido e o A6 do review). Delta lido: `forge-check parecer delta docs/reviews/v048-pr-pareceres-da-branch.md` deu `intervalo: 501d68aa..14d80c85`, `escopo: sem o que veio da base (develop)`, no domínio `bin/forge-check`, `bin/forge-testes`, `tests/mutantes/v048-pr-pareceres-da-branch-4.json` e `tests/test_pr_pareceres_da_branch.py`; li os quatro diffs.

- ci: 14d80c85205c4154f8ee1cd8ff99a8bc43c1d5d7 verde

## Conferência do delta
- **Conflito de `bin/forge-testes` (resolvido sem perda):** o diff por palavra contra a develop (c6edfe25) só acrescenta `test_pr_pareceres_da_branch` ao fim da tupla `FORGE_CHECK`; contra o pai da branch (d130edf5) só acrescenta `test_hooks_desarma_auto` em `FORGE_CHECK` e em `REAPROVEITAM_O_LOTE`, as entradas do #969. A união dos nomes `test_*` dos dois pais é igual à do merge (nenhum perdido, nenhum novo). `tests.test_testes_tocados.MapaDoForgeCheck` OK.
- **A6 (resolvido):** `branch_de_trabalho_valida` (bin/forge-check:1759) recusa `HEAD` antes do `check-ref-format`, como o `branches_de_trabalho`; o docstring diz o motivo. `test_branch_de_nome_invalido_fica_com_a_regra_de_hoje` ganha o subteste `HEAD` (o caso válido segue no mesmo teste). M26 em `-4.json` (a spec passa a 2 mutantes, abaixo de 8) troca a guarda por `if False:` e morre.

## Parecer
Aprovado. O merge preserva as entradas das duas linhas do mapa e o A6 deixa as duas regras de nome iguais, só estreitando o que vira branch; sem escopo extra.

Verificadores rodados à mão no 14d80c85: `bin/forge-mutante --processos 1 --ids M26 tests/mutantes/v048-pr-pareceres-da-branch-4.json`, M26 morreu (bin/forge-check:1759); `bin/forge-mutante --cobertura --base d130edf5` rc=0, com a linha 1759 coberta por M26; `tests.test_pr_pareceres_da_branch` e `tests.test_testes_tocados.MapaDoForgeCheck`, 10 testes OK (ambiente limpo).

CI do head 14d80c85 (run 46207670188): suíte partes 1/5 a 5/5, teto de pulados, bateria (passos), (python 3.14), (verificações longas), (espera parecer), (pareceres), instalação e árvore já provada na develop verdes. `catraca` e `catraca (conferência)` (run 46207670186) falham por `R-CONFORMIDADE: mudança em bin/forge-check`, que espera o rótulo `afrouxa-regra` do dono, fora da conta.
