---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-tres-casos
commit: a15eb834e0969963fc61695a4027a561afcac493
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: três recusas da ferramenta de mutação que não são falha de teste (PR 2027, E900.1245)

## Achados
- A1 (recomendado) bin/forge-mutante:904 · reproduzido: com a mesma condição curta em duas linhas da base e só a segunda apagada, a isenta que cita a segunda é recusada e a que cita a primeira, que ficou no código, passa. O PR declara o limite; o motivo acaba preso à linha errada.
- A2 (recomendado) bin/forge-mutante:1517 · reproduzido: em `--conferir --base --trecho`, duas specs do mesmo pedido fora do diff, que não rodam juntas, seguem recusadas por id repetido só porque mutam o arquivo do trecho. Igual à base, não é regressão; a ajuda do id repetido não cita esse modo.

## Parecer
Aprovado, sem bloqueante. Os três afrouxamentos cabem no item 1 da decisão do dono de 30/12.

- **Caso 1, arquivo de avaliação:** só o que está em `tests/evals/` sai da cobrança; essa pasta só tem teste. Código em `evals/` ou em `tests/` fora dela segue cobrado. Em troca, a spec que muta arquivo de lá passa a ser recusada, o que aperta.
- **Caso 2, condição curta apagada:** o ramo novo vale só para a condição apagada uma vez e com menos de 8 caracteres não brancos, em que nenhum trecho válido cabia. O trecho precisa conter a condição inteira e ser único no arquivo da base, e cada isenta cobre uma condição só. A de 8 ou mais, a nova, a editada e a apagada duas vezes seguem como antes. O caso inclui guarda curta de `if`, não só o ternário da sonda original, e vale também na catraca, que usa a mesma análise: é o alcance da decisão, com motivo escrito na spec.
- **Caso 3, id repetido:** a recusa fica entre as partes da mesma spec e entre as specs do diff. A rodada com specs passadas juntas não mudou e segue recusando a colisão. O CI e a rodada diária chamam uma spec por vez, então o repetido que deixou de ser acusado não colide neles.
- **Os cinco testes que mudaram** (três em `tests/test_forge_mutante.py`, dois em `tests/test_mutantes_id_unico.py`): trocam duas specs de nomes diferentes por duas partes da mesma spec. As asserções de código de saída, de mensagem e de lista exata continuam. O cenário antigo não ficou sem prova: virou teste do lado aceito, e o das duas specs no diff segue recusado em `test_base_na_arvore_acusa_a_spec_nova_ainda_sem_commit`. A lista de `tests/test_testes_tocados.py` só ganhou o módulo novo.
- **`LEGADO`:** só perdeu ids, de 274 em 23 chaves para 102 em 18. Cada id que ficou já estava na base sob o mesmo pedido; as chaves com barra só dizem de qual spec ele é.
- **Mutante realinhado** (`tests/mutantes/v049-mutante-id-repetido.json`): mesma guarda e mesmo teste; só o trecho acompanha a linha de hoje.
- **Tamanho:** 27 linhas a mais e 10 a menos em `bin/`, dentro do limite por item.

afrouxamento real: sim. A ferramenta de mutação, e a catraca nos casos em que usa a mesma análise, passa a exigir menos nos três casos decididos pelo dono, e só neles; o rótulo é necessário.

## Provas
- `python3 -m unittest` de `tests.test_mutante_tres_casos`, `tests.test_mutantes_id_unico`, `tests.test_forge_mutante.ConferirIdRepetido` e `tests.test_testes_tocados.MapaCobreOQueOsTestesLeem`: 30 testes, OK.
- `forge-mutante --cobertura` e `--conferir`, com `--base` na develop de partida: rc 0 nos dois, toda condição mudada coberta.
- `forge-mutante --conferir --todas`: 264 linhas, todas de id repetido, como o PR informa.
- Dez sondas próprias em repositórios descartáveis, com a ferramenta da base e a do PR: guarda curta de `if`, nome com acento, condição curta dentro de longa, condição editada, mesma condição em duas linhas, caminho com `..` e com `./`, isenta antiga que cita arquivo de avaliação, arquivo tocado e modo de trecho. As diferenças entre as duas ficaram nos casos decididos.
- Suíte e mutação do diff: as do CI, sem refazer.

- ci: a15eb834e0969963fc61695a4027a561afcac493 verde
