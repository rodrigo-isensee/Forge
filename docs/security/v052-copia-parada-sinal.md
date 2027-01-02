---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-copia-parada-sinal
commit: f8d873f9a473523b980dba7d4a571a0649df4674
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: v052, a parada durante o comando com teto (E900.2026, PR 2124, volta 1)

**Veredito:** aprovado. O bloqueante A1 da rodada 1 está fechado, com sonda própria. Fica um recomendado, que já existia na base e que o uso da ferramenta não alcança. **Afrouxamento real: não:** o delta só acrescenta guarda, três mutantes e dois testes; nenhuma regra, guarda ou asserção saiu.

Gatilhos: nenhum da lista da R-SEGURANCA; o parecer vem da classe C (`bin/forge-copia`, sensível da catraca).

Delta lido: 1e30bfd8e96bcb416f4f1bd5f656480bb3ae54e3..f8d873f9a473523b980dba7d4a571a0649df4674, 4 arquivos, 75 linhas a mais e nenhuma a menos.

## Achados
- A2 (recomendado) bin/forge-copia:2977 · não explorável: só com o `com_teto` chamado fora do `parada()`, o que a ferramenta não faz: SIGTERM ou SIGHUP entre o recolhimento do filho e o fim da função manda SIGKILL ao número já solto; igual na base, não vem deste delta

## Detalhe dos achados
**A1 da rodada 1, fechado** (`bin/forge-copia:2981`, commit f8d873f9a473523b980dba7d4a571a0649df4674). O `com_teto` põe o SIGCHLD no padrão antes de abrir o filho e o devolve no `finally`. A S1 da rodada 1, repetida no head novo, dá 0, como na base. Com o SIGCHLD ignorado e herdado de verdade de um processo pai, dentro e fora do `parada()`:

| Caso | Base | Head anterior | Head novo |
|---|---|---|---|
| comando que sai 0 | 0, sem sinal | queda, sinal ao número solto | 0, sem sinal |
| comando que sai 7 | 0 (código errado), sem sinal | queda, sinal ao número solto | 7, sem sinal |
| teto | 124 | 124 | 124 |
| três sinais, dentro do `parada()` | sai pelo sinal, mas com sinal ao número solto | igual à base | sai pelo sinal, só o grupo dele recebe |
| SIGTERM e SIGHUP, fora | 143 e 129 | queda, sinal ao número solto | 143 e 129, só o grupo dele recebe |

O head novo é melhor do que a base em dois pontos: o código 7 e os três sinais dentro do `parada()`.

**A2, severidade informativa, esforço P, dono: quem escreveu o PR.**
- **Evidência.** Com um SIGTERM em instantes sucessivos da função, fora do `parada()`, o `matar()` mira o número já recolhido no trecho final, na base, no head anterior e no novo, também com o SIGCHLD no padrão. A sonda registra o envio e não o faz.
- **Por que não é explorável.** A ferramenta inteira roda dentro do `parada()` (`bin/forge-copia:3443`); ali o SIGTERM e o SIGHUP já têm tratador, ou seguem ignorados, e o `com_teto` não instala o `matar` neles. Dentro do `parada()`, nenhum instante mandou sinal a número solto no head novo.
- **Correção sugerida, não ensaiada.** Esvaziar o `grupo` logo depois do `p.wait()`, dentro do mesmo `sem_sinal()`.
- **Retificação.** A rodada 1 disse que número solto só recebia sinal no A1. Vale para o uso da ferramenta com o SIGCHLD no padrão, não para a função chamada sozinha.

## Respostas do brief
- **Reposição do SIGCHLD.** É reposto na saída normal, no teto, na exceção, no comando que não existe e na parada durante a espera. Pela leitura, um sinal real a perde em dois intervalos curtos: entre a troca (`:2983`) e o `try` (`:2984`), e dentro do `finally`, até a linha `:3009`. A sonda, que força a parada em qualquer instrução, a perdeu neles e também em instruções sem tratador nas linhas `:2990`, `:2991` e `:3003`, onde o interpretador não costuma entregar sinal. Em todos, a exceção que interrompe é a própria parada (ou o Ctrl-C, fora do `parada()`), e o processo terminou pelo sinal. O tratamento é de cada processo: o de quem chamou a ferramenta não muda. Sem efeito, não é achado.
- **Tratador próprio de quem chama.** Não é tocado: continua o mesmo depois da chamada, nas três versões.
- **O que já estava aprovado.** Um sinal por execução, em instantes sucessivos do `com_teto` e dos dois auxiliares dele, com o SIGCHLD ignorado: 3065 execuções, 1490 dentro e 1575 fora do `parada()`. O SIGTERM foi a todos os instantes contados; o SIGHUP e o SIGINT, a um de cada três. Em 121 delas a função acabou antes do instante marcado. Nenhuma ficou presa, nenhum filho ficou vivo, e toda parada alcançada saiu pelo código do sinal.
- **Com o SIGCHLD no padrão.** A matriz dá o mesmo resultado nas três versões: códigos, teto, três sinais e morte do grupo, com neto.
- **Fora de propósito.** O `ler` com teto, o `ramos_vivos` e o `ler` com o SIGCHLD ignorado não foram tocados pelo delta, que não os piora.

