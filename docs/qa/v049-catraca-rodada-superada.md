---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-rodada-superada
commit: 8d1d24b0d206fa3b61b3c77f77ed2a2de925a55e
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-27
---
# QA: rodada superada da catraca não deixa o PR vermelho (v049 E1.4144, PR 1845)

Aprovado. A rodada superada deixa de ficar vermelha quando o head não tem `catraca` verde, e não encontrei caminho em que ela emita o check exigido.

- ci: 8d1d24b0d206fa3b61b3c77f77ed2a2de925a55e verde

`gh pr checks 1845`: todos concluídos em `pass` ou `skipping`, fora os de espera (`bateria (espera parecer)` e `catraca (espera rótulo)`, pendentes por desenho). A suíte e a mutação são as do CI (check-run `mutação (specs do diff)` da spec `tests/mutantes/v049-catraca-rodada-superada.json`: `pass`). Não rodei mutantes à mão, e o log do job não foi lido (o destino do log é negado pelo sandbox).

afrouxamento real: não. A superada nunca sai com o nome `catraca`, e só deixa de ficar vermelha quando o último `catraca` do head não é verde: o exigido segue faltando ou vermelho. No mesmo PR as rodadas são em série. Resíduo teórico, não exercitado: dois PRs da mesma branch de origem rodam em paralelo, e um verde do outro PR nascido entre a leitura e o fim da superada já não é coberto por um vermelho; a ordem de término já permitia esse resultado antes.

## Achados

- A1 (recomendado) tests/test_catraca_rodada_superada.py:21 · o `gh` falso ignora o `--jq`, então o filtro do último `catraca` (app e ordem por `started_at`) não tem teste no diff; conferido à mão com `jq` real e correto neste head.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Rodada velha não deixa o PR vermelho sem `catraca` verde | CT-01, CT-02 | nenhum `catraca`, falha, cancelado | passou |
| A barreira continua: verde, neutro, pulado ou em andamento | CT-03 | conclusão vazia (em andamento) | passou |
| Consulta que falha fica vermelha | CT-04 | falha das duas consultas | passou |
| A rodada que vale não muda | CT-05 | run de outro ramo ou de fork | passou |
| Duas rodadas quase juntas | CT-06 | ordem por `started_at` | passou |
| A superada não apaga nem acende o amarelo | CT-07 | sinal antigo aceso | passou |

## Cenários e resultado real

Testes do PR e da espera, no head: `python3 -m unittest tests.test_catraca_rodada_superada tests.test_espera_amarela` deu `Ran 24 tests` e `OK`.

Vermelho antes do verde (`bin/forge-testes --vermelho 899c03fe04a756b113aa6693b7a466869828af98 --modulos test_catraca_rodada_superada`; o prefixo do módulo e da classe nos testes está abreviado em `...`):

```
vermelho: base=899c03fe04a7 head=8d1d24b0d206 módulos=test_catraca_rodada_superada (restrito por --modulos)
revertidos à base: .github/workflows/catraca.yml, changelog.d/v049-catraca-rodada-superada.md
mantidos no HEAD: tests/mutantes/v049-catraca-rodada-superada.json, tests/test_catraca_rodada_superada.py
...test_a_saida_do_job_e_o_nome_do_agregador_levam_o_sufixo · H=ok · B=falha · prova (asserção)
...test_rodada_que_vale_segue_igual_e_nem_le_o_check · H=ok · B=ok · não prova (passa na base)
...test_sem_verde_no_head_sai_com_nome_proprio_e_nunca_como_catraca · H=ok · B=falha · prova (asserção)
...test_verde_em_andamento_ou_api_fora_segue_vermelha · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=2; prova (asserção)=2
```

Os dois que passam na base guardam o que não devia mudar.

Simulação à parte: o `run` do passo, na base e no head, com `gh` falso que aplica o `--jq` real. Coluna "PR": o que o check da rodada mostra com a conferência verde.

| CT | Situação | PR na base | PR no head |
|---|---|---|---|
| 01 | rodada mais nova, head sem `catraca` | `catraca` vermelho | `catraca (rodada superada)` verde; exigido falta |
| 02 | rodada mais nova, último `catraca` falho ou cancelado | `catraca` vermelho | `catraca (rodada superada)` verde; o vermelho anterior segue |
| 03 | rodada mais nova, último verde, neutro, pulado ou em andamento | `catraca` vermelho | `catraca` vermelho |
| 04 | lista de rodadas ou leitura do check falha | `catraca` vermelho | `catraca` vermelho |
| 05 | sem rodada nova (inclui run de outro ramo ou fork) | `catraca` verde | `catraca` verde; nem lê o check |
| 06 | duas mais novas: último `catraca` verde | `catraca` vermelho | `catraca` vermelho |
| 06 | duas mais novas: último em andamento | `catraca` vermelho | `catraca` vermelho |
| 06 | duas mais novas: verde e depois falha | `catraca` vermelho | `catraca (rodada superada)` verde; a falha segue |
| 07 | `espera.yml` sobre o run superado, com ou sem amarelo | nada grava | nada grava |

Outros pontos conferidos:
- Conferência vermelha ou cancelada: o agregador sai vermelho, sem sufixo, como antes.
- Reexecutar só o agregador de uma superada: fica vermelho com o nome `catraca (rodada superada)`, que não é exigido.
- Lista de rodadas vazia com rc 0 (resposta anômala): na base, vermelho; no head, superada se não há verde. O exigido segue faltando.
- `bin/forge-vigiar-ci` lê os mesmos sufixos de espera (a linha `superada=` não entra), e o nome novo não casa com as funções de espera do rótulo do `bin/forge-fechar` como `catraca` pendente.
- Nada foi exercitado no GitHub real: o efeito no ruleset é inferência da leitura do workflow.
