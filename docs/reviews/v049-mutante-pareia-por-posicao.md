---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-pareia-por-posicao
commit: 783d3c349f0d791261a010c750ebebb49963caa2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (E1.850, PR 1297, E1.839)

- ci: 783d3c349f0d791261a010c750ebebb49963caa2 verde

## Escopo lido
Diff `399f3d81..783d3c34`: `bin/forge-mutante` (+20/-7, abaixo do teto H1), `tests/test_forge_mutante.py` (+6 testes), `tests/mutantes/v049-mutante-pareia-por-posicao.json` (4 mutantes e 1 isenta), `tests/mutantes/guarda-sem-mutante-7.json` (mutante do filtro do hunk realinhado), `tests/mutantes/guarda-sem-mutante-9.json` (sai o mutante do filtro de falta), fragmento em `changelog.d/`.

## Ferramentas citadas
- CI do head (run 47879291979, headSha 783d3c34): suíte 1/10 a 10/10, bateria, instalação, catraca (conferência) e teto de pulados verdes; só `bateria (espera parecer)` pendente, que espera este parecer (G3).
- `bin/forge-mutante --cobertura --base 399f3d81`: `coberta` bin/forge-mutante:727 (três mutantes da spec do pedido e o da relação em guarda-sem-mutante-9.json), `coberta` bin/forge-mutante:751 (guarda-sem-mutante-7.json), `isenta` 739(base); nenhuma `sem mutante` nem `apagada` solta.
- Mutantes rodados: os 4 de `tests/mutantes/v049-mutante-pareia-por-posicao.json` (linhas 723 e 727) morreram; o realinhado de guarda-sem-mutante-7.json (linha 751) e o da relação de guarda-sem-mutante-9.json (linha 727) morreram.
- `python3 -m unittest tests.test_forge_mutante.Cobertura`: 50 testes, OK.

## Tirar o mutante do filtro de falta e o filtro `falta[c[0]]` esconde guarda?
Não. O filtro da lista de velhas foi para dentro de `descontar_editadas`, como `falta[v[0]]` na condição de bin/forge-mutante:727: a velha só reformatada (falta 0) entra na lista mas não consome nova, o mesmo efeito do filtro antigo, e a cópia já descontada também para. Essa guarda tem mutante na spec do pedido (cópias idênticas não descontam abaixo de zero), que morre; o filtro que sobrou em bin/forge-mutante:751 (`if toca(c, velho)`) tem o mutante realinhado de guarda-sem-mutante-7.json, que morre. A cobertura do diff não acusa guarda sem mutante, e a velha de 739(base) sai isenta com motivo que aponta a guarda movida. A troca de `bool` por contagem em `parecidas` não muda quem a usa como verdade (o mutante da relação segue morrendo).

## Parecer
Aprovado no head 783d3c34. O pareamento faz o que o cartão pede: a nova sem relação antes da editada no mesmo trecho não deixa a velha apagada (teste do cartão), a mais parecida vem antes da ordem (linha 723), cada velha e cada nova num par só e a falta nunca abaixo de zero (linha 727), cada guarda com mutante morto. Sonda à parte: o pareamento é guloso por nota, não ótimo; num trecho com duas velhas e duas novas em que o par de nota maior tira a única nova da outra velha, esta sai `apagada` (velhas `aaa > bbb` e `aaa > 1`, novas `aaa >= bbb` e `bbb < 3`: sobra `aaa > 1`). O erro é para o lado seguro (pede isenta ou mutante, não esconde guarda), por isso não vira achado.
