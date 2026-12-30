---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-recibo-le-a-fala-certa
commit: 599446a7ed5078fd95d4e4a68fbcec03f54fc331
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, o hook do recibo lê a fala certa (PR 2017, E900.1173)

Aprovado. O aviso gravado no meio da mesma mensagem deixa de apagar o recibo, e os casos sem recibo seguem recusados.

- ci: 599446a7ed5078fd95d4e4a68fbcec03f54fc331 verde
<!-- gh pr checks 2017: concluídos e verdes; pendente só a bateria, que espera o parecer -->

afrouxamento real: não. Nos cenários comparados, a fala que passou a calar tem o recibo antes do agente, dentro do mesmo turno ainda aberto; agente sem recibo antes segue recusado.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Mensagem que aciona ferramenta não é fala final (E900.1144) | CT-01, CT-02 | aviso entre o texto e a chamada | passou |
| Recibo dado não é recusado | CT-01, CT-03, CT-07 | quatro formas de aviso, dois seguidos | passou |
| A regra não afrouxa | CT-04, CT-05, CT-06, CT-08 | recibo depois, ausente, de turno fechado | passou |
| Custo no caso comum não sobe | CT-09 | transcrito curto e longo | passou |

## Cenários e resultado real
Transcritos de mentira, no formato de `tests/test_hook_recibo.py`. O hook rodou em subprocesso, com os `hooks/` da base `3d13a07b73f4eca0f5899fcd822eb060df64d066` e os do head. "volta" é a recusa por falta de recibo.

| CT | Cenário | Base | Head |
|---|---|---|---|
| 01 | aviso no meio da mesma mensagem (tarefa, relatório, outra sessão, fila e dois seguidos) | volta | cala |
| 02 | recibo, aviso, Bash da mesma mensagem; agente na mensagem seguinte | volta | cala |
| 03 | recibo antes sem aviso; recibo com Bash e agente na mensagem seguinte | cala | cala |
| 04 | recibo depois: mesma mensagem, com aviso no meio, e em outra mensagem | volta | volta |
| 05 | sem recibo, com e sem nota e aviso | volta | volta |
| 06 | recibo em mensagem que encerrou o turno, aviso, agente em outra mensagem | volta | volta |
| 07 | dois agentes seguidos com recibo: aviso antes do primeiro / entre eles / sem aviso | volta / cala / cala | cala / cala / cala |
| 08 | dois agentes sem recibo; segundo turno sem recibo; agente sem recibo antes do recibo do seguinte | volta | volta |

Nenhum dos cenários gravou `erros.log`.

Dois casos sintéticos fora da tabela também passam de volta para cala:
- agente e texto na mesma mensagem, aviso e outro agente, com recibo anterior no mesmo turno: a mensagem aciona ferramenta, então o turno não tinha terminado;
- `message.id` igual a texto vazio em duas mensagens distintas: as duas contam como a mesma. Só foi produzido em transcrito sintético; nenhum transcrito real foi lido.

## Custo (CT-09)
Base e head alternados na mesma rodada; CPU em milissegundos.

| Medida | Base | Head |
|---|---|---|
| `falhas()`, 8 registros, mediana de 9 | 0,103 | 0,107 |
| `falhas()`, 1205 registros, mediana de 9 | 6,64 | 6,93 |
| processo inteiro do hook, caso comum, mediana de 10 | 90,0 | 90,0 |

O acréscimo é uma passada a mais sobre registros já lidos. No caso comum não aparece no processo inteiro. Janela de carga (`cpu.stat`, `usage_usec`): início 700400442245, fim 700437285929.

## Testes, vermelho e mutação
`tests/test_recibo_le_a_fala_certa.py` no head: `Ran 7 tests`, `OK`. A suíte inteira é a do CI.

```
vermelho: base=3d13a07b73f4 head=599446a7ed50 módulos=test_recibo_le_a_fala_certa (restrito por --modulos)
revertidos à base: changelog.d/v052-recibo-le-a-fala-certa.md, docs/hooks.md, hooks/recibo.py
mantidos no HEAD: tests/mutantes/v048-recibo-contador-hook-4.json, tests/mutantes/v052-recibo-le-a-fala-certa.json, tests/test_recibo_le_a_fala_certa.py
contagem: não prova (passa na base)=3; prova (asserção)=4
```

Os três que passam na base guardam o que não pode afrouxar (fala de outra mensagem, mensagens sem id, mesma mensagem sem a linha do contador).

Mutação: não rodada à mão. No CI do head passaram as duas specs do diff, `tests/mutantes/v052-recibo-le-a-fala-certa.json` e `tests/mutantes/v048-recibo-contador-hook-4.json`. `bin/forge-mutante --cobertura --base 3d13a07b73f4eca0f5899fcd822eb060df64d066` marcou como coberta cada linha de guarda mudada em `hooks/recibo.py` (67, 74, 111 e 113).

Acessibilidade e E2E de tela: não se aplicam, a entrega é um hook sem interface.

## Fora desta entrega
A recusa por recibo que o transcrito não guarda continua, e está descrita em "Limites conhecidos" de `docs/hooks.md`.
