---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-varios-pedidos
commit: a314af89ddccc0363c2180478d913eea5d2931ef
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-09
---
# QA: v049-mutante-varios-pedidos (PR 1366, E1.1209)

- ci: a314af89ddccc0363c2180478d913eea5d2931ef verde

Diff conferido: 9e5c478d..b2c24cd9 (`bin/forge-mutante`, `tests/test_forge_mutante.py`, três specs em `tests/mutantes/`, fragmento). Obrigação: cartão MUTANTE-ENTREGA-DE-VARIOS-PEDIDOS-E-LOG-SHA40 (rodada por pedido, log só, rc pior, id repetido só no mesmo pedido).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Uma rodada por pedido, na ordem, rc pior, log só com `head=` e `rc=` combinado | `Execucao.test_specs_de_pedidos_diferentes_rodam_uma_rodada_por_pedido_num_log_so` | ordem das linhas `pedido=`, rc 1 entre 0 e 1, 2 linhas no log | passou (isolado) e CI verde |
| Pedido sem mutante escolhido não roda rodada vazia (que sairia 2) | `Execucao.test_pedido_sem_mutante_escolhido_nao_roda_rodada_vazia` + M2 da spec nova | `--ids` deixa um pedido vazio | passou (isolado), M2 morreu (log do autor) |
| Id repetido segue recusado no mesmo pedido; em pedidos diferentes passa | `ValidacaoDaSpec.test_id_repetido_so_e_invalido_no_mesmo_pedido` + M1 | mesmo id em x e y; mesmo id em x e x; lista vazia | vermelho na base, passou no head |
| Spec dividida `<pedido>-<n>.json` é do mesmo pedido, e o id colide dentro dele | `ValidacaoDaSpec.test_spec_dividida_do_pedido_com_sufixo_no_nome_e_no_pedido_e_do_mesmo_pedido` + MD14 | sufixo no nome sem o do pedido, e o contrário | vermelho na base, passou no head |
| Spec inválida barra todas antes de rodar | testes existentes de `ValidacaoDaSpec` (teto por spec, objeto inválido) | 17 mutantes; spec não-objeto | passaram na base e no head (não tocados) |

## Recusa retirada: alguma garantia enfraquece?
- Id repetido no mesmo pedido: segue recusado (`validar_specs` agrupa os ids por pedido); a cópia de cada mutante é por rodada (`mkdtemp` em `principal`), então o mesmo id em pedidos diferentes não colide. Provado por M1 e pelo teste.
- Spec inválida: `validar_specs` ainda devolve cedo com os problemas por spec e `main` sai 2 antes de qualquer rodada. Sem mudança.
- rc combinado: `max` de 2 > 1 > 0 sobre as rodadas; o teste cobre 0 e 1 (um `min` daria 0). O `max` nunca recebe sequência vazia: spec tem de 1 a 16 mutantes e `escolher`/`dirigir` já saem 2 sem nenhum mutante escolhido.
- Observação (não bloqueia): uma rodada que sai 2 (árvore mudou, sem vez) não interrompe as seguintes; o rc final é 2 e o log mostra todas.

## M1 e MD13 retirados das specs antigas
- `lote-mutante.json` M1 e `v047-mutante-diagnostico-2.json` MD13 ancoravam em `if len(por_pedido) > 1:`, linha removida; a condição está em `isentas` na spec nova, com motivo. Não sobra guarda sem mutante: `forge-mutante --cobertura --base 9e5c478d` lista só `coberta · bin/forge-mutante:1450 · ...:M2` e `isenta · bin/forge-mutante:520(base)`; `--conferir --base` diz "o trecho de cada spec do diff está no lugar".
- M2 e M5 do lote e MD14 do v047 foram reapontados para os testes novos: `repetidos = []` morre na terceira asserção; `return []` da lista vazia morre em `assertTrue(validar_specs([]))`; `zip(None or ...)` faz a spec dividida virar outro pedido e o teste de repetição falha.
- Sem mutante para a troca do `max` e do agrupamento em `rodadas` (A1): não são condição, a `--cobertura` não os lista.

## Mutação (log do autor, por decisão do time)
`bin/forge-mutante tests/mutantes/v049-mutante-varios-pedidos.json` aqui recusou pela carga, sem rodar nada:

```
forge-mutante: o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado; tente de novo quando a carga baixar.
```

