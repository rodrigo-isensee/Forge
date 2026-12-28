---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-teste-orcamento-cpu
commit: ee2a83f460afdb4b202655e00f69524c4c37c209
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: v049, orçamento de CPU pelo crescimento e teto de 8 s (E1.4203, PR 1844)

Primeiro veredito de QA do PR. Diff contra a base 899c03fe04a756b113aa6693b7a466869828af98: só `tests/test_hooks_volta_propriedades.py` e o fragmento do changelog, além dos pareceres. Hooks e prazo de produção não mudam.

- ci: ee2a83f460afdb4b202655e00f69524c4c37c209 verde

Lido com `gh pr checks 1844` antes dos commits de parecer de review e segurança: dez partes da suíte, mutação, instalação, teto de pulados e catraca verdes; pendente só `bateria (espera parecer)`.

## Achados
- A1 (recomendado) tests/test_hooks_volta_propriedades.py:199 · visto na leitura: o custo da metade é medido uma vez e só se refaz quando o par não cabe; um pico de carga só nessa medida pode fazer caber um crescimento acima de 3 vezes

## Plano e critério → teste → resultado
Critérios tirados do brief e do pedido (E1.4141, E1.4181).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: não cai por máquina lenta ou carregada | `test_t_orcamento_por_numero_de_palavras`, 5 rodadas | crescimento de 3 vezes e teto de 8 s | passou, 0 quedas em 5 |
| CA-2: o custo quadrático reprova | `test_t_orcamento_reprova_o_custo_quadratico` | 20 mil contra 10 mil palavras | passou nas 5 |
| CA-2: o custo fixo e o linear acima do teto reprovam | `test_t_orcamento_reprova_o_custo_fixo_e_o_linear_acima_do_teto` | 9 s postos, 1 s acima do teto | passou nas 5 |
| CA-2: a chamada sem o custo cabe, também depois de um pico | os dois testes de reprovação | pico de 9 s nos dois lados | passou nas 5 |
| CA-3: a decisão que passaria do prazo do hook reprova | teto de 8 s sobre a CPU | corte de 10 s | passa para CPU de 8 s ou mais; o relógio abaixo disso não é coberto (ver Limites) |

## Cenários e resultado real
Os três testes de orçamento, 5 vezes seguidas, um processo por vez, em 4 núcleos (`cpu.max` 400000/100000).

| Rodada | Início e fim | Carga de 1 min, início e fim | Duração | Pior CPU | Maior crescimento | Resultado |
|---|---|---|---|---|---|---|
| 1 | 11:49:52 a 11:57:08 | 22 e 21 | 433 s | 1,99 s | 1,44 | 3 de 3 |
| 2 | 11:57:08 a 12:05:16 | 21 e 20 | 485 s | 2,02 s | 1,45 | 3 de 3 |
| 3 | 12:05:16 a 12:12:13 | 21 e 32 | 413 s | 2,17 s | 1,52 | 3 de 3 |
| 4 | 12:12:13 a 12:17:21 | 32 e 20 | 306 s | 1,87 s | 1,42 | 3 de 3 |
| 5 | 12:17:21 a 12:25:09 | 20 e 22 | 466 s | 2,03 s | 1,52 | 3 de 3 |

Janela do cgroup (`cpu.stat`), do início da rodada 1 ao fim da 5: `usage_usec` 25834354285 a 34300374545; `nr_periods` 66782 a 87950; `nr_throttled` 64129 a 85295; `throttled_usec` 53123851051 a 70331420641. O grupo ficou contido em quase todos os períodos. `cpu.pressure` não existe aqui.

Folga medida: o pior caso usou 2,17 s dos 8 s (3,7 vezes), e o maior crescimento, 1,52 dos 3.

## Vermelho e mutação
O diff não muda código de produção nem linha de guarda em `bin/`, `hooks/` ou `.githooks/`: não há spec de mutantes a rodar, e o vermelho contra a base não se aplica, porque a base não tem a função julgada. A prova de que os limites reprovam está nos controles dos próprios testes, que põem o custo em memória e exigem a reprovação, e a aprovação sem ele. A sonda que alterava cópias dos hooks não foi rodada nem refeita, e não faz falta para este veredito.

## Limites
- O teste conta CPU, e o corte do Claude Code conta relógio. Uma decisão abaixo de 8 s de CPU num passo que o alarme não interrompe pode ser liberada em máquina carregada; o parecer de segurança mediu isso, e não foi reproduzido aqui. Hoje não há esse passo conhecido, e o corpo do PR declara a faixa abaixo de 8 s.
- O custo fixo e o linear foram postos pelos testes só no `conformidade`; a função que julga é a mesma para os dois hooks.
- A carga aqui é de disputa de CPU num executor só; um executor de fato mais lento que o pior já visto no CI (4,38 s; folga de 1,8 vez) não foi medido.

afrouxamento real: sim. O teste, que é controle da fábrica, deixa de reprovar o custo fixo e o linear por palavra de 3 s a 8 s de CPU (o teto antigo, alongado pela carga, ia de 3 s a 7,5 s), e um quadrático pequeno que o custo fixo do `parecer` esconde em mil palavras. Nenhum controle em produção fica mais fraco. O PR pede o rótulo (`R-DECISAO`).

## Parecer
Aprovado. O teste não caiu em 5 rodadas com carga de 20 a 32, e o custo quadrático, o fixo e o linear acima do teto reprovam.
