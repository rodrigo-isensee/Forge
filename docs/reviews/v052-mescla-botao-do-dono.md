---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-mescla-botao-do-dono
commit: 5d3775d0f111df1a0aab180355ee2e3684635eec
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: v052 (botão da junção automática, PR 2056)

**Veredito vigente: aprovado**, no head `5d3775d0`, na seção "3.ª rodada", no fim. O texto das rodadas anteriores segue abaixo como foi escrito, com as linhas do head de cada uma; só os títulos dos achados e das sondas mudaram.

## 1.ª rodada: reprovado no head 1d0a2a8d

A estrutura está certa: a regra fica num método só, vale em todo papel e sessão, e ler e apagar com `rm` seguem livres. Reprova pela leitura do nome opaco, em duas linhas de `hooks/conformidade.py`: ela recusa escritas comuns que nada têm com o botão e, ao mesmo tempo, deixa passar um caso que a documentação diz recusar.

- ci: 1d0a2a8dc996affad269627325e75dc2edc15e33 verde
- afrouxamento real: não. O diff só acrescenta recusas; o parâmetro `apaga` dispensa apenas a checagem nova, e as outras regras da remoção seguem iguais. O rótulo é pedido porque o arquivo é um controle.

## Achados da 1.ª rodada
- A1 (bloqueante) hooks/conformidade.py:2515 · nome feito só de valores opacos e um separador ou uma letra (`$a-$b`, `${n}a`) recusa como se fosse o botão, em qualquer pasta e sem a linha citá-lo; a base deixava passar; falso positivo não declarado no PR. Reproduzido (S1 a S4)
- A2 (bloqueante) hooks/conformidade.py:570 · `.*` guloso junta dois valores opacos do caminho num só e engole a parte fixa do nome; a escrita passa, e docs/hooks.md:71 diz que recusa. Reproduzido (S5 e S6)
- A3 (recomendado) docs/hooks.md:71 · juntar os falsos positivos aceitos numa frase, com a saída de cada um; o texto de interpretador que grava outro arquivo e só cita o botão também recusa e falta no corpo do PR

## Sondas da 1.ª rodada
- S1 · touch <pasta comum>/$papel-$n · espera: rc=0, como na base · obtido: rc=2 com o motivo do botão, em projeto e na sessão do Forge
- S2 · cp <pasta comum>/nota.txt <pasta comum>/$a-$b · espera: rc=0, como na base · obtido: rc=2 com o motivo do botão, em projeto e na sessão do Forge
- S3 · echo k > "<pasta comum>/$(date +%F)-$n" · espera: rc=0, como na base · obtido: rc=2 com o motivo do botão, em projeto e na sessão do Forge
- S4 · echo k > "<pasta comum>/${n}a" · espera: rc=0, como na base · obtido: rc=2 com o motivo do botão, em projeto e na sessão do Forge
- S5 · gravação com a pasta e o fim do nome em variáveis com chaves, e o começo do nome literal · espera: rc=2 com o motivo do botão · obtido: rc=0 em projeto e na sessão do Forge
- S6 · a mesma gravação, com a pasta e o fim do nome em substituições · espera: rc=2 com o motivo do botão · obtido: rc=0 em projeto e na sessão do Forge

## O que mudar na volta
A1 e A2 são da mesma leitura e saem juntos: corrigir só o A2 aumenta o A1, porque `${a}-${b}` hoje só passa por causa do defeito do A2.

