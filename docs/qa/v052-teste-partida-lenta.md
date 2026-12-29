---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-teste-partida-lenta
commit: ec01c03973f28d9daa5ffffc85a16ce919290929
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: estabilidade do teste da partida lenta (PR 1945, E900.691)

Aprovado. O teste deixa de cair pela disputa entre alarmes e continua caindo no defeito que guarda.

afrouxamento real: não. O diff muda só `tests/test_hooks.py` e o fragmento de changelog; nenhum código de produção, invariante ou configuração. O defeito guardado (prazo contado depois dos imports) passa a cair no corte de 10 s; no teste antigo ele caía antes, por erro interno do git preso, e o corte não chegava a ser exercido.

- ci: ec01c03973f28d9daa5ffffc85a16ce919290929 verde

`gh pr checks 1945` no head: suíte 10/10, instalação, mutação (specs do diff) e catraca verdes; o pendente `bateria (espera parecer)` espera este parecer; os pulados são os de push na develop.

## Plano

Correção só de teste, sem especificação nova: o plano são as três perguntas do brief. Permissões e acessibilidade: n/a.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A corrida forçada cai antes e passa depois | CT-01 | alarme armado já vencido | passou |
| Dezenas de rodadas com carga leve | CT-02 | queda por acaso | passou, 0 quedas em 30 |
| O defeito guardado segue caindo | CT-03 | corte de 10 s do hook | passou |
| A classe do teste segue verde | CT-04 | os demais casos da classe | passou, 11 de 11 |

## Cenários e resultado real

Clone descartável no scratchpad; teste antigo da base `369936645a0be5df04d9ceacf4a6b5fd59ad591a`, teste novo e código do head. A injeção vai em `hooks/_comum.py` só no clone.

| Cenário | Injeção | Teste antigo | Teste novo |
|---|---|---|---|
| CT-01 | espera de 0,05 s entre armar o vigia e estender o prazo | caiu 3 de 3 (recusa em 3 s) | passou 3 de 3 |
| CT-01 | espera de 0,5 s no mesmo ponto | não rodado | passou 2 de 2 |
| CT-01 | espera de 1,2 s no mesmo ponto | não rodado | caiu 1 de 1 (recusa em 3 s) |
| CT-03 | idade do processo sempre 0 (guarda de `idade_do_processo`; o mutante de `tests/mutantes/v0481-prazo-forge-3.json`) | caiu 3 de 3, pelo texto do erro interno | caiu 5 de 5, pelo corte de 10 s |
| CT-03 | registro do erro sem o vigia próprio | caiu 1 de 1 | caiu 2 de 2 |
| CT-03 | leitura da sessão sem o vigia próprio | passou 1 de 1 | passou 1 de 1 |
| sem injeção | nenhuma | passou 1 de 1 | passou 1 de 1 |

- CT-01: a injeção força a ordem em que o alarme já vencido dispara antes da extensão para 7,5 s. O log da rodada vermelha da develop não foi lido (o download fica fora da rede permitida).
- CT-03, leitura da sessão: nenhum dos dois testes a cobre; não é mudança deste diff.
- Limite medido: a folga da partida é de cerca de 1 s (passa com 0,5 s a mais, cai com 1,2 s). Acima disso o teste cai em vermelho; não vira verde falso.
- CT-02: 30 rodadas do teste novo, sem injeção, com duas tarefas leves de CPU ao lado: `rodadas=30 quedas=0 tempo_min=8.8s tempo_max=9.8s`.
- CT-02, janela de carga (cgroup `cpu.stat`): `usage_usec` 253366020644 para 254484341464; `throttled_usec` 425123439624 para 426695225505; `nr_throttled` 625305 para 628091. Carga de 1 min do nó: 15,59 no início e 20,64 no fim, 4 núcleos.
- CT-04: `python3 -m unittest tests.test_hooks.PrazoVencidoNaSessaoDoForge`: `Ran 11 tests in 22.886s`, `OK`.
- Vermelho antes do verde: `forge-testes --vermelho` não se aplica (nenhum arquivo fora de teste e changelog muda, não há o que voltar à base); a prova é o CT-01.
- Mutação: nenhuma linha de guarda mudou; a suíte e a mutação são as do CI.
