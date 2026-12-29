---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-corpus-transcript
commit: d8af2a595245e397e2a46e0c054a21d27fc8224c
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: corpus das formas de linha do transcript (PR 1960, E900.797)

Base `ec310651ee0971145502711511a7781c49158944`. O diff tem quatro arquivos novos (corpus, teste, spec de mutantes e fragmento do changelog); nenhum hook muda.

- ci: d8af2a595245e397e2a46e0c054a21d27fc8224c verde
<!-- gh pr checks 1960: concluídos verdes fora "bateria (espera parecer)", que espera o parecer; três jobs de push na develop e a cobertura informativa pulados. -->

afrouxamento real: nenhum. O diff só acrescenta arquivos; `hooks/`, `bin/`, `.githooks/`, o CI, a catraca e `tests/config.json` não mudam, e nenhum teste sai ou é alterado. O teste novo importa os testes dos dois hooks, o que no `bin/forge-mutante` só aumenta o que roda quando um deles muda.

## Achados

- A1 (recomendado) tests/corpus/transcript-formas.json:3 · faltam formas que os hooks leem (sem origin, da IDE; resultado de ferramenta; fala em blocos): mudar a decisão delas deixa o corpus verde. Os testes de cada hook as têm; quem simplificar não pode se guiar só pelo corpus.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: o corpus guarda o que cada trava decide hoje | `test_vigia_decide_como_hoje`, `test_segundo_plano_decide_como_hoje` | as três respostas do vigia e as duas do segundo_plano | passou |
| CA-2: mudar a decisão de uma trava deixa a forma certa vermelha | mutação em cópia descartável | cada condição declarada na spec | passou |
| CA-3: forma nova sem resultado declarado não passa | sondas no corpus | sem nenhum, sem um dos dois | passou |
| CA-4: o corpus não esvazia em silêncio | `test_corpus_inteiro_e_com_as_duas_respostas` | 14 formas e zero formas | passou |

## Cenários e resultado real

Só o módulo `tests/test_corpus_transcript.py` rodou no computador (carga alta): 3 testes, OK, em 2,5 s.

### Mutação feita pelo QA
Cópia descartável no scratchpad, uma troca por vez, com o trecho de `tests/mutantes/v052-corpus-transcript.json`; não é a saída do `bin/forge-mutante`, que ficou com o CI. Controle verde. As 14 trocas ficaram vermelhas, todas por asserção (nenhuma por erro):

| Troca (arquivo e decisão mudada) | Formas que caíram |
|---|---|
| vigia: fala que esperou na fila deixa de contar | a fala da fila |
| vigia: `isMeta` deixa de excluir | `isMeta` sem origin |
| vigia: sidechain deixa de excluir | a tarefa que abre o subagente |
| vigia: marcas de compactação deixam de excluir | resumo de compactação na sessão principal |
| vigia: qualquer origin passa a contar | notificação de tarefa na sessão principal |
| vigia: só o tipo `user` decide | os dois `isMeta`, a tarefa do sidechain, as duas notificações e os dois resumos |
| vigia: passa a ler o aviso na fila | os quatro avisos na fila |
| vigia: passa a ler o registro da fila | `queue-operation` |
| vigia: gravação em sidechain deixa de baixar a lista | a chamada que grava o registro |
| vigia: nada conta | 14 das 15 (a que grava o registro segue `registra`) |
| segundo_plano: linha fora de sidechain passa a valer | notificação e aviso na fila da sessão principal |
| segundo_plano: `isMeta` anula a notificação | notificação no subagente |
| segundo_plano: aviso na fila deixa de terminar o shell | aviso na fila do subagente |
| segundo_plano: toda linha `user` vira notificação | tarefa do sidechain e resumo no subagente |

Somadas, as trocas derrubam as 15 formas.

### Forma nova e corpus mexido
| Sonda | Resultado |
|---|---|
| forma nova sem `vigia` nem `segundo_plano` | vermelho (erro na forma nova) |
| forma nova sem um dos dois resultados | vermelho (erro na forma nova) |
| forma nova com resultado errado | vermelho (falha na forma nova) |
| uma forma apagada; corpus vazio | vermelho (`test_corpus_inteiro_e_com_as_duas_respostas`) |

### Sondas fora da spec (base do achado)
Seguiram verdes no corpus: linha sem origin deixar de contar; guarda de resultado de ferramenta removida; texto que abre com `<` passar a contar; fala em blocos deixar de contar; lançamento aceito de linha que não é `user`; linha sem `isSidechain` valer como subagente; todo `attachment` virar notificação. Lidos (não rodados) em `tests/test_vigia.py` e `tests/test_hook_segundo_plano.py` casos para: sem origin, resultado de ferramenta, blocos, sem `isSidechain` e `attachment` de outro modo. Para o texto com `<` e o lançamento fora de `user` não verifiquei.

### O que o job de mutação do CI prova
`mutação (specs do diff) (tests/mutantes/v052-corpus-transcript.json)`, check-run 162535431047, `success` no head `d8af2a595`. O job roda o `bin/forge-mutante` com `--base` no primeiro pai do merge, e só passa com saída 0. A spec é nova no diff e o corpus é apoio de teste, então as 14 entradas rodam (pelo código de `dirigir` e `no_diff`). Saída 0 quer dizer: controle verde e nenhum mutante vivo, inválido ou sem veredito; a spec não declara equivalente, logo os 14 morreram.

Não prova: qual forma caiu, se a morte foi por asserção ou por exceção (as duas contam), nem cobertura de condição sem mutante. O log do job não foi lido (host fora da lista liberada); a contagem vem da spec somada à regra de saída, não de linha lida.

### Vermelho antes do verde
`bin/forge-testes --vermelho ec310651ee0971145502711511a7781c49158944 --modulos test_corpus_transcript`:

```
vermelho: base=ec310651ee09 head=d8af2a595245 módulos=test_corpus_transcript (restrito por --modulos)
revertidos à base: changelog.d/v052-corpus-transcript.md, tests/corpus/transcript-formas.json
mantidos no HEAD: tests/mutantes/v052-corpus-transcript.json, tests/test_corpus_transcript.py
test_corpus_transcript · sem veredito (prazo, sinal ou executor sem registro em B)
contagem: sem veredito=1
```

Sem veredito, e não vale como vermelho: o teste guarda o comportamento atual, não há implementação a reverter, e na base o módulo não carrega sem o corpus. A prova de que o teste falha é a mutação acima.
