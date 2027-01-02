---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-hook-modelo-de-parecer
commit: 8f1d203fbb83baaec1a5f0c5d1a7ca6f7b0b1170
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052, o modelo de parecer de `templates/projeto` não é parecer (PR 2115)

Etapa E900.1940, terceira rodada. Delta lido: 488c545a7ca646b5aec80d6ced46f240f85d9202..8f1d203fbb83baaec1a5f0c5d1a7ca6f7b0b1170, os cinco arquivos dele: `hooks/conformidade.py`, `tests/test_hook_modelo_de_parecer.py`, as duas specs de mutantes e o fragmento do changelog. As rodadas anteriores estão no fim deste arquivo.

## Bloqueantes da rodada anterior
- **A1, forma que fazia mais do que gravar o destino:** resolvido. O comando saiu da lista. As grafias apontadas pelos três pareceres voltam à recusa, como na base, e têm teste.
- **A2, retorno de carro no fim:** resolvido. As duas pontas aceitam só espaço, tabulação e quebra de linha; teste e mutante para cada ponta.
- **A3, `sed -i` e `perl -i` com arquivo a mais:** resolvido. O `perl` saiu, e o `sed -i` aceita um arquivo só; teste nas duas ordens e com os quatro modelos.
- **Dos outros pareceres:** a demora com muitos destinos, a repetição de opção do `mv` e a origem que já é link físico estão resolvidas; as duas últimas porque o `mv` saiu.
- **Link que leva ao modelo** (achado do autor): resolvido. O caminho escrito que passa por link volta à recusa, com teste e mutante.

## A expressão, classe por classe
- **Caminho sem aspas:** letras, números e `. / + : @ , -`. O bash não expande nenhum deles; não há til, curinga, chave, variável nem sinal de igual.
- **Caminho entre aspas:** os mesmos caracteres e espaço. Nada é avaliado.
- **Início com hífen:** recusado no caminho, no texto do `echo` e na pasta do `cd`, também entre aspas.
- **Texto do `echo`:** sem aspas, acrescenta `=` e `%`, literais num argumento. Entre aspas duplas ficam de fora `$`, crase, barra invertida e aspas; entre aspas simples tudo é literal.
- **Heredoc:** o marcador entre aspas desliga a expansão do corpo. O corpo acaba na primeira linha igual ao marcador, e depois dela só cabe espaço em branco.
- **Roteiro do `sed`:** uma troca, com no máximo `g`, ou uma remoção por número. Sem barra, barra invertida nem quebra de linha nos trechos, não há como abrir outro comando do `sed`.
- **`cd`:** uma pasta só, sem `..`, ligada por `&&`: se ele falha, a escrita não roda.
- **Pontas:** só espaço, tabulação e quebra de linha.

## O que foi conferido
- **Três versões do hook:** 439 linhas na base, no head anterior e no novo, em repositório de mentira. Recusadas nas três, 242; aceitas nas três, 19; aceitas só no head anterior, 94; aceitas nos dois heads e recusadas na base, 75; aceitas só no novo, 9. Nenhuma passou de aceita na base a recusada.
- **As 84 que a base recusa e o novo aceita** rodaram ali, com comparação dos arquivos antes e depois: ou gravaram só o modelo, ou não mudaram nada.
- **As 9 aceitas só no novo** são `sed -i` no próprio modelo: a remoção por número sem aspas e a troca com `{` ou `$` literal entre aspas simples.
- **Tempo, no hook inteiro e com o prazo de produção:** a linha de 117 mil caracteres com 4900 destinos do modelo levou de 0,91 a 0,98 s no head novo, de 0,89 a 1,07 s na base e cerca de 3,06 s no anterior. Em outras 20 linhas grandes, a pior do head novo levou 1,74 s, e era de destinos que não são o modelo.
- **Testes do item:** os 27 passam nesta cópia.
- **Mutação:** lida no registro do CI; os 22 mutantes declarados morreram.
- **Formas que deixaram de ser aceitas:** são recusa a mais, já ditas no PR; não bloqueiam.

## Não verificado
- A demora de 11 s que o QA mediu no head anterior não se repetiu aqui: nesta medida ele recusou perto dos 3 s, no prazo da linha. O head novo ficou no tempo da base.
- A medida usou o modelo de `docs/reviews/`, não o de `docs/devops/` do caso original.

