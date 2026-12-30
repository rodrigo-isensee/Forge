---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-catraca-le-a-lista
commit: c6727e4c1b3d0d03a20f8397d5e3592695683d7d
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 2
data: 2026-12-30
---
# QA: v052, etapa E900.1150 (PR 2011, a catraca lê o corpo do PR como a página mostra)

Reprovado por um bloqueante: há uma linha `Rótulo: sem afrouxamento` que a página mostra, a develop barra e a branch deixa passar.

afrouxamento real: sim. A branch aceita corpos que a develop recusa (as três formas declaradas e outras fora da lista, abaixo). A exigência do rótulo do dono para arquivo protegido é outro passo, que o diff não toca: o que fica mais fraco é o passo do texto e a lista da main.

- ci: c6727e4c1b3d0d03a20f8397d5e3592695683d7d verde
`gh pr checks 2011` no head: suíte nas 10 partes, mutação (8 specs do diff), instalação e conferência da catraca verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

## Achados
- A1 (bloqueante) tests/catraca.py:2046 · cerca com recuo de 1 a 3 e conteúdo na coluna 0: a página mostra `<!--` e a linha `Rótulo: sem afrouxamento` como código, a develop barra e a branch aceita; na dúvida o texto deveria ficar. Passos na seção A1.
- A2 (recomendado) tests/catraca.py:2068 · a lista "Deixa de recusar algo" do PR está incompleta: aceitam agora `<a title="<!--">` antes do item, CR sozinho antes do item e outras grafias da linha do modelo (barra, etiqueta, link, crase, invisível). A página mostra o item ou a linha do modelo.
- A3 (recomendado) tests/catraca.py:2106 · seção e item à vista passam a ser recusados (cerca em citação, cerca na linha do marcador, cerca recuada com conteúdo na coluna 0) e a mensagem manda preencher a seção já preenchida, sem dizer o que corrigir.

## A1: passos, esperado e obtido
Severidade média: exige uma construção incomum e o rótulo do dono continua exigido por outro passo. Dono: autor da branch.

Corpo de mentira (cinco linhas; a primeira cerca tem um espaço antes):

~~~text
 ```
<!--
Rótulo: sem afrouxamento
 ```
~~~

Chamada: `violacoes_do_rotulo_declarado` com o diff mexendo em `tests/catraca.py` e o PR sem rótulo, na develop (5aaf8f115f4a) e no head.

~~~text
cerca-indentada-1        | rotulo | develop=recusa head=aceita
cerca-indentada-3        | rotulo | develop=recusa head=aceita
cerca-indentada-atributo | rotulo | develop=recusa head=aceita
cerca-indentada-depois   | rotulo | develop=recusa head=aceita
cerca-col0-controle      | rotulo | develop=recusa head=recusa
~~~

A página (`gh api markdown`, modo gfm, com esse corpo):

~~~text
<pre class="notranslate"><code class="notranslate">&lt;!--
Rótulo: sem afrouxamento
</code></pre>
~~~

- Esperado: recusa, como na develop, porque a linha aparece.
- Obtido: aceita. `fim_da_cerca` devolve dúvida para a cerca recuada com conteúdo fora do recuo; no modo que barra a leitura segue por dentro do bloco, toma o `<!--` por comentário sem fecho e apaga o resto do corpo.
- Variantes: cerca `~~~` com recuo 3; etiqueta de várias linhas no lugar do `<!--`; a cerca fechada antes da linha (a linha fica em parágrafo comum e também some).

## A2: fora da lista (lado a lado)
~~~text
atributo-com-abertura | lista  | develop=recusa head=aceita   <a title="<!--">x</a> e o item na linha de baixo
cr-solto              | lista  | develop=recusa head=aceita   texto, CR sozinho, item
escape-parenteses     | rotulo | develop=recusa head=aceita   ...sem afrouxamento real \(catraca\)
modelo-com-b          | rotulo | develop=recusa head=aceita   ...sem afrouxamento <b>real</b> (catraca)
modelo-com-link       | rotulo | develop=recusa head=aceita   ...sem afrouxamento [real](u) (catraca)
modelo-crase-fora     | rotulo | develop=recusa head=aceita   ...sem afrouxamento `real (catraca)`
modelo-invisivel      | rotulo | develop=recusa head=aceita   hífen opcional dentro de "real"
~~~

