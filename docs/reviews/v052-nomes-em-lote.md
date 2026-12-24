---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-nomes-em-lote
commit: 1a3ce35ed42363fb75b4d852bd18fab623755a3f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v052, nomes dos pareceres conferidos em lote (E900.50, PR 1740)

## Achados

- A1 (recomendado) bin/forge-check:3072 · com `diff.orderFile` ou `diff.ignoreSubmodules=all` na config, o lote e a leitura um a um dão listas diferentes (reproduzido); a conferência do parecer não muda. Declarar o limite na docstring ou usar o `diff-tree` também na leitura de um só.

## Parecer
Aprovado, sem bloqueante.

afrouxamento real: não. Nenhuma guarda sai nem muda: o lote só enche o cache que a leitura um a um já usava, e o que não vem inteiro e como pedido fica fora dele e segue pelo código de antes.

**O lote dá a mesma lista, na mesma ordem?** Sim, com a config padrão. Comparei o lote com a leitura um a um em repositórios de brinquedo: 300 comparações sorteadas, nenhuma diferença, com merge, merge de três pais, commit vazio, commit sem pai, tag, árvore no lugar de commit, sha ausente, link simbólico, troca de modo, e nomes com espaço, acento, quebra de linha e forma de sha. Também iguais: submódulo alterado, `refs/replace`, clone raso, clone parcial e árvore apagada; nos dois últimos o lote inteiro é descartado e a resposta sai um a um.

**E com a config pessoal do git?** Ensaiei as duas que o PR deixou sem teste e mais 19 chaves. Só três mudam a comparação, porque o `diff-tree` não as lê:
- `diff.orderFile`: os mesmos nomes, noutra ordem. O mapa de arquivo para o último parecer sai igual. Se o arquivo de ordem não existe, a leitura um a um falha e o lote lê certo.
- `diff.ignoreSubmodules=all`: o lote traz o submódulo a mais, como sem a config. Quem usa a lista procura parecer pelo caminho, e a leitura dos pareceres fora da ref saiu igual.
- `diff.relative=true`: igual na raiz do repositório; só difere numa leitura feita de subpasta.

Nos três casos o lote dá a resposta da config padrão. Ensaiei as funções de leitura e li no código quem usa o resultado; não rodei o `forge-check pr` inteiro com essas configs.

**Guardas do diff, conferidas à mão:** o mínimo de dois em falta (3063), o `rev-list` que falha (3068), o formato da linha e o commit pedido (3070), o tempo esgotado (3074), o bloco de outro commit ou fora da forma (3079) e a falha ou o corte do `diff-tree` (3082). Cada uma tem teste do ramo de falha, e as respostas falsas são bem formadas quando o que se prova é o código de saída. Por leitura, os 16 mutantes das duas specs caem no teste declarado pelo motivo que a guarda diz; o CI os rodou, verdes.

**Código:** 30 linhas em `bin/forge-check`, um comportamento só, reúso do cache e do `nomes_z`. O PR traz medida, critério de reversão e o que não verificou.

**Testes rodados aqui:** `tests.test_forge_check_git_em_lote`, 19 testes, OK. Suíte e mutação lidas do CI. Os tempos de antes e depois são a medida do autor; não os refiz.

- ci: 1a3ce35ed42363fb75b4d852bd18fab623755a3f verde
