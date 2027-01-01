---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-rascunho-no-brief
commit: 75fb5e81631d51e8a48695a24045e371464cb448
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, E900.1346 (PR 2037, rascunho no primeiro commit no brief)

Aprovado. O brief de código do Forge e a seção do guia passam a dizer a mesma coisa: o PR nasce em rascunho no primeiro commit. É só texto fixo, sem condição nova, e o brief de parecer e o de projeto ficam como estavam.

afrouxamento real: não. A proibição de abrir PR antes da entrega encolhe por ordem do dono, que troca a decisão anterior dele, e nenhum controle do merge muda. O risco é gastar mais rodadas de CI por entrega.

## Achados
- A1 (recomendado) docs/fechamento-integrador.md:23 · O passo 3 ainda diz "o rascunho que o autor abriu na entrega", momento que a linha 33 mudou. Sugestão: "o rascunho que o autor abriu".
- A2 (recomendado) agents/tech-lead.md:38 · Diz que o PR nasce em rascunho depois dos pareceres aprovados, o contrário do brief novo. O PR 2033 já corrige a linha. Sugestão: juntar os dois em seguida.

## O invariante
`Não abra PR para ver o CI` segue no guia e em `tests/config.json`, que o diff não toca. O alcance é menor: antes valia para todo PR anterior à entrega; agora vale para o PR descartável, além do da entrega. É uma regra de custo, não um portão. O guia mantém o freio, juntar os commits depois do primeiro envio (`R-CUSTO`), e pareceres, checks e rótulo seguem exigidos no head final.

## O passo 3
Não precisa sair aqui. O trecho é um exemplo ("inclusive o rascunho..."): o passo reusa o PR aberto, qualquer que seja a hora em que nasceu, e a seção mudada diz isso. A frase está velha, mas não leva ninguém a agir errado.

## O PR 2033
Os textos combinam: os dois mandam abrir no primeiro commit, e o 2033 acrescenta "com o módulo verde" e o comando `--primeiro-commit`. Este PR não cita a opção, que ainda não está na develop. A junção de teste, feita antes de os dois receberem a develop nova (`git merge-tree`, este em 897f3cc8f02822e7aeafe76e32b7fb06c57e9b06 e o 2033 em ed4382eaf1feb51373dd3daaba3d1e9dd8d9a670), saiu sem conflito.

## A nota da prova pendente
A versão curta mantém a instrução (`pendente até o PR`, não `não cumprido`) e tira a afirmação de que a branch não tem PR, que deixava de valer na entrega.

## CI
- ci: 75fb5e81631d51e8a48695a24045e371464cb448 verde

Run 52867728652: as dez partes da suíte, a mutação da spec do diff e a instalação passaram.

O código foi lido em 897f3cc8f02822e7aeafe76e32b7fb06c57e9b06. O head atual só traz a develop 09edac6ee609e39d2ae9f36a74481c164a04fc41 por merge: o diff do PR contra ela tem o mesmo patch-id nos dois heads (0abb0a0ee21b5971639ead2ea7aeec5087ae9ef8).

Rodados à mão no head lido: `tests.test_brief_rascunho_primeiro_commit` (4), `tests.test_brief_prova_possivel` e `tests.test_pre_envio_brief` (54 juntos), todos verdes.
