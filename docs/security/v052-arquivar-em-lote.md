---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-arquivar-em-lote
commit: 5d805ca6643800dd19f1300d895e9c9edd75f7ea
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, etapas conferidas lidas em lote (E900.103, PR 1745)

## Gatilhos
Gatilhos: arquivo protegido do controle (`bin/forge-check`)

## Achados

## Sondas

## Parecer
**Aprovado.** Os dois achados da rodada anterior estão fechados e o delta não traz achado novo.

afrouxamento real: não. A resposta e o código de saída são os de antes; o delta só acrescenta um aviso no stderr.

- ci: 5d805ca6643800dd19f1300d895e9c9edd75f7ea verde

O check `catraca` aparece vermelho no head por uma rodada substituída: a única etapa que falhou nela foi a que cede a vez à rodada mais nova. A conferência da rodada mais nova está verde, e falta só o rótulo do dono.

**Delta lido:** de `710a937dc` a `5d805ca66`, sem os pareceres.

**Achados anteriores**
- A1 (mutação vermelha de `tests/mutantes/v0432-integracao-2.json`): fechado. A rodada desta spec saiu verde no CI deste head, em cerca de 2 min.
- A2 (equivalente falso em `tests/mutantes/v052-arquivar-em-lote-2.json`): fechado. O mutante deixou de ser declarado equivalente e cai em `test_ciclo_por_git_replace_acaba`, que falha por asserção, com teto de CPU. A rodada saiu verde no CI.

**A leitura anterior vale para este head?** Sim. Comparei a árvore sintática do `bin/forge-check` nos dois commits: tirando o aviso e o texto de documentação da função, são iguais. G1 a G5 seguem cumpridas:

| Condição | Código neste head |
|---|---|
| G1, a local vence a `origin`, pelo nome completo | `bin/forge-check:9950` |
| G2, só conta o commit listado na própria linha | `bin/forge-check:9961` |
| G3, todos os pais, sem recursão, um conjunto por branch | `bin/forge-check:9959` a `bin/forge-check:9961` |
| G4, git que falha não fecha etapa nova | `bin/forge-check:9947` e `bin/forge-check:9952` |
| G5, shas pela entrada, nunca nomes | `bin/forge-check:9951` |

**Alguma etapa é arquivada sem entrega conferida e antes ficaria aberta?** Não achei caso. **E com refs trocadas no meio da leitura?** Vale a foto do `for-each-ref`: o commit que chega depois não conta, e a etapa dele fica aberta até a próxima leitura.

**Um lote que falha pode dar etapa como entregue?** Não. O lote é descartado inteiro e vale a leitura uma a uma, que o PR não muda (`bin/forge-check:9974` a `bin/forge-check:9978`). Comparei a função da base com a do head em quatro repositórios de brinquedo com grafos sorteados: 176 respostas, todas iguais, 116 delas com etapa conferida. Em 132 o lote falhava, por branch quebrada ou por código de erro em cada um dos dois comandos.

**O aviso mostra dado da cópia ou caractere de controle?** Não. O texto é fixo, e a única parte que varia é um de dois nomes de comando escritos no código (`bin/forge-check:9948` e `bin/forge-check:9953`). Com nomes de branch hostis nos briefs de brinquedo, só saíram esses dois textos, e nada no stdout.

**Trocar os testes de 13 mutantes enfraquece alguma prova?** Não. As trocas de código desses mutantes são as mesmas, e agora cada um tem de cair num teste nomeado, não em qualquer teste de módulos inteiros. Os módulos seguem na suíte. Conferi por leitura o motivo da queda:
- Na maioria, o teste confere o efeito que a guarda descreve.
- O do nome do passo no `delta` só cai pelo motivo certo por causa da asserção nova em `tests/test_entrega_git_falha.py:230`.
- Os dois que negam o casamento da linha (`bin/forge-check:9981` e `bin/forge-check:9994`) caem por erro de execução na primeira linha que não casa, e o teste vê a falta da resposta. Isso vem da própria troca e já era assim com os módulos inteiros.

**Testes rodados aqui:** 42, OK: o módulo do lote e os testes estreitos citados na spec antiga, sem os do placar, que não mudaram. Suíte e mutação ficaram com o CI do head.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do delta, testes do diff e comparação local em repositórios de brinquedo. Nenhum mutante rodou aqui; do CI, li os resultados e as anotações, não os logs.