## O que passa a ser aceito
afrouxamento real: sim

É o que o dono decidiu em 30/12 15:24 (item 8) e não passa disso: gravar por comando o próprio modelo, de três formas de um arquivo só. A ferramenta Write já aceitava esse arquivo.

## Parecer
Aprovado. Os três bloqueantes estão resolvidos, e não achei linha recusada na base que passe e grave outra coisa além do modelo. A lista ficou menor, e cada condição nova tem teste. O rótulo pedido pela catraca é do dono.

- ci: 8f1d203fbb83baaec1a5f0c5d1a7ca6f7b0b1170 verde

## Segunda rodada (488c545a7ca646b5aec80d6ced46f240f85d9202, reprovado)
Etapa E900.1926. Delta lido: 26f3929bdeedb8a0a1f3ca52fa957892f85dccd4..488c545a7ca646b5aec80d6ced46f240f85d9202, só em `hooks/conformidade.py`, `tests/test_hook_modelo_de_parecer.py`, `tests/mutantes/v052-hook-modelo-de-parecer.json` e no fragmento do changelog. O resto do delta era a `develop`. As linhas citadas são as daquele head.

### Achados daquela rodada
- A1, bloqueante, hooks/conformidade.py:5335: uma forma da lista faz mais do que gravar o destino: recusada na base, aceita no head, provada em repositório de mentira. A entrada e o conserto estão só no relatório da etapa. Pede teste e mutante próprios.
- A2, bloqueante, hooks/conformidade.py:5350: o `\s*` do fim aceita o retorno de carro, que o bash põe no nome do arquivo: recusada na base, a linha passa e grava outro arquivo, não o modelo. Trocar por espaço, tabulação e quebra de linha, nas duas pontas, com teste.
- A3, bloqueante, hooks/conformidade.py:5347: `sed -i` e `perl -i` aceitam vários arquivos, e basta um ser o modelo: a linha com o modelo e um arquivo comum era recusada na base, passa e grava os dois. A regra da volta é gravar só o modelo. Aceitar um arquivo, ou só modelos, com teste.

### Sondas daquela rodada
- S1: escrita do modelo pela forma do A1 (entrada literal só no relatório da etapa). Esperada a recusa, como na base; obtido: aceita; rodada em repositório de mentira, gravou também fora do modelo.
- S2: `echo a > templates/projeto/docs/reviews/_modelo.md` com um retorno de carro no fim. Esperada a recusa, como na base; obtido: aceita; criou um arquivo de outro nome e não tocou no modelo.
- S3: `sed -i s/x/y/ templates/projeto/docs/reviews/_modelo.md nota.txt`. Esperada a recusa, como na base; obtido: aceita; mudou o modelo e `nota.txt`.

### Pendências da primeira volta
- **Link simbólico e escrita na mesma linha** (bloqueante do QA): resolvido nas formas apontadas, com `>`, `sed -i`, `tee` e `cp -P`. O A1 daquela rodada é outra forma, não uma destas.
- **Troca de pasta que não vale para o comando seguinte** (recomendado do QA): resolvido nas quatro formas.
- **Modelo que já é link físico de um parecer:** resolvido, com teste e mutante próprios.
- **`mv` do modelo para `docs/reviews/` e `sed -i` com sufixo:** resolvido; as duas voltam à recusa.
- **A1 da primeira rodada** (recomendado, texto do PR): resolvido; o corpo diz "grava".

### O que foi conferido na segunda rodada
- **Três versões do hook:** 192 linhas distintas consultadas na base, no head antigo e no novo, em repositório de mentira. As que o novo aceita e a base recusa foram rodadas ali, com comparação dos arquivos antes e depois. Fora dos três achados, gravam só o modelo, ou falham sem gravar; o `mv` também tira a origem do lugar, como é próprio dele.
- **As outras regras da linha:** push para a `main`, `--no-verify`, remoção do `.git` e configuração do git seguem recusados junto da escrita do modelo.
- **Tempo:** 23 formas de linha longa que quase casam, com 200 mil repetições do trecho variável: a pior levou 67 ms. Sem crescimento explosivo.
- **Testes do item:** os 16 passavam naquela cópia.
- **Mutação:** lida no registro do CI; os 11 mutantes declarados morreram, entre eles o de `is_file`, que era o motivo da última volta. Nenhum mutante alcançava os três achados, porque nenhum teste os cobria.
- **Formas que deixaram de ser aceitas:** são recusa a mais, já ditas no PR; não bloqueiam.