1. **A2**, linha 570: cada pedaço opaco para no próprio fechamento (`[^()]*`, `[^{}]*`, e a crase até a próxima crase), e a troca por `*` se repete até o texto não mudar, para cobrir o aninhado. O comentário da linha 569 diz que a leitura sobre-aproxima; hoje isso não é verdade.
2. **A1**, linha 2515: a parte fixa só basta sozinha quando identifica o botão. Na prova usei três caracteres de palavra seguidos no padrão (`re.search(r"\w{3}", padrao)` no lugar de `padrao.strip("*")`). Abaixo disso, vale a regra que já existe para o destino que é só variável: recusa quando a linha cita o botão.
3. **Testes:** as formas de S1 a S4, com `$` e com `${}`, entre os casos sem o motivo do botão, também na sessão do Forge; as de S5 e S6 em `OPACOS`. Hoje `SEM_O_MOTIVO` só tem nome com prefixo longo (`corpo-$n.md`), e por isso o A1 passou.
4. **Mutantes:** BD12, BD13 e BD15 trocam o texto da linha 2515 e precisam acompanhar a mudança; um mutante novo para o limite da parte fixa e um para a repetição da troca.
5. **Documentação e PR:** a frase do nome com variável em `docs/hooks.md:71` passa a dizer o limite novo; no corpo do PR, a lista de falsos positivos segue o A3.
6. Os dois bloqueantes da segurança mexem na mesma linha 570 e na busca do nome na linha: uma volta só, com as sondas dos dois pareceres.

Conferi os itens 1 e 2 numa cópia descartável: S1 a S4 deixaram de citar o botão, S5 e S6 passaram a recusar, e os 12 testes de `tests/test_mescla_botao_do_dono.py` passaram.

## Falsos positivos aceitos no corpo do PR
- **Arquivo com exatamente esse nome em outra pasta:** tolerável. O nome é próprio do script, os parecidos (`v052-<nome>.md`, o `.log`, a branch) seguem livres, e a saída é outro nome.
- **Apagar por texto de interpretador:** tolerável; `rm` faz o mesmo, e a mensagem diz isso.
- **Gravar em `$f` numa linha que cita o botão:** tolerável; com o caminho literal, a mesma linha passou.
- **Os do A1:** não toleráveis. Nome montado com dois valores é comum em laço, a recusa valeria em todos os projetos, e a mensagem fala de um botão que a linha não cita.

## Custo do hook
O diff não muda o teto do corpus (`tests/apoio_volta_unica.py`), e as dez partes da suíte passaram no CI em Python 3.12, a versão em que os passos contam. Não li o número medido: o log do CI fica num destino de rede não liberado. Atenção na volta: o registro do teto já soma +0,498% dos +0,5% da alçada do time; se a correção passar do teto, subir é decisão do dono.

## O que foi conferido
- Leitura do diff do hook, da documentação, do teste e das três specs (37 mutantes); 54 linhas acrescentadas no hook, dentro do teto por item.
- 19 linhas passadas como texto ao hook da branch, em projeto e na sessão do Forge, com `HOME` e pasta de máquina descartáveis, e as mesmas ao hook da base. Nenhuma foi executada, e o botão de verdade não foi criado, tocado nem lido.
- `tests/test_mescla_botao_do_dono.py` na minha cópia: 12 testes, verde.
- Mutação: os três checks das specs do diff passaram no CI do mesmo head; não rodei de novo.
- Não refiz a busca por caminhos de ataque, que é da segurança. O A2 apareceu ao ler a expressão da linha 570.

## 2.ª rodada: aprovado no head 6c2ac5e5
Delta lido: 1d0a2a8dc996affad269627325e75dc2edc15e33..6c2ac5e56f839b5156d5808c1101584adb1efb22. Os três achados estão fechados, e o que sobra são dois recomendados de documentação.

- ci: 6c2ac5e56f839b5156d5808c1101584adb1efb22 verde
- afrouxamento real: não. Contra a develop, o diff só acrescenta recusas. O delta deixa de recusar os nomes do A1, mas essa recusa nasceu neste PR e nunca chegou à develop. O rótulo é pedido porque o arquivo é um controle.

