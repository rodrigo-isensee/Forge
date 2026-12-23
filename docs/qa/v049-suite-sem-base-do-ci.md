---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-suite-sem-base-do-ci
commit: 5c998fe55eabf1bdf10785c1bf19c0ffdb20b263
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-23
---
# QA: v049, executor da suíte sem a base do CI (E1.3515, PR 1687)

## Parecer
Aprovado, sem achados. No head, o teste lançado pelo executor não recebe `GITHUB_BASE_REF`; na base, recebia. As outras `GITHUB_*` seguem chegando.

- ci: 5c998fe55eabf1bdf10785c1bf19c0ffdb20b263 verde

**Há afrouxamento real: não.** Nenhuma asserção, trava, teto ou passo do CI mudou; o diff de teste só acrescenta. O único leitor da variável no ambiente, em `tests/catraca.py`, roda em passo próprio do CI, e o teste dele para a base `main` põe o valor por conta própria.

## Obrigação (cartão SUITE-HERDA-BASE-DO-CI)
| Obrigação | Teste | Resultado | Fronteira protegida |
|---|---|---|---|
| A variável não chega pelo `suite-paralela` | `test_base_do_pr_nao_chega_ao_teste_e_as_outras_do_ci_chegam` | vermelho na base, verde no head | só essa variável sai; `GITHUB_ACTIONS` e `GITHUB_STEP_SUMMARY` chegam |
| A variável não chega pelo `suite-partes` | `test_base_do_pr_nao_chega_ao_teste_pela_suite_em_partes` | vermelho na base, verde no head | segundo executor |
| O teste que define a própria base continua valendo | `test_teste_que_define_a_base_do_pr_ve_o_valor_dele` | verde nos dois (regressão) | valor posto dentro do teste |

## O que o teste recebe, com `GITHUB_BASE_REF=main` no ambiente
Sonda de um teste, fora do repositório, em cópias por `git archive` da base `1976c763d` e do head. Ambiente de fora: `GITHUB_BASE_REF=main`, `GITHUB_HEAD_REF=ramo`, `GITHUB_ACTIONS=true`.

| Código | Executor | `GITHUB_BASE_REF` | `GITHUB_HEAD_REF` | `GITHUB_ACTIONS` |
|---|---|---|---|---|
| base | `suite-partes.py --modulos` | `main` | `ramo` | `true` |
| base | `suite-paralela.py --medir` | `main` | `ramo` | `true` |
| head | `suite-partes.py --modulos` | ausente | `ramo` | `true` |
| head | `suite-paralela.py --medir` | ausente | `ramo` | `true` |

## Vermelho antes do verde
`GITHUB_BASE_REF=main bin/forge-testes --vermelho 1976c763dbc9ee43b576876c1aa67b26d39461fc --modulos test_suite_paralela`, rc=0:

```
vermelho: base=1976c763dbc9 head=4c3adf977fc8 módulos=test_suite_paralela (restrito por --modulos)
revertidos à base: changelog.d/v049-suite-sem-base-do-ci.md, docs/reviews/v049-suite-sem-base-do-ci.md, scripts/suite-paralela.py
mantidos no HEAD: tests/mutantes/v049-suite-sem-base-do-ci.json, tests/test_suite_paralela.py
tests.test_suite_paralela.Brinquedo.test_base_do_pr_nao_chega_ao_teste_e_as_outras_do_ci_chegam · H=ok · B=falha · prova (asserção)
tests.test_suite_paralela.Brinquedo.test_base_do_pr_nao_chega_ao_teste_pela_suite_em_partes · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=78; prova (asserção)=2
```

O head `4c3adf977` só soma o parecer de review ao código de `5c998fe55`.

## Contagem de testes nas 10 partes do CI
Logs dos jobs `suíte (python 3.12, parte K/10)`. "Antes" é o run do `228d42090`, que tem a mesma árvore da base `1976c763d` (`9cae769c1`).

| Parte | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Antes | 1431 | 953 | 1571 | 871 | 796 | 837 | 1371 | 1294 | 1153 | 1738 | 12015 |
| Head | 1431 | 956 | 1571 | 871 | 796 | 837 | 1371 | 1294 | 1153 | 1738 | 12018 |

A diferença são os 3 testes novos, na parte 2. Nos dois lados há 1 pulado, na parte 5, e o mesmo número de módulos por parte.

## Mutantes
Os dois mutantes de `tests/mutantes/v049-suite-sem-base-do-ci.json` cobrem a única linha de produção do diff (`scripts/suite-paralela.py:533`): um retira a linha, o outro retira todas as `GITHUB_*`. `bin/forge-mutante --cobertura --base 1976c763d` não lista condição sem mutante.

A rodada local não executou (`load1/nproc` acima do teto do semáforo, três tentativas). A prova é o job `mutação (specs do diff)` do CI no head (job 158881975297, sucesso). O log dele dá os dois mutantes como `morreu` em `scripts/suite-paralela.py:533`, com este cabeçalho:

```
apoio de teste no diff: tests/test_suite_paralela.py · todos os mutantes entram
forge-mutante: pedido=v049 rev=3b646b515daa spec=3a1338e830c264de25e896049d559aa04975e7ffa1f1c9cb14ace2ceda5d3671
```

## Não se aplica e não verificado
- Acessibilidade e permissões: n/a, sem tela e sem usuário.
- Fora do executor da suíte, a variável herdada continua visível (`bin/forge-mutante` e `unittest` chamado direto); o cartão não pede essa mudança.
- O efeito num PR real para a `main` só aparece na próxima promoção.