### O que passava a ser aceito na segunda rodada
Afrouxamento real: sim. Uma parte era o que o dono decidiu em 30/12 15:24 (item 8): gravar por comando o próprio modelo. A outra, a dos três achados, ia além dessa decisão e foi o motivo da reprovação.

### Parecer da segunda rodada
Reprovado. A lista positiva é o caminho certo e fecha todos os casos da volta anterior, mas ainda aceitava três formas que não gravam só o modelo. Os três consertos são pequenos e ficam na mesma função. O A3 não dá efeito novo sozinho, porque o outro arquivo passa pelas regras dele; bloqueia porque descumpre a regra escrita da volta e o critério de reversão do próprio PR. O CI daquele head estava verde.

## Primeira rodada (26f3929bdeedb8a0a1f3ca52fa957892f85dccd4, aprovado)
Etapa E900.1916, sobre o item E900.1884. Lidos: o diff inteiro contra a `develop` em 18823708ac61a85aadd7479fff76b7a29a918124, a `checar_escrita`, a `alvos_da_escrita`, a `parecer_de_item`, a `raiz_git`, a `e_parecer` e a recusa no fim da linha, em `hooks/conformidade.py`.

### Achado daquela rodada
A1, recomendado, em tests/test_hook_modelo_de_parecer.py:61: o texto do PR diz que segue recusado o comando que "toca" o modelo e um parecer; o que o hook e este teste garantem é o comando cujos destinos de escrita são o modelo e um parecer. Ajustar o texto do PR para "grava".

### O que foi conferido naquela rodada
- **Alcance da exceção:** quatro condições juntas: o nome `_modelo.md`, as pastas `templates/projeto/docs`, uma das quatro pastas de parecer de item e `templates/projeto` na raiz da cópia. A pasta `ux` e as subpastas ficam de fora.
- **Caminho resolvido:** a função recebe o destino já resolvido pelo `checar_escrita`. O link que já existe e a subida de pasta contam pelo arquivo real, e os testes cobrem os dois.
- **As outras regras do comando:** a exceção só deixa de marcar a recusa de parecer, que é a última da linha; não libera nem encerra a conferência. Com a escrita do modelo na mesma linha, seguem recusados o push direto para a `main`, o `--no-verify`, a configuração do git, a remoção do `.git` e o registro de autoria (executado).
- **Ordem na linha:** com o modelo e um parecer como destinos, a linha é recusada nas duas ordens, e a mensagem aponta o parecer. A marca nunca é desfeita por um destino seguinte.
- **Comparação com a base:** 38 comandos consultados no hook da base e no do head, num repositório temporário, sem rodar nenhum. Os que mudaram têm o modelo como destino de escrita; nenhum passou de aceito a recusado.
- **Testes:** os 7 de `tests.test_hook_modelo_de_parecer` passam nesta cópia.
- **Mutação:** pelo registro do CI, os 5 mutantes declarados morreram, um por condição.
- **Custo:** o registro da catraca não acusa violação de custo, e a suíte do CI está verde. Não há número de custo do hook nesses registros; não medi à mão.
- **Tamanho:** 8 linhas a mais no hook; um comportamento só.

### O que passava a ser aceito naquela rodada
Afrouxamento real: sim. Passa a ser aceita a escrita por comando no `_modelo.md` das quatro pastas de parecer de `templates/projeto/docs/`, na raiz de uma cópia. A ferramenta Write já a aceitava. É o que o dono decidiu em 30/12 15:24 (item 8). O hook lê o texto do comando antes de ele rodar, e os limites dessa leitura, declarados em `docs/hooks.md`, valem também para este caminho; a publicação do parecer segue com a conferência própria dela.

### Parecer daquela rodada
Aprovado. A exceção é estreita, decide pelo caminho resolvido e não solta outra regra da linha. O A1 é de texto e não devolve o item. O rótulo pedido pela catraca é do dono. O CI daquele head estava verde.
