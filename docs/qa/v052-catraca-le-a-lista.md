---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-catraca-le-a-lista
commit: 02787726613a139731bf0c36b758b6bd0447f292
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-30
---
# QA: v052, etapa E900.1183 (PR 2011, volta 1: a catraca lê o corpo do PR como a página mostra)

Aprovado. O bloqueante da rodada anterior (A1, cerca recuada) está resolvido: na linha do rótulo, o que a develop barra a branch barra. Fica um recomendado de severidade baixa (A3).

afrouxamento real: sim. Na lista da main e nas seções a branch aceita corpos que a develop recusa: item ou seção depois de um sinal de abertura de comentário que é texto (crase, cerca, escape, atributo) ou depois de uma quebra feita só com CR. Nas formas conferidas a página mostra o item e a seção ao leitor. A linha do rótulo não fica mais fraca. A exigência do rótulo do dono para arquivo protegido é outro passo, que o diff não toca.

- ci: 02787726613a139731bf0c36b758b6bd0447f292 verde

`gh pr checks 2011` no head: suíte nas 10 partes, mutação (9 specs do diff), instalação e conferência da catraca verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

## Achados
- A3 (recomendado) tests/catraca.py:2106 · seção e item à vista são recusados (cerca em citação, cerca na linha do marcador, cerca recuada com conteúdo na coluna 0) e a mensagem manda preencher a seção já preenchida, sem dizer o que corrigir. Aberto; o diff desta volta não toca o trecho.

## Achados anteriores
| Achado | Situação | Prova |
|---|---|---|
| A1 cerca recuada apagava a linha do rótulo | resolvido | CT-02: 5 variantes recusadas nos dois lados |
| A2 lista "Deixa de recusar algo" incompleta | resolvido | as grafias da linha do modelo voltaram a barrar (CT-02); atributo e CR entraram no texto do PR (CT-06) |
| A3 recusa sem dizer o que corrigir | aberto, baixo | trecho sem mudança nesta volta |

## Delta conferido
`d8cf201d0d0e3da1b78a4bf0cf038e3bc7bca209..02787726613a139731bf0c36b758b6bd0447f292`: `tests/catraca.py` (só `violacoes_do_rotulo_declarado`), o fragmento de changelog, duas specs de mutantes e `tests/test_catraca_corpo_do_pr.py`. A develop (6cfa03ff01fe) não muda `tests/catraca.py` desde a base do brief (5aaf8f115f4a).

A função passa a ler o corpo duas vezes e barra se a linha aparece em qualquer leitura. Por leitura do código, a primeira é o mesmo texto da develop (o corte depois do último fecho de comentário não muda o resultado da expressão) e a expressão nova casa tudo o que a antiga casava.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Lista visível conta, escondida não | CT-01, CT-06 | comentário, código, entidade, sem fecho | passou |
| Linha que barra e a página mostra continua barrando | CT-02, CT-07 | cerca recuada, grafias do modelo | passou |
| Corpo no modelo de hoje passa igual | CT-02 (linha do modelo) | linha do modelo | passou |
| A mensagem de recusa diz o que corrigir | CT-04 (rodada anterior) | recusa por dúvida | falhou em parte (A3, baixo) |
| Corpo de 65.536 caracteres responde no prazo | CT-05 | tamanho máximo | passou |

## Cenários e resultado real
CT-02, linha do rótulo, diff em `tests/catraca.py` e PR sem rótulo (develop 5aaf8f115f4a e head):

~~~text
cerca-indentada-1          develop=recusa head=recusa
cerca-indentada-3          develop=recusa head=recusa
cerca-til-3                develop=recusa head=recusa
cerca-indentada-atributo   develop=recusa head=recusa
cerca-indentada-depois     develop=recusa head=recusa
escape-parenteses          develop=recusa head=recusa
modelo-com-b               develop=recusa head=recusa
modelo-com-link            develop=recusa head=recusa
modelo-crase-fora          develop=recusa head=recusa
modelo-invisivel           develop=recusa head=recusa
modelo-legitimo            develop=aceita head=aceita
~~~

CT-07, comparação aleatória na linha do rótulo (semente fixa): `corpos=95510 develop_recusa=17623 develop_recusa_e_head_aceita=0 so_head_recusa=5473`.

CT-05: 15 peças repetidas até 65.536 caracteres, com e sem fecho de comentário no fim: pior leitura 0,11 s.

CT-06, as formas que aceitam mais que a develop, na lista (item) e na seção, com a página (`gh api markdown`, modo gfm):

| Forma antes do item ou da seção | develop | head | A página mostra o item e a seção? |
|---|---|---|---|
| `<!--` entre crases | recusa | aceita | sim |
| `<!--` em cerca | recusa | aceita | sim |
| `<!--` escapado com barra | recusa | aceita | sim |
| `<!--` em atributo de uma linha | recusa | aceita | sim |
| quebra de linha só com CR | recusa | aceita | sim |

Nos quatro primeiros casos a seção foi testada com um `-->` mais abaixo, que é quando a develop a recusava.

## Prova dos testes
`python3 -B -m unittest tests.test_catraca_corpo_do_pr` no head: `Ran 12 tests in 1.596s`, `OK`.

`bin/forge-testes --vermelho d8cf201d0d0e3da1b78a4bf0cf038e3bc7bca209 --modulos test_catraca_corpo_do_pr`:

~~~text
vermelho: base=d8cf201d0d0e head=02787726613a módulos=test_catraca_corpo_do_pr (restrito por --modulos)
revertidos à base: changelog.d/v052-catraca-le-a-lista.md, tests/catraca.py
tests.test_catraca_corpo_do_pr.Declaracao.test_o_que_a_leitura_de_antes_barra_segue_barrado · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=11; prova (asserção)=1
~~~

`bin/forge-mutante --cobertura --base d8cf201d0d0e3da1b78a4bf0cf038e3bc7bca209`:

~~~text
base=d8cf201d0d0e3da1b78a4bf0cf038e3bc7bca209 mb=d8cf201d0d0e3da1b78a4bf0cf038e3bc7bca209 rev=02787726613a139731bf0c36b758b6bd0447f292
spec editada · tests/mutantes/v049-catraca-pr-texto-rotulo-2.json
coberta · tests/catraca.py:2522 · tests/mutantes/v049-catraca-pr-texto-rotulo-2.json, tests/mutantes/v052-catraca-le-a-lista-5.json · declarado, não provado
~~~

Na linha `coberta`, os identificadores dos mutantes foram omitidos. A execução dos mutantes é a do CI, verde no head (inclui a spec `v052-catraca-le-a-lista-5.json`). As entradas dos testes trocadas por entidade no nome do rótulo separam as duas leituras; as que antes esperavam "não conta" e a develop barrava passaram para o teste do que segue barrado.