Seguindo a decisão do time (11:11), o veredito se apoia no log do autor `/tmp/claude-0/forge-mutantes-melhoria-v049-mutante-varios-pedidos.log`: `head=b2c24cd9bb5fb388b270d647f7531c195521b3bf`, `rc=0`; v049 M1 e M2 morreram; lote M2 a M8 morreram; v047 MD9 a MD12 e MD14 a MD16 morreram. Li cada mutante contra o teste que o mata (tabela acima). Não rodei à mão.

## Vermelho antes do verde
`bin/forge-testes --vermelho 9e5c478d244085478d5203413ce9d76da62eee1d --modulos test_forge_mutante`: prova (asserção) em `test_id_repetido_so_e_invalido_no_mesmo_pedido` e `test_spec_dividida_do_pedido_...` (H=ok, B=falha). Os dois testes novos de `Execucao` ficaram sem veredito aqui: sob a carga 1.00 a classe `Execucao` cai por recusa de carga (31 falhas em `python3 -m unittest tests.test_forge_mutante`, incluindo testes que o diff não tocou), então o vermelho deles é inconclusivo localmente. Rodados isolados, passam no head (`Ran 18 tests ... OK`). Na base, specs de dois pedidos saem 2 com a recusa, e as asserções de rc 1 e rc 0 falham por construção; o autor declara 3 falhas na base. A suíte inteira vale pelo CI.

## Janela de carga
cgroup sem `cpu.pressure`; `cpu.stat` no início: usage_usec 50527955324, nr_throttled 83438, throttled_usec 14199705024; no fim: usage_usec 52096597312, nr_throttled 84914, throttled_usec 14454742910. A carga alta invalida o resultado local da classe `Execucao`; vale o do CI.

## Provas
- CI: `gh run view 48352768092` com headSha b2c24cd9, success; check-runs do commit sem falha (os `espera` aguardam parecer e rótulo).
- `--cobertura` e `--conferir --base`: sem mutante faltando nem trecho fora do lugar.

## Volta 1 (E1.1217): delta b7d8ea56..a314af89
Delta no domínio do QA: `tests/test_forge_mutante.py` (+13) e `tests/mutantes/v049-mutante-varios-pedidos.json` (+20); o resto são pareceres. O `forge-check parecer delta` do parecer anterior só viu pareceres (o intervalo dele termina no commit do parecer); o delta de teste foi lido no `git diff b7d8ea56 a314af89`.
- Teste novo `Execucao.test_sobrevivente_no_primeiro_pedido_da_rc_1_mesmo_com_o_ultimo_limpo`: pedido y (sobrevivente) antes de x (limpo), exige rc 1, a ordem das rodadas, as linhas `sobreviveu` e `morreu` e `rc=1` no fim do log. Responde ao A1: o `max` trocado pelo rc da última rodada daria 0.
- M3 (`max(...)` trocado por lista `[-1]`): o teste acima cai (rc 0 em vez de 1). M4 (agrupar por `nome` em vez de pedido): `test_specs_de_pedidos_diferentes_...` cai (x-1, y 1 e x-2 viram 3 rodadas e a asserção de 2 rodadas no log falha). Cada um declara na spec o teste que o mata; o trecho `de` confere com `bin/forge-mutante:1449-1450`.
- Log do autor no head (`/tmp/claude-0/forge-mutantes-v049-melhoria-v049-mutante-varios-pedidos-tech-lead.log`): `head=a314af89ddccc0363c2180478d913eea5d2931ef`, `rc=0`; v049 M1, M2, M3, M4 morreram (M3 em :1450, M4 em :1449); lote M2 a M8 e v047 MD9 a MD12 e MD14 a MD16 morreram. Nenhum sobrevivente.
- Rodada local recusada pela carga: os dois testes de `Execucao` caem com "semáforo ... load1/nproc 1.00 no teto 0.75 ou acima" (rc 2), inconclusiva. O veredito apoia-se no log do autor e na leitura de cada mutante contra o teste (decisão do time de 11:11). Não rodei mutante à mão.
- Vermelho do teste novo: o M3 o derruba (log do autor), prova de que falha sem a guarda; o `--vermelho` local ficaria sob a mesma recusa de carga. A suíte inteira vale pelo CI.
- A1 anterior (recomendado): atendido, fechado.
- Janela de carga: cgroup sem `cpu.pressure`; `cpu.stat` no início usage_usec 58459200255; no fim usage_usec 58461705068, nr_throttled 90816, throttled_usec 14704067358.
- CI do head: `gh pr checks 1366`, run 48369718695 com headSha a314af89: tudo `pass` (suíte 10 partes, pareceres, passos, instalação) fora `catraca` (espera o rótulo do dono; o PR pede `afrouxa-regra` pelos testes renomeados) e os `espera` pendentes (parecer e rótulo).
