---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-curinga
commit: d54c9a0024acc50389d04c5514386996c4e8adae
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: v049, etapa E1.4353 (PR 1904, o que mudou desde 01400bf89)

- ci: d54c9a0024acc50389d04c5514386996c4e8adae verde

Lido nos check-runs do sha: suíte (10 partes), mutação (lista e 6 specs do diff), instalação, teto de pulados e conferência da catraca verdes. Fora disso, só os portões de parecer e de rótulo.

O delta tem dois testes novos, a spec de mutantes `tests/mutantes/v049-abrir-pr-papel-6.json` reapontada para eles e uma linha no changelog. Nenhum código de produção mudou.

afrouxamento real: não. O hook não mudou neste delta, o teste de custo limitado segue igual e as duas guardas da spec passaram a ser provadas por contagem de preparos e pelo texto entregue ao preparo, sem depender de tempo.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O padrão é preparado uma vez por palavra | `test_o_mesmo_padrao_e_preparado_uma_vez_em_varios_casamentos` | vários nomes para o mesmo padrão | passou |
| Colchete sem fecho chega literal ao preparo | `test_o_colchete_que_nao_fecha_chega_literal_ao_preparo` | colchete aberto, com e sem fecho antes | passou |
| Custo limitado | `test_o_casamento_de_curinga_tem_custo_limitado` | padrões longos | passou |

## Cenários e resultado real

No head, os três testes acima: `Ran 3 tests in 0.805s`, `OK`. Antes de assinar, os dois testes novos rodaram de novo: `Ran 2 tests in 0.062s`, `OK`.

Máquina carregada: 4 processadores, carga de 1 minuto entre 25 e 29 durante as rodadas.

As cinco rodadas de cada troca, abaixo, são de outra instância deste papel, na mesma etapa.

**Sem o preparo guardado (troca da spec aplicada à mão em cópia descartável), cinco rodadas seguidas do teste novo:** as cinco saíram com `FAILED (failures=2)`, com `3 != 1` no casamento por nome e `47 != 1` na lista.

**Sem o colchete literal (idem), cinco rodadas seguidas:** as cinco saíram com `FAILED (failures=2)`, com o colchete aberto presente nos dois padrões entregues ao preparo.

**Mutação:** a ferramenta local recusa por carga; vale o CI do sha, em que o check da spec `v049-abrir-pr-papel-6.json` está verde.
