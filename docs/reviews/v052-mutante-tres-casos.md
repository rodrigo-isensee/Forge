---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-tres-casos
commit: dc247823bbea276634492998465e4b4d322b10d4
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: três recusas da ferramenta de mutação que não são falha de teste (PR 2027, E900.1402, voltas 2 a 4)

Delta lido: 874f360323b690cb1877b10fdd7db7c357fbf14e..dc247823bbea276634492998465e4b4d322b10d4, pelo `forge-check parecer delta`. O resto do PR segue como aprovado nas rodadas anteriores.

## Achados
- A2 (recomendado) bin/forge-mutante:1067 · reproduzido: cópia curta dentro do comando da outra (`while m:` com `if m:` dentro, `if m` com `elif m`): tirar a de dentro sempre muda a de fora, sai a recusa e nenhum dos dois conselhos do aviso serve. A recusa é segura e igual à da base; falta texto.

## Parecer
Aprovado, sem bloqueante.

- **A1 da volta anterior (`bin/forge-mutante:1041`), fechado:** nas duas linhas vizinhas com `if m`, a isenta da que ficou passava (rc 0). Agora sai `apagada`, com rc 1, seja a isenta da que ficou ou da que saiu, e o aviso aparece. A escolha por ordem de palpite (`ficou`) saiu do código.
- **Só aceita sem dúvida de qual saiu:** a repetida que é curta em alguma cópia pede uma cópia só tocada pelo diff, a mostrada sem igual no head e as outras com o comando igual ao da base. A comparação é pela árvore do código, não pelas linhas do diff, que o git pode alinhar na cópia errada. Em duas funções com o mesmo `if m`, só a isenta da que saiu vale.
- **A recusa diz o que fazer:** sim nos dois casos que o PR declara (outra cópia mudou; cópias iguais). No terceiro, das cópias aninhadas, o conselho não resolve (A2). Não bloqueia: nada passa indevidamente e a base já recusava.
- **Condição longa repetida:** segue aceitando a isenta; muda só a linha mostrada. A espera de `tests/test_forge_mutante.py` que a volta 1 tinha mudado voltou ao valor da develop.
- **Testes e mutantes:** cada condição nova tem mutante declarado. A lista `LEGADO` só perdeu ids, e o mutante M10 de `guarda-sem-mutante-2.json` só acompanha a linha nova.
- **Merge da develop:** não mudou `bin/forge-mutante` nem o teste dos três casos.
- **Tamanho:** 67 linhas a mais e 12 a menos em `bin/`, dentro do limite por item.

afrouxamento real: sim. Em relação à develop, a ferramenta de mutação, e a catraca onde usa a mesma análise, exige menos nos três casos que o dono autorizou em 30/12, item 1; o rótulo é necessário. O delta desta rodada não afrouxa nada a mais: recusa mais casos e acrescenta um aviso.

## Provas
- `python3 -m unittest` de `tests.test_mutante_tres_casos`, `tests.test_mutantes_id_unico` e de um teste vizinho de `tests.test_forge_mutante.Cobertura`: 22 testes, OK.
- `forge-mutante --cobertura --base 7b8e773c2ca6d9a7f1e3442189a0a554fe9bdb72`: rc 0, 15 condições cobertas, nenhuma sem mutante nem apagada.
- Dez sondas próprias em repositórios descartáveis, na develop, na volta 1 e no head: linhas vizinhas, mesmo comando, `elif`, `if` e `while` aninhados, duas funções, trecho largo, compreensão com `match`.
- Suíte e mutação do diff: as do CI, sem refazer.

- ci: dc247823bbea276634492998465e4b4d322b10d4 verde