## CI e testes
No head revisado, as 10 partes da suíte, o teto de pulados, a instalação e as verificações longas estão verdes; só o status que espera o parecer está pendente. No registro da mutação, os nove mutantes, PS1 a PS9, morreram; PS7 a PS9 são os deste delta. Aqui rodou só a classe `NoProcesso` de `tests/test_copia_parada.py`: 10 testes, verdes.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas locais, só com processos próprios, todos encerrados, comparando a base, o head anterior e o novo. As sondas por instante tiveram a execução de aquecimento.

## Rodada 1 (commit 1e30bfd8e96bcb416f4f1bd5f656480bb3ae54e3, reprovado)
Texto da rodada anterior, mantido a pedido do brief; o estado atual é o de cima.

**Veredito:** reprovado, por um bloqueante de severidade baixa e correção pequena. O travamento que o PR corrige está corrigido; o que falta é o caso em que o sistema recolhe o filho sozinho. **Afrouxamento real: não:** nenhuma regra, guarda ou asserção de teste saiu.

### Achado da rodada 1
A1, bloqueante, `bin/forge-copia:2988`: com SIGCHLD ignorado, herdado de quem chamou, o `waitid` sobe ChildProcessError: o `matar()` manda SIGKILL ao número já solto e a ferramenta cai com erro; na base saía 0 sem sinal nenhum.

### Sonda da rodada 1
S1, em `tests/`: `python3 -c "import signal;signal.signal(17,1);from pathlib import Path;from apoio_carregar import carregar;m=carregar('m',Path('../bin/forge-copia').resolve());print(m.com_teto(['true'],9))"`. Esperava 0, como na base; obtido: ChildProcessError.

### Detalhe da rodada 1
**A1, severidade baixa, esforço P, dono: quem escreveu o PR.**
- **Evidência.** Com SIGCHLD ignorado, o sistema recolhe o filho assim que ele morre. O `waitid` de `bin/forge-copia:2988` não o acha, o `except BaseException` chama o `matar()`, e o `killpg` vai a um número que já não é deste processo. Um registro posto no `killpg` mostrou o envio do SIGKILL ao número solto, com o comando que sai 0 e com o que sai 7. Na base, a mesma sonda dá 0 e nenhum sinal.
- **Alcance.** O SIGCHLD ignorado passa de pai para filho e chega à ferramenta pelo shell. O `timeout` do sistema o devolve ao padrão, e por isso a chamada que passa por ele não é atingida; a direta é.
- **Consequência.** O efeito certo é a queda com erro. Atingir outro grupo do mesmo usuário exigiria o número ser reusado no intervalo de uma pausa da espera (até 50 ms): não foi reproduzido, e não há caminho de ataque.
- **Por que bloqueia.** O brief pede que número solto não receba sinal, e a regressão em relação à base está provada.
- **Correção mínima, conferida numa cópia descartável.** Devolver o SIGCHLD ao padrão no começo do `parada()`, por onde passa todo uso da ferramenta: `signal.signal(signal.SIGCHLD, signal.SIG_DFL)`. Com ela, não houve sinal ao número solto, o comando que sai 7 dá 7 (a base dava 0) e os 8 testes da classe `NoProcesso` seguem verdes. A S1 chama o `com_teto` fora do `parada()`; para fechá-la também, pôr a mesma linha no `com_teto`, ou não chamar o `matar()` quando o motivo é ChildProcessError. Pede um teste com o SIGCHLD ignorado.

### Respostas da rodada 1
- **Algum filho sobrevive à parada ou ao teto?** Não, nos casos exercitados: no teto, o neto morre com o grupo; em 40 paradas em instante sorteado, com os três sinais, nenhum neto ficou vivo e a saída foi sempre a do sinal. Limite: se o comando já terminou por si e o sinal cai entre essa saída e o recolhimento, o neto que ele deixou segue vivo, como no fim normal do comando. Só apareceu com o instante forçado, e não é achado.
- **O sinal vai só ao grupo criado aqui?** Sim, fora do A1: o filho abre sessão própria, e a espera não o recolhe, o que mantém o número dele reservado até o `matar()`.
- **Número reaproveitado recebe sinal?** Só no A1. No caso comum, o recolhimento saiu do `try` que chama o `matar()`, o que é melhor do que na base.

### CI, testes e ferramentas da rodada 1
No head revisado, as 10 partes da suíte, o teto de pulados, a instalação e a mutação das specs do diff terminaram verdes; só o status que espera os pareceres está pendente. Aqui rodou só a classe `NoProcesso` de `tests/test_copia_parada.py`: 8 testes, verdes.

Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas locais, só com processos próprios, comparando a base e o head. O `ler_com_aviso`, que o PR declara fora do escopo, não foi revisado.
