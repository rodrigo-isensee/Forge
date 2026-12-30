---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-hook-portao-pelo-resultado
commit: 0b78e9a5a963832e030ebb23c34a99c48306c687
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: PR 2018, a trava decide pelo resultado da edição (v052 E900.1176, E900.1186)

## Parecer
Aprovado, sem achado aberto.

## Revalidação (v052 E900.1186)
Delta lido: 6f4ffe2d71005a436f1bcd208fd201476a9afdec..0b78e9a5a963832e030ebb23c34a99c48306c687, 27 linhas em `hooks/conformidade.py`, mais `docs/hooks.md`, o fragmento, dois arquivos de teste e três specs de mutação.

**O recomendado da 1.ª rodada (A1) fechou?** Sim. A troca da quebra CRLF pela simples virou a função `quebra_simples`, usada pelas três guardas. A da linha de portão só passou a chamá-la, com a mesma conta. A da linha protegida e a da decisão do dono conferem o texto do arquivo como está e, somado a ele, o texto com a quebra simples; basta um recusar.

**Os três consertos seguem iguais?** Sim. O corpo de `forma_decisao` é o que estava em `acrescenta_decisao`, sem mudança de regra, e as três leituras da linha protegida continuam. O Write segue conferido só no texto do arquivo.

**Muda a resposta no arquivo de quebra simples?** Não. Sem CRLF os dois textos são o mesmo e o conjunto confere uma vez só.

**Prova:** comparei as três guardas do head com as de e1d7b3066d16792e0bfae38273d6b50f2637b7cd em 15.000 sorteios de semente fixa, com pedidos de quebra simples, CRLF e mista:

- recusa que sumiu: zero, nas três guardas;
- resposta que mudou com quebra simples: zero; na linha de portão, zero em qualquer quebra;
- recusas novas, só com CRLF ou mista: 926 na linha protegida e 450 na decisão; nas 1.376, a versão anterior já recusava a mesma edição no mesmo pedido de quebra simples. É a paridade pedida, sem critério novo.

**Teste rodado:** `tests.test_portao_pelo_resultado`, 4 testes, OK. A suíte e a mutação são as do CI, com os cinco mutantes novos (M1181A a M1181E) nas specs verdes.

## 1.ª rodada (v052 E900.1176, sobre e1d7b3066d16792e0bfae38273d6b50f2637b7cd)
Aprovado, com um recomendado (A1, a quebra CRLF tratada só na linha de portão), fechado acima.

- Os três consertos só apertam contra a develop: em 15.000 edições sorteadas, nenhuma recusa da base sumiu e nenhuma recusa nova ficou sem motivo no resultado.
- Um PR só se justifica: os três usam a mesma função (`edicoes_em_ordem`), cada um parte do código do anterior e o comportamento é um só.
- Custo aceitável: num pedido sintético de 1,1 milhão de letras, as três guardas somadas levaram 0,22 s na edição com texto e 0,41 s na de texto vazio.

afrouxamento real: não. As conferências de antes continuam todas e a leitura nova só acrescenta recusa; o rótulo é pedido só porque o PR toca arquivo de controle.

- ci: 0b78e9a5a963832e030ebb23c34a99c48306c687 verde