## As três formas declaradas (todas confirmadas)
~~~text
crase  | lista       | develop=recusa head=aceita
cerca  | lista       | develop=recusa head=aceita
escape | lista       | develop=recusa head=aceita
crase, cerca, escape | secoes e t1 | develop=recusa head=aceita   (só quando há um comentário depois; sem ele a develop já aceitava)
sem-fecho            | rotulo      | develop=recusa head=aceita
fecho-exclamacao     | rotulo      | develop=recusa head=aceita
atributo             | rotulo      | develop=recusa head=aceita
entidade-parenteses  | rotulo      | develop=recusa head=aceita
~~~

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Lista visível conta, escondida não | CT-01 | comentário, código, entidade, sem fecho | passou |
| Linha que barra e a página mostra continua barrando | CT-02 | cerca recuada | falhou (A1) |
| Corpo no modelo de hoje passa igual | CT-03 | modelo preenchido e vazio | passou |
| A mensagem de recusa diz o que corrigir | CT-04 | recusa por dúvida | falhou em parte (A3) |
| Corpo de 65.536 caracteres responde no prazo | CT-05 | tamanho máximo | passou |

## Cenários e resultado real
CT-01, lista da main:

~~~text
visivel              | develop=aceita head=aceita
em-comentario        | develop=recusa head=recusa
em-codigo-cerca      | develop=aceita head=aceita
em-codigo-crase      | develop=aceita head=aceita
item-com-entidade    | develop=recusa head=recusa
comentario-sem-fecho | develop=recusa head=recusa
~~~

CT-03, modelo de `.github/pull_request_template.md`: preenchido, com a linha do modelo, aceito nos dois; com `sem afrouxamento` sem o `real (catraca)`, recusado nos dois; vazio, recusado nos dois por seção.

CT-04, recusa nova (develop aceita, head recusa): cerca recuada com conteúdo na coluna 0, cerca em citação e cerca na linha do marcador, em `secoes` e na lista; `<!--` solto no meio da linha, em `secoes`. Mensagem obtida para uma seção preenchida e visível:

~~~text
R-CONTRIB: PR sem a seção 'Como medir' preenchida (mínimo de 20 caracteres fora de comentários). ... Corrigir: preencha '## Como medir' no corpo do PR
~~~

Fica como recomendado: erra para o lado que recusa e o autor relata 1.724 corpos reais sem mudança (medida não refeita aqui). O critério de reversão escrito no PR ("recusar um corpo legítimo que hoje aceita") alcança estes casos.

CT-05: 21 peças repetidas até 65.536 caracteres, além das do teste: a pior leitura levou 0,1 s.

## Varredura
Comparação aleatória develop x head (semente fixa; 150 mil corpos por conferência na lista e nas seções, 120 mil na linha do rótulo e no teto), só na direção "develop recusa, head aceita". No teto nenhum caso. A varredura encolhe cada achado e não chegou sozinha ao A1, que saiu da leitura do código: ausência de outro caso não está provada.

## Prova dos testes
~~~text
vermelho: base=5aaf8f115f4a head=c6727e4c1b3d módulos=test_catraca_corpo_do_pr (restrito por --modulos)
revertidos à base: changelog.d/v052-catraca-le-a-lista.md, tests/catraca.py
contagem: não prova (passa na base)=2; prova (asserção)=9
~~~

Os 11 testes passam no head. `bin/forge-mutante --cobertura --base 5aaf8f115f4a` no head: as guardas mudadas saem `coberta` ou `isenta`, sem linha descoberta; a execução dos mutantes é a do CI, verde nas 8 specs. Nenhum teste nem mutante cobre o caso do A1.

A develop andou depois da base do brief (6f2e26c511): muda `bin/forge-check` fora das funções usadas aqui e não muda `tests/catraca.py`.
