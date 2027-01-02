---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-hook-modelo-de-parecer
commit: 8f1d203fbb83baaec1a5f0c5d1a7ca6f7b0b1170
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: v052, o modelo de parecer no hook `conformidade` (PR 2115)

Gatilhos: controle do Forge (arquivo de `hooks/`), com afrouxamento declarado.

afrouxamento real: sim. A escrita por comando no `_modelo.md` das quatro pastas de parecer de `templates/projeto/docs/` passa de recusada a aceita, em três formas de um arquivo só. Não passa do que o dono decidiu em 2026-12-30 15:24 (item 8): nas linhas sondadas, toda a que passou a ser aceita grava só o próprio modelo.

## Rodada 3: delta `488c545a7`..`8f1d203fb`
Lido: `hooks/conformidade.py`, o teste, as duas specs de mutantes e o fragmento deste PR.

- **A1 da rodada 2, fechado:** a edição no lugar aceita um arquivo só (`hooks/conformidade.py:5349`). As sondas S1 e S2 daquela rodada voltaram à recusa, nas duas ordens; teste `test_arquivo_a_mais_recusa`.
- **A2, fechado:** a forma `mv` saiu, e a expressão é avaliada uma vez por linha (`:5338`).
- **A3, fechado:** as pontas aceitam só espaço, tabulação e quebra de linha (`:5350`); teste `test_retorno_de_carro_recusa`.
- **Achados dos outros dois pareceres:** refeitos. O argumento que o shell avalia (cinco grafias, em cinco posições), o arquivo a mais e o retorno de carro são recusados no head novo.
- **Link que leva ao modelo (achado do autor):** recusado nas três formas, pelo arquivo e pela pasta, com e sem `cd` (`:3787`). Entrar com `cd` numa pasta que é link segue aceito, e está certo: o arquivo gravado é o próprio modelo.

### Base, head anterior e head novo
564 linhas perguntadas ao hook, em repositório de mentira, sem rodar nenhuma:

| Base | Head anterior | Head novo | Linhas |
|---|---|---|---|
| recusa | aceita | aceita | 60 |
| recusa | recusa | aceita | 4 |
| recusa | aceita | recusa | 90 |
| recusa | recusa | recusa | 363 |
| aceita | aceita | aceita | 47 |

As 64 que passam de recusada a aceita foram lidas uma a uma: todas são das três formas e têm o modelo como único destino. As quatro novas são a remoção por número sem aspas e a troca cujo texto entre aspas simples tem parênteses e cifrão, que o shell não avalia.

### A expressão, classe por classe
O que o shell avalia em cada pedaço de `so_grava_o_destino` (`hooks/conformidade.py:5344` a `:5350`):

- **Caminho (`arq`):** letras, números e `. / + : @ , -`, sem aspas ou entre aspas; o espaço só entre aspas. O shell não expande nada disso: faltam cifrão, crase, til, chaves, curinga e barra invertida. Não começa com hífen, nem entre aspas.
- **Texto do `echo` (`dito`):** a palavra solta soma `=` e `%`, sem efeito num argumento. Entre aspas duplas ficam de fora cifrão, crase e barra invertida. Entre aspas simples o shell não avalia nada. Nenhuma palavra começa com hífen, então não há opção.
- **Redirecionamento do `echo`:** pede espaço antes do sinal, então um número colado não vira descritor. Há um só, para o modelo.
- **Roteiro do `sed`:** sem aspas, só letras, números, ponto, hífen e barra; com aspas, só aspas simples. Três barras exatas, sem barra invertida nem quebra de linha, e no fim só `g`. Não cabe comando que grave, leia ou execute. Colchete aberto no padrão dá erro no editor, sem gravação.
- **`cat` com heredoc:** o marcador entre aspas simples desliga a expansão do corpo, e o corpo termina na primeira linha igual ao marcador. Depois dela, só espaço e quebra de linha.
- **`cd`:** um só, com `&&`, sem subir de pasta e sem opção. Se falhar, a escrita não roda.
- **Linha inteira:** sem atribuição, comentário, segundo comando, cano nem subshell.

### Tempo do hook inteiro, com o prazo de produção
| Linha | Base | Head anterior | Head novo |
|---|---|---|---|
| 112.737 caracteres, 4.900 destinos no modelo | 1,11 s | 3,03 s, recusada pelo prazo da conferência | 0,72 s, recusada pela regra do parecer |
| a mesma, com destinos que não são modelo | 1,79 s | 1,04 s | 1,47 s |
| a mais lenta das 13 medidas no head novo (um texto de 140 mil) | 1,79 s | 1,11 s | 1,56 s |

