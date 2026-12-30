---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-diz-o-que-houve
commit: 705a5c7d6698aa7985e253419c99eba9e5391511
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, o fechamento diz o que houve e confere de novo se a base anda na junção (E900.1046, PR 1996)

## Escopo lido
Revalidação. A primeira rodada (E900.1019) aprovou `1ec258687` e não viu que a repetição não levava o número do PR; a segurança viu e reprovou. Delta lido agora: `1ec258687..705a5c7d6`, em `bin/forge-fechar`, no teste, nas três specs de mutantes do item e no fragmento do changelog. Além do texto do delta, segui o número do PR por todos os passos que ele alcança.

## Achados
- A1 (recomendado) bin/forge-fechar:3258 · Na repetição com o head já na base, a releitura do PR que falha conta como "não fechado": o fechamento termina com código 0 sem dizer que não leu. Reproduzido. Nada indevido é juntado. Cabe na mesma linha: parar também quando a leitura falha.
- A2 (recomendado) bin/forge-fechar:1720 · O comentário de `ler_pr_antes_do_merge` lista o que ela define e não cita `mesclado_por`, que ela agora também define e de que o passo 6 inteiro depende. Completar a lista na mesma linha.

## O número do PR, passo a passo
| Passo | O que acontece com o PR da primeira rodada |
|---|---|
| Opções | a opção interna exige número só de dígitos; sem ele, para antes de qualquer chamada |
| 1 e 2 | cadeia refeita; a parada cita o PR que existe, sem dizer que nenhum foi aberto |
| 3, head fora da base | a lista é lida uma vez e serve à conferência, ao 2b e ao reuso. Só segue com esse PR aberto, ou juntado na base alvo com o head conferido. Fechado, ausente, trocado ou juntado com outro head: para antes do 2b |
| 3, head já na base | para se o PR consta fechado; leitura que falha segue (A1) |
| 2b | com a base trazida, o recomeço leva a opção interna e o número, e o passo 3 confere de novo no head novo |
| Criação de PR | não é alcançada na repetição: com o PR aberto na lista, ele é o reusado; com dois abertos, para |
| 4 e 5 | leem checks, título, corpo e rótulo por esse número |
| 6a, 6b e 6 | releem estado, base e head pelo número. Fechado para na hora; juntado por outra sessão segue para a conferência de head, base e commit de merge |
| Teto | a segunda recusa para, com a contagem levada nos argumentos |

O limite declarado pelo autor (PR fechado entre a leitura da lista e o envio do 2b) se confirma pela leitura: a base sobe para a branch, e o passo 3 do recomeço para sem abrir outro PR.

## As esperas do passo 6
- A espera da catraca e a do estado de merge releem o PR a cada volta, depois de julgar o que leram. Verde e CLEAN continuam sendo as únicas saídas para o merge; a saída nova só existe com o PR já juntado, e aí o merge não é pedido.
- `mesclado_por` nasce vazio no começo do script, não vem do ambiente e só é ligado por uma leitura que mostrou o PR juntado. Tirar o zeramento que havia no passo 6 é o que deixa valer o que o 6a e o 6b leram.
- A conferência da base é pulada só nesse caso. A de head, base e commit de merge, no fim do passo 6, vale para todos os caminhos dele.

## A frase da parada
A função nova só troca texto; o código de saída e a parada não dependem dela. Leitura que falha ali acrescenta o aviso de que o PR não foi relido e mantém a frase. As paradas da promoção também passam por ela, sem mudança de decisão.

## Legibilidade e tamanho
O item soma 150 linhas em `bin/forge-fechar` (117 acrescentadas e 33 removidas), no limite. As linhas 368, 1729 e 3258 são densas, no estilo do arquivo, e os comentários encurtados mantêm o motivo de cada trecho. Os dois achados cabem nas linhas que já existem, sem cortar nada.

## Testes
Os 17 testes novos cobrem o PR fechado antes e depois do envio do 2b, trocado, juntado com outro head e com o head conferido, e a outra sessão nas esperas do passo 6. As specs do item estão verdes no CI. O ramo da leitura que falha em A1 não tem teste.

## Afrouxamento
afrouxamento real: não. O delta só acrescenta paradas. O que é pulado (as esperas, a base e o merge) é pulado apenas com o PR já lido como juntado, e a conferência final de head, base e commit de merge permanece.

## Provas
- `python3 -m unittest tests.test_fechar_diz_o_que_houve`: 46 testes, OK.
- Uma sonda própria para A1, em repositório, remoto e `gh` descartáveis: código 0, um PR criado e só a junção recusada da primeira rodada.
- A suíte e a mutação são as do CI; não foram refeitas aqui.

## Parecer
Aprovado, com dois achados recomendados. O defeito que reprovou a rodada anterior está corrigido: não achei caminho em que a repetição abra ou junte outro PR.

- ci: 705a5c7d6698aa7985e253419c99eba9e5391511 verde

O único check pendente é o que espera o parecer.
