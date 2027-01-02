---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-copia-parada-sinal
commit: f8d873f9a473523b980dba7d4a571a0649df4674
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052 · a parada durante o comando com teto (PR 2124, rodadas 1 e 2)

## Achados

- A2 (recomendado) bin/forge-copia:3002 · reproduzido só fora do `parada`, que o programa não usa: SIGTERM logo depois de o filho ser recolhido faz o `matar` chamar killpg com o número já solto. A base faz o mesmo. Sugestão: `grupo.clear()` após o `p.wait()`; na sonda, zerou os casos.

## Sondas

- S1 · rodada 1: SIGTERM em cada instrução do com_teto e do Popen, `true` com teto 60, no head · espera: nenhum processo preso · obtido: 418 instantes, 0 presos, 0 filhos vivos
- S2 · rodada 1: a mesma S1 no com_teto da base · espera: presos no `_wait`, o defeito do PR · obtido: 348 instantes, 13 presos, todos no `_wait` do subprocess
- S3 · rodada 1: a mesma S1 com `sleep 300` e teto de 0,02 s, no head · espera: nenhum processo preso · obtido: 666 instantes, 0 presos, 0 filhos vivos
- S4 · rodada 1: com_teto fora do `parada`: `exit 7`, teto vencido, SIGTERM e SIGHUP, na base e no head · espera: o mesmo resultado nas duas · obtido: 7, 124, 143 e 129 nas duas
- S5 · rodada 1: SIGCHLD ignorado e `sh -c "exit 7"` no com_teto · espera: 7 ou recusa clara · obtido: ChildProcessError no head de então e 0 na base
- S6 · rodada 1: a mesma S1 no `ler_com_aviso` com teto 60 · espera: presos, como o PR declara fora do escopo · obtido: 425 instantes, 4 presos no `_wait`
- S7 · SIGCHLD ignorado, `exit 7`, dentro e fora do `parada`, sem sinal · espera: 7 e nenhum killpg a número solto · obtido: base 0; head anterior ChildProcessError e killpg a número solto; head novo 7 e nenhum, nos dois lugares
- S8 · SIGCHLD ignorado, teto vencido, dentro e fora do `parada` · espera: 124 e SIGCHLD ignorado de volta · obtido: 124 nas três versões, e o tratamento reposto no head novo
- S9 · SIGCHLD ignorado, `exit 7`, dentro do `parada`, SIGTERM, SIGINT e SIGHUP em cada instrução, head novo · espera: saída pelo sinal, sem preso nem killpg a número solto · obtido: 1268 instantes, todos pelo sinal, 0 presos, 0 soltos, 0 filhos vivos
- S10 · a mesma S9 com SIGTERM na base · espera: o defeito · obtido: 425 instantes, 13 presos e 191 com killpg a número solto
- S11 · a mesma S9 com SIGTERM e teto de 0,02 s, head novo · espera: saída pelo sinal · obtido: 579 instantes, todos pelo sinal, 0 presos, 0 soltos
- S12 · sinal real de outro processo em instante sorteado, SIGCHLD ignorado, head novo · espera: achar onde a reposição se perde · obtido: 2 de 1800 com SIGTERM dentro do `parada` (linha 3009); 5 de 2500 com SIGINT fora dele (linhas 2983 e 3007)
- S13 · SIGTERM em cada instrução fora do `parada`, SIGCHLD padrão · espera: nenhum killpg a número solto · obtido: 83 de 380 na base e 171 de 443 no head novo (A2); com a sugestão do A2 e SIGCHLD ignorado, 0 de 484

## Parecer

Aprovado, no head da rodada 2. Li só o delta desde `1e30bfd8e96bcb416f4f1bd5f656480bb3ae54e3`, um commit: cinco linhas no `com_teto`, dois testes, três mutantes e uma linha no changelog.

**A1 da rodada 1 (recomendado aqui, bloqueante no parecer de segurança): resolvido.** O SIGCHLD ignorado volta ao padrão antes de abrir o filho, e por isso o núcleo não o recolhe sozinho. O `exit 7` devolve 7 dentro e fora do `parada`, e nenhum sinal vai a número solto (S7). A rodada 1 não tinha bloqueante deste papel.

**Reposição do tratamento:**