### Achados anteriores
- **A1, fechado:** `hooks/conformidade.py:2525` exige três caracteres de palavra seguidos na parte fixa; abaixo disso, só recusa se a linha cita o botão. S1 a S4 dão rc=0 em projeto e na sessão do Forge; no head anterior, davam rc=2.
- **A2, fechado:** em `hooks/conformidade.py:573` cada pedaço para no próprio fechamento, e a troca se repete (linhas 2520 a 2522). S5 e S6 dão rc=2 com o motivo do botão nas duas sessões; no head anterior, davam rc=0. As formas de S1 a S6 estão no teste do item.
- **A3, fechado:** `docs/hooks.md:71` e o corpo do PR trazem a mesma lista de falsos positivos aceitos, cada um com a saída, e ela inclui o texto de interpretador que faltava.

### Destino do cp, do install e do rsync
Cabe no item: é o mesmo comportamento (a cópia que dá ao arquivo novo o nome da origem) lido em mais grafias da opção, e vale só para a checagem do botão; `checar_escrita` e as outras regras recebem o destino como antes. As formas comuns que sondei (`cp --preserve=timestamps`, `cp -at`, `install -Dt`, `install -m`, `install -o -g`, `rsync -avt --delete`, `rsync -rt` para outra máquina), fora da pasta da máquina, seguem com rc=0.

**Tamanho:** 70 linhas acrescentadas no hook no PR inteiro, o único arquivo de código fora testes e documentação; dentro das 150.

## Achados da 2.ª rodada
- A4 (recomendado) docs/hooks.md:71 · com três letras fixas que também começam o nome do botão, o arquivo comum `mes$n` recusa sem a linha citar o botão (S7). A regra está escrita, mas o caso falta na lista de falsos positivos aceitos, aqui e no PR; a saída é um separador (`mes-$n.md` passa)
- A5 (recomendado) hooks/conformidade.py:2533 · no rsync, opção com valor separado depois do destino faz o valor ser lido como destino, e a cópia passa (S8). Já era assim no head anterior; falta em "O que o hook não cobre", de docs/hooks.md:71

## Sondas da 2.ª rodada
- S7 · touch <pasta comum>/mes$n · espera: rc=0 · obtido: rc=2 com o motivo do botão, em projeto e na sessão do Forge, igual no head anterior
- S8 · rsync da pasta que contém o botão para a pasta da máquina, com `--exclude x` no fim · espera: rc=2 com o motivo do botão · obtido: rc=0 em projeto e na sessão do Forge, igual no head anterior

## Por que A4 e A5 não bloqueiam
Os dois existiam no head anterior e não vieram do conserto. O A4 é um nome raro, com saída simples, e o limite de três caracteres foi sugestão minha na 1.ª rodada. O A5 é mais uma grafia de um hook que se declara incompleto; a proteção de verdade é o ambiente, como a documentação e o PR dizem.

