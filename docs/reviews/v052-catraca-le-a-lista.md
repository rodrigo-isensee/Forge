---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-catraca-le-a-lista
commit: 02787726613a139731bf0c36b758b6bd0447f292
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, etapa E900.1182 (PR 2011, volta 1: só o que mudou)

Aprovado. A linha `Rótulo: sem afrouxamento` barra tudo o que a develop barra, e o bloqueante da rodada anterior (E900.1149) está corrigido. O afrouxamento que resta está descrito direito no PR e depende do dono.

afrouxamento real: sim. A lista da main, as seções e a linha do teto passam a aceitar duas formas que a develop recusa, as duas à vista na página. A linha do rótulo não afrouxa, e o passo que exige o rótulo do dono para arquivo protegido não muda no diff.

- ci: 02787726613a139731bf0c36b758b6bd0447f292 verde
Suíte (10 partes), mutação (9 specs do diff), instalação e conferência da catraca verdes. Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

Delta lido: `d8cf201d0d0e3da1b78a4bf0cf038e3bc7bca209..02787726613a139731bf0c36b758b6bd0447f292`, um commit e cinco arquivos.

## Achados
- A3 (recomendado) tests/catraca.py:2026 · da rodada anterior, segue aberto: comentário fechado no meio da linha com crase ou quebra de linha dentro corta a leitura, e o item visível abaixo é recusado; a develop o aceita (reproduzido). É aperto, não afrouxa.

## Para o dono: o que passa a ser aceito
1. **Sinal de abertura de comentário que é só texto.** Um item da lista da main, ou uma seção, passa a contar mesmo depois de um `<!--` citado em código, escapado com barra ou dentro de um atributo HTML de uma linha. Quem lê a página vê o item ou a seção: sim.
2. **Quebra de linha feita só com CR.** Um item, uma seção ou a linha do teto passa a contar quando a linha começa depois de um CR sozinho. Quem lê a página vê a linha: sim.

As duas corrigem uma recusa indevida de texto visível. Nenhuma forma escondida passou a contar nas sondas.

## A linha do rótulo barra tudo o que a develop barra?
Sim, por leitura e por medida.

- **Leitura.** `antes` é o mesmo texto que a develop examina: o corte em `k` não muda o resultado, porque depois do último `-->` não há comentário fechado. A expressão nova aceita tudo o que a antiga aceita, e o qualificador do modelo voltou à classe da develop. A linha encontrada em qualquer das duas leituras barra.
- **Medida.** 25.000 corpos aleatórios, com peças diferentes das do autor (separadores de linha, linha partida, acento decomposto): a develop barra 8.038, e nenhum deixa de barrar.
- **Casos anteriores.** O bloqueante do review, o do QA e as grafias da linha do modelo citadas pelos três pareceres:

~~~text
fecho com exclamação no meio da linha | develop barra  | head barra
cerca recuada, conteúdo na coluna 0   | develop barra  | head barra
atributo de várias linhas             | develop barra  | head barra
modelo com imagem                     | develop barra  | head barra
modelo com entidade nos parênteses    | develop barra  | head barra
modelo com crase no qualificador      | develop barra  | head barra
linha comum do modelo                 | develop aceita | head aceita
entidade no nome                      | develop aceita | head barra
~~~

O custo está declarado no PR: segue recusada a linha que a página esconde de um jeito que a develop não reconhece.

## As duas formas estão descritas direito no PR?
Sim.

- Nas mesmas sondas, 2.470 corpos com item e 283 com seção são recusados pela develop e aceitos no head. Em todos, o sinal de abertura aparece como texto na leitura do head: é a forma 1.
- A forma 2 saiu de casos dirigidos: item, seção e linha do teto depois de CR, recusados na develop e aceitos no head.
- Na página do GitHub (`gh api markdown`, modo gfm), 8 casos dirigidos de item e seção e uma amostra de 150 corpos aleatórios que mudam de resposta: o texto aparece em todos.
- A ressalva do PR sobre as seções (só com um fecho mais abaixo) confere: sem o fecho, a develop já aceita.
- O fragmento do changelog diz o mesmo que o PR.

## Testes e specs do delta
- O teste novo cobre 19 formas que a develop barra. Quatro casos antigos trocaram a linha comum pela grafia com entidade, que só a leitura nova reconhece: continuam medindo essa leitura.
- Há mutante para cada parte da leitura de antes e para cada lado da busca. As trocas na spec antiga acompanham o texto novo do código.

## Provas e limites
- `python3 -m unittest tests.test_catraca_corpo_do_pr` no head: 12 testes, `OK`.
- Tempo da linha do rótulo com corpos repetitivos de 65.536 caracteres (10 padrões, com e sem fecho no fim): nenhum passou de 1 segundo.
- As sondas simulam o git e a API. A comparação aleatória não prova que não haja outra forma na lista e nas seções; na linha do rótulo, a leitura do código cobre isso.
- As medidas de 80.000 corpos citadas no PR não foram refeitas; as daqui são independentes e apontam o mesmo.

## Parecer
Aprovado. O A3 não devolve. O merge ainda depende do rótulo do dono, pelas duas formas acima.
