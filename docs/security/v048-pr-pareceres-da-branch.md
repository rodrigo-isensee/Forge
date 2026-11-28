---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-pr-pareceres-da-branch
commit: 501d68aa964687611cf48d567a276e9b22224f9d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048 E14.96 (volta 1 do #978 por delta, de b171fa4e a 501d68aa)

## Gatilhos
Gatilhos: controle do Forge (bin/forge-check, portão de pareceres do `forge-check pr` e `revalida:` do `parecer delta`)

- ci: 501d68aa964687611cf48d567a276e9b22224f9d verde

## Achados

## Sondas

## Delta lido
`forge-check parecer delta` deste parecer: no domínio, `bin/forge-check` e `bin/forge-testes`. Também li `tests/test_meta85_revalida.py` e `tests/test_pr_pareceres_da_branch.py`, que estão fora do domínio mas carregam a mitigação A1 E34.10. Os mutantes não foram relidos (o QA cuida deles).
- `parecer_delta` (`bin/forge-check:4223-4224`) calcula a branch com `branch_do_pr(raiz, campos["pedido"], ate, base)` e a passa ao `base_sem_flag_do_pr`. É a mesma função que o `pr_da_cli` usa (`bin/forge-check:1691-1692`; no modo sem `--base`, a base "develop"). Volta a haver uma fonte só para pr e delta.
- `branch_do_pr` (`bin/forge-check:1725-1734`) passa a ler as branches no sha uma vez só, por `branches_de_trabalho` (`bin/forge-check:1880-1893`). Duas branches no sha ou um git que falha dão None, como antes (falha fechada). `branch_do_sha` usa a mesma leitura e mantém o comportamento.
- `branch_de_trabalho_valida` (`bin/forge-check:1755-1762`) recusa um nome com hífen no início, `origin/`, `refs/`, uma base do fluxo e o que o `git check-ref-format refs/heads/<nome>` não aceita. Como o argumento leva o prefixo `refs/heads/`, ele não vira opção do git.
- A linha removida em `pr_da_cli` (sem base) era morta: nesse caminho, `branch` já sai do `branch_do_pr` (linha 1692), que cobre ref e sha como a linha antiga.
- `bin/forge-testes`: `test_pr_pareceres_da_branch` entra no mapa `FORGE_CHECK`.

## Achados anteriores
- A1 (bloqueante): **corrigido.** O `revalida:` usa a mesma `branch_do_pr`. A expectativa do antigo `tests/test_meta85_revalida.py:81` (hoje linha 85) não afrouxou. O caso antigo (HEAD solto sem branch) continua cobrindo a regra de antes: com os pareceres do diff sem `branch:`, o `pr` lê o diff literal e barra (`commit: desatualizado`), e o `revalida:` diz `sim` (linhas 85-89). O caso novo (linhas 91-94) prova que, com o `branch:` único, os dois comandos simulam a base juntos. Os dois comandos nunca divergem porque usam a mesma função. A S1 da rodada anterior, refeita, dá OK no 501d68aa.
- A2 (recomendado): **corrigido.** Refiz a sonda num repositório temporário com HEAD solto e pareceres com `branch:` forjado. `--repo=x/y`, `origin/develop` e `-x` dão `branch_do_pr` None. `melhoria/b` dá `melhoria/b`. Há teste em `tests/test_pr_pareceres_da_branch.py:110-116`.

## Detalhe dos achados
Sem achado novo. Nota de teste, que não bloqueia: os pareceres com dois valores de `branch:` caem na regra de hoje. Isso está provado pela unidade (`branch_dos_pareceres`), mas não pelo par pr × delta de `test_meta85_revalida`. Como as duas pontas chamam a mesma função, não há caminho de divergência.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodei localmente `tests.test_meta85_revalida` e `tests.test_pr_pareceres_da_branch` (18 testes, OK) e a sonda do A2, num repositório temporário fora da árvore. CI do head 501d68aa (run 46190770247): suíte 1 a 5, verificações longas, passos, instalação e python 3.14 verdes. Bateria (pareceres), o agregador bateria (falha só por pareceres) e as catracas esperam os pareceres. O delta não toca workflow, configuração nem dependência, então a varredura de segredos e a de workflows não se aplicam.
