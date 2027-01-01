---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-catraca-item-de-lista
commit: 4fd897516a4d40f7adb5314d16f216c547ce25a4
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: v052, item tirado de lista que alimenta teste (PR 2061, E900.1531)

afrouxamento real: não. O diff só acrescenta uma regra à soma das violações; nenhuma regra existente muda. O rótulo é pedido porque `tests/catraca.py` é arquivo protegido, e segue sendo do dono.

A 1.ª rodada, sobre `6ba82e795`, vem primeiro; a revalidação sobre `4fd897516`, que é o veredito em vigor, está no fim.

## Achados da 1.ª rodada (fechados)

- A1 (recomendado) tests/catraca.py:982 · A mensagem erra a causa quando a lista fica intacta e o laço é que sai ou passa a chamar ajudante: diz que o item saiu e manda devolvê-lo à lista, onde ele ainda está. Reproduzido. Sugestão: "saiu da lista, ou a lista deixou de ser percorrida à vista".
- A2 (recomendado) tests/catraca.py:944 · Constante definida dentro de `if` no topo do módulo, ou por alvo em tupla (`L, M = [...], 1`), não é vigiada: tirar item passa. Reproduzido. O corpo do PR não lista estes dois limites; basta acrescentá-los lá.
- A3 (recomendado) tests/catraca.py:980 · Dois módulos apagados com o mesmo item são cobertos por uma cópia só num módulo novo, porque `novos` não é gasto entre eles. Reproduzido. Juntar módulos é uso legítimo; basta o corpo do PR dizer o limite.

## Parecer

Aprovado, sem bloqueante. Li o diff do código, do teste e das specs contra a base `6b14f75d`.

- **Item trocado:** a comparação é por item e por módulo, com multiconjunto. Tirar `b` e pôr `c` acusa `b`.
- **Exemplo real:** tirei uma chave de `DESCRICOES` do `tests/test_forge.py` num repositório de teste. A catraca inteira deu uma violação só, a desta regra; as outras regras não a veem.
- **Critério:** é o mais simples que achei para o caso. Um percurso da árvore acha as constantes que um laço percorre, e a lista escrita no laço só conta com asserção à vista. Os dois critérios mais largos que o autor diz ter descartado eu não medi.
- **Mensagem:** traz o item, o arquivo e o conserto, e serve ao caso comum. A exceção é o A1.
- **Corpo do PR:** diz o que a regra não alcança, com limites concretos, e o critério de reversão. Faltam os casos do A2 e do A3 e, na lista do que pede rótulo sem perda, o laço que passa a chamar ajudante e o argumento de comando escrito no laço.
- **Rótulo:** o resumo do item entra na chave da violação, então o rótulo dado para um item não cobre outro. Pela leitura, um resumo só de algarismos vira `N` nessa chave e perde a distinção; o texto do item, ao lado, ainda separa os casos comuns.
- **Tamanho:** 71 linhas a mais em `tests/catraca.py`, um comportamento só. Fragmento do changelog fiel ao código.

## Medida refeita

`regra_itens_de_lista` em cada commit de primeiro pai da develop, a partir da base, contra o pai dele:

