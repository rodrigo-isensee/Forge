---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-conformidade-atualizar-help
commit: 7096e2a5067ad8442c413c3d301ba7b1dd002d18
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049 conformidade, ajuda do atualizar (PR 1534, E1.2400, revalidação)

- ci: 7096e2a5067ad8442c413c3d301ba7b1dd002d18 verde

`gh pr checks 1534` no head 7096e2a5: verde fora `bateria (pareceres)`, `bateria` e `catraca` (espera do parecer e do rótulo): suíte 10/10 (python 3.12), `mutação (specs do diff)`, `mutação (lista das specs)`, instalação, teto de pulados e `catraca (conferência)` passaram. O `catraca` de 3s em falha é o check exigido que espera o rótulo do dono, fora do que se confere.

## Escopo (delta 2637561e..7096e2a5, `forge-check parecer delta`)
Domínio: `hooks/conformidade.py` (+`escritas` em `atualizacao`, condição `escritas[:1] == palavras[:1] and so_ajuda_da_atualizacao(palavras)`), `tests/test_conformidade_verde.py` (+7 formas em `ATUALIZACAO_AINDA_RECUSADA`, mínimo 13 para 20), spec de mutantes (M1 ajustado ao trecho novo, M7 e M8 novos) e fragmento de changelog. Obrigação: a ajuda só passa escrita sem lançador; atrás de `env`, `nohup` e `xargs` (inclusive o `-I --help`, `-I-h`, `-i--help`, `--replace=--help`, que trocam a ajuda pela entrada) a recusa segue (`R-CONFORMIDADE`).

## Vermelho antes do verde
`bin/forge-testes --vermelho 2637561e06ea17f4f0a1692af5ac1c6b5489837d --modulos test_conformidade_verde` (rc=0), fim da saída:
`contagem: não prova (passa na base)=48; prova (asserção)=1`
A prova por asserção é `AjudaDaAtualizacao.test_atualizar_e_voltar_versao_seguem_recusados`: sem o `fix`, as 7 formas novas passam pela guarda; nenhum teste cai no head. Os demais passam na base de propósito (guardas de que nada afrouxa).

## Mutantes
`bin/forge-mutante tests/mutantes/v049-conformidade-atualizar-help.json --base 2637561e...` recusou por carga e nada foi executado: `o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima` (`base=2637561e06ea17f4f0a1692af5ac1c6b5489837d mb=2637561e06ea17f4f0a1692af5ac1c6b5489837d rev=7096e2a5067ad8442c413c3d301ba7b1dd002d18`). Vale o job do CI do head, `mutação (specs do diff) (tests/mutantes/v049-conformidade-atualizar-help.json)`: pass (39s, run 49637275637, headSha 7096e2a5). Conferi a lista contra o diff: a única linha de guarda nova é a condição de `atualizacao`; M7 tira o `escritas[:1] == palavras[:1]` e M8 tira o operando `so_ajuda_da_atualizacao`, cada um com o teste de recusa que deve cair; M1 aponta o trecho novo.

## Janela de carga
cgroup sem `cpu.pressure`; `cpu.stat` no fim da rodada: `usage_usec 293732038876`, `nr_periods 1157766`. Sem rodada de E2E.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A ajuda atrás de `xargs -I`/`-i`/`--replace` segue recusada (S1, S2 e variantes) | `AjudaDaAtualizacao.test_atualizar_e_voltar_versao_seguem_recusados` (5 formas, mínimo afirmado 20) | lançador que troca a ajuda pela entrada | passou (vermelho na base) |
| `env` e `nohup` com a ajuda seguem recusados | mesmo teste (2 formas) | envolvedor | passou |
| A ajuda sozinha ainda passa | `AjudaDaAtualizacao.test_so_a_ajuda_passa` | ajuda sozinha | passou (suíte 10/10 no CI) |
| Condição nova guardada | M7 e M8 | operando `escritas` e operando da ajuda | morreram no CI |

## Observações sem bloqueio
Sem bugs. O que o QA não relê fora do delta (os 6 mutantes da 1.ª rodada e os testes anteriores) segue como no parecer de 2637561e e rodou verde no CI do head.
