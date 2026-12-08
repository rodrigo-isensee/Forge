---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-pendentes-catraca-suite
commit: 42d6e6e539359f2cfb7575067ead114d25d427bd
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049 (E1.1035, PR 1334, fatia 3 do lote 104)

Review do head `42d6e6e5` (E1.1032, cartão MUTANTE-SPEC-ANTIGA-ANCORA-FORA-DA-FONTE), entrega parcial: dois mutantes reancorados (o do corte da decisão em `tests/mutantes/acelera-p3c-rotulados-funcao-2.json` e o da volta única do FORGE_CHECK em `tests/mutantes/hooks-corpus-rapido.json`); outros dois ficam na lista.

## Achados
- A1 (recomendado) tests/fixtures/mutantes-pendentes.txt:6 · o cabeçalho dá como motivo único "o trecho aparece mais de uma vez", mas as linhas de lote-unico-032-l32-2.json (scripts/suite-paralela.py:743) e de hooks-corpus-rapido.json (bin/forge-testes:209) ficam por outro motivo: reancoradas, sobrevivem (S1 e S2 do PR); separar num bloco com o motivo.
- A2 (recomendado) tests/fixtures/mutantes-pendentes.txt:11 · as duas que ficam pedem cartão próprio: fortalecer o teste do id imprimível de scripts/suite-paralela.py:743 (fraco desde 8513fce99) e, em bin/forge-testes:209, tirar a guarda redundante do RODAM_OS_HOOKS ou registrar o equivalente (desde b645e83c3).

## Parecer
Aprovado no head `42d6e6e539359f2cfb7575067ead114d25d427bd`.

- ci: 42d6e6e539359f2cfb7575067ead114d25d427bd verde
- Fonte da linha acima: `gh pr checks 1334`, run 48133331849 com headSha conferido; tudo `pass` fora `bateria (espera parecer)`, que espera este parecer.
- Escopo (item 1 do checklist): o diff toca só 2 specs, a lista de pendentes e o fragmento de changelog; nenhuma fonte editada, sem guarda nova; a catraca só encolhe a lista (26 para 24), nada afrouxa.
- Âncoras conferidas na fonte: o `de` novo do corte da decisão tem 1 ocorrência (tests/catraca.py:1877, corpo de `neutralizar`; o `[:CORTE_DA_DECISAO]` antigo tinha 4: 1034, 1112, 1172, 1877); o da volta única tem 1 (bin/forge-testes:178), agora sem depender do último módulo da lista, que é o que o quebrou.
- Mutantes rodados nesta cópia (1 processo, `bin/forge-mutante --ids`): morreu em tests/catraca.py:1877; morreu em bin/forge-testes:178.
- Teste afetado: `python3 -m unittest tests.test_forge_mutante.ConferirTodas` com `Ran 10 tests` e `OK`.
- Julgamento pedido (deixar as duas na lista): é a saída certa para este item. Tirar a linha exige um `de` que confira e um mutante que morra; com os dois sobrevivendo (S1, S2 do PR), a saída seria mudar teste (suite-paralela) ou fonte (forge-testes), outro comportamento e fora do teto de um item (H1). A lista segue como dívida visível; A1 e A2 viram cartão depois do merge.
