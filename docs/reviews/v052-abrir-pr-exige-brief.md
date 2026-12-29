---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-abrir-pr-exige-brief
commit: 04668d84069c3799c21abd5d2d9f14f9a79505d5
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052 E900.863, a abertura de PR exige o brief selado da branch

## Achados
- A1 (recomendado) bin/forge-abrir-pr:299 · reproduzido: diff que soma dois briefs selados; a recusa manda passar o último, depois o outro, e os dois são recusados por arquivo fora. O caminho que funciona, um brief selado que declare tudo, não aparece em nenhuma mensagem. Dizê-lo aqui
- A2 (recomendado) bin/forge-abrir-pr:296 · reproduzido: a recusa por falha de leitura diz o arquivo e o motivo, mas não o que fazer. Com brief da branch e sem o pedido dele, passar o --brief também recusa. Dizer o remédio: restaurar o pedido ou corrigir o arquivo citado

## Parecer
Aprovado. Sem `--brief`, a branch com brief de código selado é recusada antes das outras conferências, com o caminho do brief a passar; sem brief selado para ela, o PR abre como antes, com o aviso. É o que o item pede. O código reusa as funções de selo e de cabeçalho do `forge-check`, sem duplicar regra, e fica dentro do teto por item.

Projeto que não usa briefs, com o script do head num repositório de teste:

| Caso | Resultado |
|---|---|
| sem pasta de controle | abre, só com o aviso |
| pasta de briefs vazia, sem pasta de pedidos | abre, só com o aviso |
| brief de outra branch, sem pasta de pedidos | abre, só com o aviso |
| brief desta branch, sem pasta de pedidos | recusa, com e sem `--brief` (A2) |

O último caso só alcança quem escreveu um brief para a própria branch. Recusar ali é o lado seguro: se abrisse, bastaria tirar o pedido do lugar para pular a conferência.

Dois briefs de código na mesma branch, também executado:

- Se um deles cobre o diff inteiro, passar esse funciona, mesmo que não seja o primeiro sugerido.
- Se o diff soma os dois, nenhum dos sugeridos funciona. Com um terceiro brief selado que declara tudo, a recusa passa a sugeri-lo e o PR abre.

O efeito que o autor declarou está correto e é aceitável: antes, a saída era omitir a opção, que é o contorno que o item fecha. O custo é selar mais um brief. Nos briefs dos últimos 3 dias, 15 de 123 branches não têm um brief único que cubra todos os arquivos declarados. É um teto: compara os textos declarados, não o diff na hora de abrir o PR, e conta palavras soltas da linha como se fossem arquivos.

A1 e A2 são texto de mensagem: a recusa está certa e nada abre indevidamente, por isso não bloqueiam.

afrouxamento real: nenhum; a conferência de escopo, antes opcional, passa a ser exigida quando há brief selado, e nenhuma conferência existente saiu ou ficou mais fraca. A mudança em `tests/test_forge_abrir_pr.py` só acrescenta o aviso novo ao que o teste espera, sem perder asserção.

Não testado: link simbólico quebrado na pasta de briefs.

- ci: 04668d84069c3799c21abd5d2d9f14f9a79505d5 verde

Os checks foram lidos com o PR nesse head: suíte nas 10 partes, mutação das duas specs do item e catraca passaram; só faltava o parecer. À mão, os dois módulos do item: 88 testes, rc=0.
