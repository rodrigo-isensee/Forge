---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-teste-publicacoes-teto
commit: 71405618f134bad60c5c2a3bfa758f023b0a3a16
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-25
---
# QA: v052, teto do teste das publicações do PR (E900.169, PR 1761)

Aprovado. Afrouxamento real: não.

- ci: 71405618f134bad60c5c2a3bfa758f023b0a3a16 verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A classe passa com a máquina carregada | CT-1 e CT-2 | teto de 180 s | passou |
| Um passo que trave ainda reprova | CT-3 | tempo esgotado | passou |
| Casos e asserções seguem todos lá | CT-4 | n/a | passou |
| O diff não muda guarda que peça mutante | CT-5 | n/a | passou |

## Cenários e resultado real
**CT-1, classe `PublicacoesDoPr` no head.** `python3 -m unittest --durations 25 -v test_ci_workflow.PublicacoesDoPr`: 21 testes, `OK`, 72,0 s. Caso mais lento 30,4 s, depois 23,9 s e 11,8 s; folga de 5,9 vezes sobre os 180 s. Janela de carga (cota de 4 CPUs, `cpu.stat` do cgroup, início e fim): `usage_usec` 28666560335 e 28956328900; `nr_periods` 78952 e 79676; `nr_throttled` 64443 e 65167. Todos os períodos da janela foram estrangulados: a máquina estava carregada.

**CT-2, vermelho antes do verde sob carga forçada.** Os dois casos mais lentos, presos a 1 CPU disputada com 3 laços de CPU, em cópias exportadas da base e do head:

| Caso | Base `26f5673e` (60 s) | Head `71405618` (180 s) |
|---|---|---|
| 295 commits, lista inteira do git | `ok=False 60.4s`, `timed out after 60 seconds` | `ok=True 113.2s` |
| 249 commits com o head na lista | `ok=False 60.1s`, `timed out after 60 seconds` | `ok=True 106.8s` |

Nessa carga a folga cai para 1,6 vez. O `forge-testes --vermelho` não se aplica: a mudança está no próprio módulo de teste.

**CT-3, passo travado.** Teto baixado para 5 s só na sonda. Com o `gh` falso normal o caso passou em 0,5 s; com o `gh` falso parado 20 s, reprovou aos 5,0 s com `TimeoutExpired`. Os 180 s inteiros não foram esperados. O passo real do CI tem limite próprio de job, que o diff não toca.

**CT-4, casos e asserções.** Comparação por árvore sintática entre base e head: 77 testes no arquivo nos dois, 21 na classe nos dois, 185 chamadas `assert*` nos dois, nenhuma função removida ou nova. O único corpo de método diferente é `PublicacoesDoPr.rodar` (o `timeout`). Fora dele mudam o `GH_DO_MUNDO` (só a linha de partida) e a constante nova.

**CT-5, mutantes.** O diff muda `tests/test_ci_workflow.py` e um fragmento de changelog: só o tempo limite e a partida de um programa falso, sem guarda de produção. `bin/forge-mutante --cobertura --base 26f5673e6b9ba7a8009387e9b75b5b758bf0036b`: `rc=0`, nenhuma condição sem mutante:

```
base=26f5673e6b9ba7a8009387e9b75b5b758bf0036b mb=26f5673e6b9ba7a8009387e9b75b5b758bf0036b rev=7aa9ff2f86902d7e547f5fb6a09055002f4f19e6
```

## Comparação com a develop
A develop andou desde a base do PR sem tocar `tests/test_ci_workflow.py` nem `.github/workflows/ci.yml`, e a junção em memória não deu conflito. O que o teto maior deixa de acusar é uma lentidão do teste entre 60 e 180 s; nenhuma obrigação pede essa medida, e a trava continua reprovando (CT-3). Não há afrouxamento de guarda, caso ou asserção.

## Limites
A suíte inteira e a mutação ficam com o CI do head. O `forge-check pr --previo` não foi rodado, por ordem.