| Amostra | Acusados |
|---|---|
| últimos 30 | 0 |
| últimos 120 | 3 (#1975, #1959, #1958) |
| `origin/homolog` até `origin/develop`, como na promoção | 0 itens |

As 9 mensagens dos três são de item que é expressão com `.replace(...)`, como o corpo do PR diz.

## Sondas próprias

| Mudança | Violações |
|---|---|
| item tirado; item trocado | 1; 1 |
| lista intacta, laço vira chamada a ajudante | 2 |
| lista intacta, asserção do laço vai para ajudante | 2 |
| lista passa a variável local, com os mesmos itens | 2 |
| argumento de comando mudado em `for x in roda([...])` | 1 |
| constante só com outro nome | 0 |
| constante dentro de `if`; alvo em tupla | 0; 0 |
| dois módulos apagados, um novo com uma cópia | 0 |

## Testes e CI

- `python3 -B -m unittest -q tests.test_catraca_item_de_lista`: 17 testes, OK.
- Mutação: não rodei à mão; os três jobs das specs do diff estão verdes no head.
- `gh pr checks 2061`: suíte (10 partes), instalação, bateria e mutação verdes; pendente só `catraca (espera rótulo)`.

- ci: 6ba82e795ab4d28273884b46fcaffe11757be608 verde

## Revalidação sobre 4fd897516

Aprovado, sem achado aberto. Delta lido: `6ba82e795..4fd897516`, um commit, 6 arquivos; de código, só `tests/catraca.py`.

afrouxamento real: não. Contra a base, a entrega continua só acrescentando uma regra. Dentro do delta, a lista que passa a variável local com os mesmos itens deixou de acusar, porque a local agora também é vigiada; o resto aperta.

| Achado | Situação |
|---|---|
| A1, a mensagem | fechado: diz "ou a lista deixou de ser percorrida à vista" e manda devolver "a lista ao laço com asserção" |
| A2, os limites | fechado: o corpo do PR lista a constante dentro de `if` e a atribuição a vários nomes; o código segue sem vigiá-las |
| A3, o módulo novo | fechado no código: cada item de um módulo novo cobre um só; dois apagados e um novo agora acusam, dois novos passam |

O corpo do PR também passou a citar, no que pede rótulo sem perda, o laço que chama ajudante e o argumento de comando.

- **Lista local:** vale na função em que está e só com asserção à vista. Item tirado acusa, também com a atribuição dentro de `if`.
- **Caso repetido:** com o nome repetido na lista, compara o caso inteiro. Tirar ou trocar acusa; reordenar passa.
- **Arquivo apagado:** a exceção saiu inteira, com a leitura do git que só servia a ela. O item que cita arquivo apagado acusa.
- **Simplicidade:** segue simples. A leitura dos nomes virou uma função usada para a local e para a constante, e o par dos itens ficou numa função própria. São 103 linhas a mais em `tests/catraca.py` contra a base, dentro do teto de 150.
- **Specs e testes:** os mutantes que saíram são os da exceção retirada e dois de trechos que deixaram de existir: a guarda do valor do dicionário, cujo caso de teste continua, e a subtração entre módulos, trocada por função com mutantes próprios. Dos três testes da exceção, dois viraram um, que agora exige a acusação, e o da falha do git saiu com a leitura que ele cobria.

### Medida

Últimos 30 commits de primeiro pai de `origin/develop` em `5f1056e94`, cada um contra o pai: 2 acusados, #2058 (9 itens) e #2034 (1 item). Não discordo do aceite. No #2034 o caso `--laco` saiu da lista. No #2058 as constantes `TEXTO`, `AFETADOS` e `ACHADOS` saíram do teste, e o item `CATRACA`, acusado 2 vezes, é alarme falso: as duas asserções continuam, fora do laço. A amostra de 120 e o #2032, citados no corpo do PR, eu não refiz neste head.

### Sondas da revalidação

| Mudança | Violações |
|---|---|
| lista intacta, laço ou asserção vai para ajudante | 2; 2, com a mensagem nova |
| lista passa a variável local; local passa a constante | 0; 0 |
| item tirado da local; o mesmo com a atribuição dentro de `if` | 1; 1 |
| argumento de comando mudado na local percorrida | 1 |
| local percorrida só por compreensão fora da asserção (limite declarado) | 0 |
| caso repetido tirado; trocado; reordenado | 1; 1; 0 |
| valor trocado no caso de nome único (limite declarado) | 0 |
| dois módulos apagados e um novo; e dois novos | 2; 0 |
| item que cita arquivo apagado no PR | 1 |

### Testes e CI do head

- `python3 -B -m unittest -q tests.test_catraca_item_de_lista`: 20 testes, OK.
- Mutação: não rodei à mão; os três jobs das specs do diff, com 42 mutantes declarados, estão verdes no head.
- `gh pr checks 2061`, com o PR em `4fd897516`: suíte (10 partes), instalação e mutação verdes; pendentes só os que esperam parecer ou rótulo.

- ci: 4fd897516a4d40f7adb5314d16f216c547ce25a4 verde