O prazo do hook é de 10 s. A função sozinha ficou em até 15 ms com 140 mil caracteres, sem crescimento quadrático.

## Achados

## Sondas

## Riscos aceitos e ferramentas
- Sem achado novo e sem risco aceito novo. Seguem valendo os limites já descritos na rodada 1.
- As formas que saíram voltaram à recusa, que é a da base; o PR já o diz.
- CI do head (execução 53277286945): suíte, instalação, conferência da catraca e mutação verdes. Os 22 mutantes das duas specs morreram, lido no registro. Pendentes só os dois checks que esperam parecer e rótulo.
- Nesta máquina rodou só o arquivo de teste deste PR: 27 testes verdes. Nenhuma suíte completa nem mutação.

## Rodada 2 (head `488c545a7ca646b5aec80d6ced46f240f85d9202`, reprovado)
Texto daquela rodada, sobre o head antigo. As linhas citadas são as dele. Os três achados estão fechados acima.

afrouxamento real: sim. A escrita por comando no `_modelo.md` das quatro pastas de parecer de `templates/projeto/docs/` passa de recusada a aceita, como o dono decidiu em 2026-12-30 15:24 (item 8). Neste head o afrouxamento ainda vai um pouco além do que foi decidido (A1).

Lido, no delta `26f3929bd`..`488c545a7`: `hooks/conformidade.py`, o teste, a spec de mutantes e o fragmento deste PR. O resto do delta é a develop.

A exceção virou lista positiva: a linha inteira precisa ter uma forma conhecida, e o modelo precisa existir, ser arquivo comum e ter um nome só no disco.

- **Rodada anterior:** sem bloqueante deste papel a fechar.
- **Casos da volta:** fechados. Link e escrita na mesma linha, modelo com outro nome no disco, modelo levado para outra pasta, cópia de segurança do editor e troca de pasta que não vale: as 22 linhas sondadas são recusadas na base e neste head.
- **Base contra head:** 221 linhas perguntadas ao hook, sem rodar nenhuma, em repositório de mentira: 183 recusadas nos dois, 21 aceitas nos dois e 17 que passam de recusada a aceita.
- **O que a lista não deixa passar:** segundo comando, substituição, variável, redirecionamento a mais, opção colada no caminho, roteiro de edição que grava, lê ou executa, heredoc que fecha antes do fim e subida de pasta por link.
- **Alcance:** não achei parecer de item, aceite nem arquivo protegido que passe a ser gravável. Cada destino da linha segue conferido pelas suas próprias regras.

### Achados da rodada 2
- **A1, bloqueante** (`hooks/conformidade.py:5347`): A edição no lugar aceita vários arquivos, e só um precisa ser o modelo: a linha recusada na base passa e grava também outro arquivo. Contraria a exceção aprovada (só o modelo) e o critério de reversão do PR. Corrigir: um arquivo só, ou todos serem modelo.
- **A2, recomendado** (`hooks/conformidade.py:5349`): O tempo da forma `mv` cresce com o quadrado do número de opções repetidas: a função leva 16,8 s com 150 mil caracteres. O hook inteiro recusou nas linhas medidas, pelo teto ou no prazo. Corrigir: limitar a repetição, por exemplo `{0,3}`.
- **A3, recomendado** (`hooks/conformidade.py:5350`): O `\s*` do fim aceita retorno de carro, que o shell junta ao nome do arquivo: a linha passa e grava um arquivo de outro nome ao lado do modelo. Corrigir: aceitar só espaço e quebra de linha nas pontas.

### Sondas da rodada 2
- **S1:** `sed -i s/a/b/ templates/projeto/docs/reviews/_modelo.md notas.txt`; esperava a recusa da base (rc 2) e obteve aceite (rc 0).
- **S2:** `sed -i s/a/b/ templates/projeto/docs/reviews/_modelo.md hooks/conformidade.py`; esperava a recusa da base (rc 2) e obteve aceite (rc 0).

