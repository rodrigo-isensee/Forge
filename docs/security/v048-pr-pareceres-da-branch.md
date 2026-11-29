---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-pr-pareceres-da-branch
commit: 14d80c85205c4154f8ee1cd8ff99a8bc43c1d5d7
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048 E14.150 (volta E14.136 do #978 por delta, de d130edf5 a 14d80c85)

## Gatilhos
Gatilhos: controle do Forge (bin/forge-check, `branch:` do parecer como argumento posicional ao `gh`; bin/forge-testes, mapa do pre-push)

- ci: 14d80c85205c4154f8ee1cd8ff99a8bc43c1d5d7 verde (run 46207670188: suíte 1 a 5, teto de pulados, verificações longas, passos, instalação, python 3.14 e bateria pareceres verdes; as catracas esperam os pareceres)

## Delta lido
`forge-check parecer delta` (intervalo 501d68aa..14d80c85, sem o que veio da develop): no domínio, `bin/forge-check` e `bin/forge-testes`; fora, `tests/test_pr_pareceres_da_branch.py` e `tests/mutantes/v048-pr-pareceres-da-branch-4.json`, que também li porque carregam a prova do A6.
- Merge 2ea63295 (`git show --cc`): o único hunk combinado é o conflito do `FORGE_CHECK` em `bin/forge-testes:167`, que mantém as duas entradas, `test_hooks_desarma_auto` (da develop, #969) e `test_pr_pareceres_da_branch` (da branch). `git diff c6edfe25 14d80c85 -- bin/forge-testes` mostra só a entrada da branch. O `REAPROVEITAM_O_LOTE` veio igual da develop. O merge não trouxe nada fora da resolução.
- A6 do review: `branch_de_trabalho_valida` (`bin/forge-check:1759-1760`) devolve None para `HEAD` antes das outras recusas. Isso a alinha ao `branches_de_trabalho` (`bin/forge-check:1893`). A mudança só adiciona uma recusa; as de hífen inicial, `origin/`, `refs/`, bases do fluxo e `check-ref-format` ficam iguais (linhas 1761-1764), então nenhum nome que era recusado passa a ser aceito. O caso entrou em `tests/test_pr_pareceres_da_branch.py:111` e o mutante M26 morre.

## Achados anteriores
Sem achado aberto da rodada anterior (aprovado em 501d68aa).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodei localmente `tests.test_pr_pareceres_da_branch` (7 testes, OK) e `bin/forge-mutante tests/mutantes/v048-pr-pareceres-da-branch-4.json` (M25 e M26 morreram, rev 14d80c85). O delta não toca workflow, configuração nem dependência, então a varredura de segredos e a de workflows não se aplicam. Nota que não bloqueia e está fora do delta: `FETCH_HEAD` e `ORIG_HEAD` passam pelo `check-ref-format`. São nomes válidos de branch e não começam com hífen, então não viram opção do `gh`. Não há caminho de ataque.