## O que foi conferido na 2.ª rodada
- Leitura do delta do hook, da documentação, do teste e das specs, e do corpo do PR. As quatro specs somam 54 mutantes, como o PR diz.
- 23 linhas passadas como texto ao hook do head novo e ao do anterior, em projeto e na sessão do Forge, com `HOME` e pasta de máquina descartáveis. Nenhuma foi executada, e o botão de verdade não foi criado, tocado nem lido.
- `tests/test_mescla_botao_do_dono.py` na minha cópia: 12 testes, verde.
- CI do head: as dez partes da suíte, a instalação e as quatro specs de mutação do diff verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`. Não rodei a mutação aqui.
- Custo: o delta não toca o teto do corpus (`tests/apoio_volta_unica.py`). O número medido é o do corpo do PR; não o medi.

## 3.ª rodada: aprovado no head 5d3775d0
Delta lido: 6c2ac5e56f839b5156d5808c1101584adb1efb22..5d3775d0f111df1a0aab180355ee2e3684635eec. A4 e A5 estão fechados. Sobra um recomendado, um falso positivo raro que veio do conserto e tem saída simples.

- ci: 5d3775d0f111df1a0aab180355ee2e3684635eec verde
- afrouxamento real: não. O delta só soma recusas: a segunda leitura do nome entra por "ou", os destinos conferidos incluem o que era lido antes, e a busca do nome no texto aceita tudo o que aceitava. O rótulo é pedido porque o arquivo é um controle.

### Achados anteriores
- **A4, fechado:** `docs/hooks.md:71` e o corpo do PR trazem o caso `mes$n` entre os falsos positivos aceitos. A saída indicada, `mes-$n`, dá rc=0 em projeto e na sessão do Forge.
- **A5, fechado:** a opção do `rsync` com valor separado depois do destino está em "O que o hook não cobre", na documentação e no PR. S8 segue com rc=0, como o texto diz.
- **A1, segue fechado:** S1 a S4 dão rc=0 nas duas sessões. Também seguem livres três valores com chaves, pasta e nome em variáveis (`${d}/nota-${n}.md`), pasta e data em substituições, listas entre chaves e crases.
- **A2, segue fechado:** S5 e S6 dão rc=2 com o motivo do botão nas duas sessões.

### O conserto
- **Simplicidade:** aceitável. São uma expressão e duas linhas para a segunda leitura (`hooks/conformidade.py:575` e `2529`), e uma lista de destinos no lugar da troca do destino (`2540` a `2552`). Os comentários dizem por que há duas leituras e por que se conferem todos os destinos.
- **Cópias comuns:** `cp --preserve=timestamps`, `cp -at`, `cp -t` com vários arquivos ou com a última palavra em variável, `install -Dt`, `install -m`, `install -o -g`, `rsync -avt --delete`, `rsync -rt` para outra máquina e a cópia do botão para fora, fora da pasta da máquina, dão rc=0.
- **Tamanho:** 77 linhas acrescentadas no hook no PR inteiro, o único arquivo de código fora testes e documentação; dentro das 150.
- **Documentação, corpo e changelog:** a documentação e o corpo trazem as mesmas duas listas e dizem o que o código faz, salvo o detalhe do A6. O fragmento não mudou e segue verdadeiro. As quatro specs somam 61 mutantes, como o PR diz.

## Achados
- A6 (recomendado) hooks/conformidade.py:2529 · com dois valores entre chaves no caminho, a segunda leitura engole o texto fixo entre eles, e `${d}/release-${v}-automatica` recusa sem poder ser o botão (S9); a saída da documentação (separador) não resolve; resolve a pasta literal, `$d` sem chaves ou uma extensão

## Sondas
- S9 · touch ${d}/release-${v}-automatica · espera: rc=0, como no head anterior · obtido: rc=2 com o motivo do botão, em projeto e na sessão do Forge

## Por que o A6 não bloqueia
Só acontece com dois valores entre chaves no mesmo caminho e um nome que começa ou termina como o do botão, com três letras seguidas. É raro, as três saídas do achado deram rc=0, e a leitura que o causa fecha um bloqueante da segurança. Basta uma frase na lista de falsos positivos, junto dos dois ajustes de texto da segurança que já foram para as ideias; não pede nova volta.

## O que foi conferido na 3.ª rodada
- Leitura do delta do hook, da documentação, do teste e das specs, e do corpo do PR.
- 43 linhas passadas como texto ao hook do head novo e ao do anterior, mais 5 só ao novo, para as saídas; em projeto e na sessão do Forge, com `HOME` e pasta de máquina descartáveis. Nenhuma foi executada, e o botão de verdade não foi criado, tocado nem lido.
- `tests/test_mescla_botao_do_dono.py` na minha cópia: 12 testes, verde.
- CI do head: as dez partes da suíte, a instalação e as quatro specs de mutação do diff verdes; pendentes só os status que esperam parecer ou rótulo. Não rodei a mutação aqui.
- Custo: o delta não toca o teto do corpus. O número medido é o do corpo do PR; não o medi. O tempo da checagem com nome muito longo já está nas ideias; também não o medi.
- Não refiz a busca por caminhos de ataque, que é da segurança.