- **Caminhos normais:** saída, teto e exceção passam pelo `finally`, que repõe o valor de quem chama. O tratador próprio não é tocado, e o mutante PS9 o prova.
- **Instante em que se perde:** o sinal que chega na linha 2983, antes do `try`, ou dentro do próprio `finally`, antes de a linha 3009 valer (S12).
- **Por que não é achado:** o programa sempre roda dentro do `parada`, e ali esse sinal já encerra o processo. O tratamento é de cada processo, então o de quem chamou a ferramenta nunca muda. Até o fim, os comandos da limpeza rodam com o SIGCHLD padrão, que é o correto para eles.
- **Limite da sonda:** o `settrace` também acusa as linhas 2990, 2991 e 3003. São instruções `NOP` e `NOT_TAKEN`, sem entrada na tabela de exceções, onde o Python não entrega sinal real. Com sinal real, elas não apareceram.

**A2:** o instante já existia na base com o SIGCHLD padrão, e o delta não o cria. O caminho do programa não o alcança: dentro do `parada` foram 0 casos.

**O que já estava aprovado segue igual:** os três sinais, o teto, a morte do grupo e os códigos de saída (S8, S9 e S11). Nenhum processo das sondas ficou vivo.

**Fora do escopo, sem piora:** o `ler` com teto, o `ramos_vivos` e o `ler` com o SIGCHLD ignorado. O delta não os toca, e o tratamento volta ao que era quando o `com_teto` acaba.

**Testes:** `tests.test_copia_parada.NoProcesso` passou aqui (10 testes). No registro do CI, os nove mutantes declarados (PS1 a PS9) morreram.

**Afrouxamento real: não.** Nenhuma regra, trava ou teste perde força. O comando que falha deixa de passar por certo quando o SIGCHLD vem ignorado, e isso aperta a conferência.

- ci: f8d873f9a473523b980dba7d4a571a0649df4674 verde

## Rodada 1

Aprovado em `1e30bfd8e96bcb416f4f1bd5f656480bb3ae54e3`, com o CI verde naquele head. O texto abaixo é o daquela rodada.

**A1 (recomendado, resolvido na rodada 2), bin/forge-copia:2988:** reproduzido: com SIGCHLD ignorado, herdado de quem chamou, o `os.waitid` sobe ChildProcessError quando o filho acaba, e o `com_teto` cai também no comando que deu certo. A base devolvia 0, até para o `exit 7`. Sugestão: recusar com motivo claro, sem voltar ao 0 falso.

O conserto ataca a causa: a espera deixa de tomar a trava do `Popen` com a parada solta, e o recolhimento acontece com ela adiada.

- **Teto:** o prazo é conferido depois de espiar o filho, como no `wait(teto)`; a última pausa pode passar do prazo em até 0,05 s, o que não pesa num teto de 600 s. O 124 segue igual.
- **Grupo:** `matar()` segue no mesmo lugar, no teto e em qualquer exceção. Entre abrir o filho e entrar no `try`, quem o encerra é o `parada`, como na base.
- **Exceção de outro tipo:** sobe depois de matar o grupo, e a saída do `with` recolhe o filho com a trava solta.
- **Filho sem recolher:** a sonda o viu em poucos instantes, entre abrir o filho e entrar no `try`; são os mesmos da base, e ali o processo sai logo pelo sinal. Não é efeito do PR.
- **Limite aceito:** depois do teto, o recolhimento espera sem prazo e com a parada adiada. Só demoraria com o filho já morto pelo SIGKILL e preso no sistema; a base também esperava sem prazo nesse ponto. Lido no código, não reproduzido.

**O mesmo instante no `ler_com_aviso`:** concordo que não bloqueia. Ele já existe na base, o diff não o toca nem o piora, e o PR o declara. A S6 o confirma; o item da lista local deve seguir. O `filho`, que espera sem teto, não prendeu em nenhum dos 333 instantes sondados.

**Testes:** os dois testes novos cobrem o instante da trava, o rc, o 124 e a exceção. `tests.test_copia_parada.NoProcesso` passou aqui (8 testes). No registro do CI, os seis mutantes declarados (PS1 a PS6) morreram.

**Tamanho e histórico:** 11 linhas novas de código e um comportamento só; dois commits claros e o fragmento do changelog presente.

**Afrouxamento real: não.** Nenhuma regra, trava ou teste perde força: o teto, a morte do grupo e a saída pelo sinal ficam, e a parada passa a encerrar onde antes prendia.
