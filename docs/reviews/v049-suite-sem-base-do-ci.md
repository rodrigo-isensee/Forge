---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-suite-sem-base-do-ci
commit: 5c998fe55eabf1bdf10785c1bf19c0ffdb20b263
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: v049, executor da suíte sem a base do CI (E1.3513, PR 1687)

## Parecer
Aprovado, sem achados. O código faz só o que o cartão pede: uma linha em `lancar` (`scripts/suite-paralela.py:533`) tira `GITHUB_BASE_REF` do ambiente de cada processo da suíte. O `suite-partes` chama a mesma função, então os dois executores ficam cobertos sem cópia da regra.

- ci: 5c998fe55eabf1bdf10785c1bf19c0ffdb20b263 verde

Fora da linha acima só estava pendente `bateria (espera parecer)`, que depende deste parecer.

## Afrouxamento real: não
Nenhuma asserção, trava, teto ou passo do CI mudou. A catraca roda em passo próprio do CI, fora do executor da suíte, e continua recebendo a variável.

## Algum teste passou a não provar nada? Não
Busca por `BASE_REF` em `tests/`, `scripts/`, `bin/`, `hooks/`, `.githooks/` e `.github/`:

- O único código que lê `GITHUB_BASE_REF` do ambiente é `tests/catraca.py:2045`, e só compara o valor com `main`. Sem a variável, o resultado é o mesmo de um PR para a `develop` ou a `homolog`; só o PR para a `main` muda.
- O ramo `main` segue provado: `test_api_sem_o_pr_atual_decide_pela_base_do_actions` (classe `ListaDaMain`, `tests/test_catraca.py`) põe a variável por conta própria, com `main` (rc 1) e com `develop` (rc 0). Rodei a classe com `GITHUB_BASE_REF=main` e sem a variável: 13 testes, OK nas duas.
- `scripts/arvore-testada.py:77` e os passos do workflow leem `BASE_REF`, outra variável, que o diff não toca.
- Nenhum teste pula ou muda de ramo por causa da variável herdada.

## Outros caminhos que rodam testes
- O `forge-mutante` ainda repassa a variável aos testes, sem efeito hoje: o job de mutação do PR só recebe specs quando a base é `develop` (`ci.yml`, job `mutacao-lista`).
- Os passos com `unittest` direto no `ci.yml` rodam classes de `tests.test_forge`, e esse módulo não lê a variável.

## Testes e mutantes
- Os três testes novos passaram aqui, rodados com `GITHUB_BASE_REF=main` no ambiente de fora.
- Mutação no CI do head: morreram os dois mutantes de `tests/mutantes/v049-suite-sem-base-do-ci.json`, um que retira a linha e outro que tira todas as `GITHUB_*`.
- `test_teste_que_define_a_base_do_pr_ve_o_valor_dele` já passava na base, como o PR declara; vale como regressão.

## Não verificado
O efeito num PR real para a `main` só aparece na próxima promoção.