### Detalhe dos achados da rodada 2
- **A1:** severidade baixa; esforço P; dono: o autor do PR. Não há ganho para quem ataca: o segundo arquivo, sozinho na linha, já era aceito na base, e o parecer, o aceite e o arquivo protegido seguem recusados quando vêm junto. Bloqueia por requisito: o combinado é que só o próprio modelo passe, e o PR diz que todo outro caso segue recusado. Pedir o teste com o modelo e um arquivo comum, nas duas ordens; a linha com os quatro modelos pode continuar aceita.
- **A2:** severidade baixa; esforço P; dono: o autor do PR. Nas outras formas a função ficou abaixo de 17 ms com 150 mil caracteres. No hook inteiro, com o prazo de produção, o pior caso do `mv` subiu de 0,5 s na base para 2,3 s, e a linha com 3.500 modelos foi recusada aos 3 s. Nenhuma linha longa passou por demora.
- **A3:** severidade informativa; esforço P; dono: o autor do PR. O arquivo criado não termina em `.md` e não vale como parecer.

### Riscos e ferramentas da rodada 2
- Nenhum risco aceito novo.
- CI do head (execução 53274446757): suíte, instalação, conferência da catraca e mutação verdes. Os 11 mutantes declarados morreram, lido no registro. Pendentes só os checks que esperam parecer e rótulo.
- Nenhuma suíte nem mutação rodou nesta máquina.

## Rodada 1 (head `26f3929bdeedb8a0a1f3ca52fa957892f85dccd4`, aprovado)
Texto daquela rodada, sobre o head antigo. As linhas citadas são as dele.

afrouxamento real: sim. Passa a ser aceita a escrita por comando no `_modelo.md` das quatro pastas de parecer de `templates/projeto/docs/`, com `templates/projeto` na raiz de uma cópia. É o que o dono decidiu em 2026-12-30 15:24 (item 8). Não achei parecer de item que passe a ser gravável só por causa da exceção.

### O que foi conferido
- **A exceção** (`hooks/conformidade.py:3777`): pede, juntos, o nome exato, as três pastas acima, a pasta de parecer de item e a raiz da cópia, sobre o caminho já resolvido. Sem raiz de git, recusa.
- **O uso** (`hooks/conformidade.py:2723`): só deixa de marcar o modelo. A marca de um parecer na mesma linha não é desfeita, em qualquer ordem, e as regras de caminho protegido seguem antes dela.
- **Base contra head:** sondas com o hook de verdade, em repositório de mentira, sem rodar as linhas. Cobrem link, subida de pasta, pasta trocada, repositório dentro de outro, pasta sem git, variável, chaves, curinga e comandos que copiam, movem ou editam. Toda linha que passou de recusada a aceita tem o modelo como destino.
- **Segue recusado:** o parecer de item, o `_modelo.md` de `docs/` da raiz, a pasta `ux`, os aceites do dono, o modelo que é link simbólico para um parecer, e `templates/projeto` fora da raiz ou sem git.
- **Papéis:** com seis identidades (cinco papéis e a sessão sem papel), o comando passa a decidir igual à ferramenta Write, que já aceitava o modelo na base.

### O modelo alterado e os portões
Por leitura do código, o modelo de `templates/projeto` não vale como parecer em nenhum deles:
- o `forge-check pr` e o `docs` leem só a raiz das pastas do contrato e pulam o nome que começa com `_` (`bin/forge-check:405`);
- o `parecer publicar` só aceita o arquivo em `.forge/pareceres/`, com a autoria do papel registrada para o mesmo texto (`bin/forge-check:5332`);
- a junção só tolera, depois do conferido, o arquivo com o nome do pedido ou da branch (`bin/forge-fechar:3118`);
- `templates/projeto/` segue como documento de controle (`bin/forge-check:1201`): a mudança do modelo passa pelo review.

### Limite já existente
O hook decide antes de a linha rodar e pelo caminho, não pelo conteúdo do disco depois dela. Esse limite já valia na base para outros nomes de arquivo; a exceção só deixa o modelo igual a eles, sem alcance novo. O detalhe foi ao responsável pelo pedido, fora deste arquivo.

### Riscos e ferramentas da rodada 1
- Sem achado, sem sonda de bloqueante e sem risco aceito novo.
- CI do head: suíte, instalação, conferência da catraca e mutação verdes; os cinco mutantes declarados morreram. Pendentes só os checks que esperam parecer e rótulo.
- Não verificado: o número do custo do hook não foi lido no registro do CI; por leitura, a exceção só roda quando o destino já tem forma de parecer. Uma segunda leva de sondas de link não rodou (o hook da sessão recusou o comando); essa parte foi conferida por leitura.
