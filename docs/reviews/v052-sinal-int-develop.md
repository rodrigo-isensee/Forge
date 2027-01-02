---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-sinal-int-develop
commit: 7698410456a3d9c7a887cc8f17636bc5ae008ff2
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052 (E900.1779), o teste do Ctrl+C manda o sinal com o atalho na espera pelo claude (PR 2096)

Lido: o diff inteiro contra a base (`c5ed6a38467ef296cdba5437039659c6db1e80c9`), 1 commit e 2 arquivos; o módulo de teste e a linha do atalho que abre o `claude`.

## Sondas
- S1 · o módulo `tests.test_jarvis_forge_sinal`, no head · espera: verde · obtido: 9 testes OK
- S2 · INT com o `claude` aberto e o atalho parado em cada uma das 6 chamadas entre a criação do processo e o `wait4` · espera: a falha da `develop` · obtido: saída -2 nas 6
- S3 · o mesmo INT na entrada do `wait4` · espera: o atalho segue e sai com 7 · obtido: saída 7
- S4 · atalho alterado para perder o código do `claude`, contra o caso do Ctrl+C · espera: o teste cai · obtido: caiu, `0 != 7`
- S5 · atalho alterado para não esperar o `claude` · espera: o teste cai · obtido: caiu, `não aconteceu: claude recebeu o INT`
- S6 · atalho alterado para encerrar no INT · espera: o teste cai · obtido: caiu, `130 != 7`
- S7 · atalho alterado para ignorar o INT, que o `claude` herda · espera: o teste cai · obtido: caiu, `não aconteceu: claude recebeu o INT`

## Parecer
**Aprovado**, sem achado.

afrouxamento real: não. O atalho não muda, nenhuma conferência saiu dos dois casos e o caso do Ctrl+C ainda derruba os quatro atalhos defeituosos das sondas S4 a S7. O que mudou foi o momento em que o teste manda o sinal.

- ci: 7698410456a3d9c7a887cc8f17636bc5ae008ff2 verde

### A causa
Provada. A rodada 53238232068 da `develop` caiu só neste teste, com `-2 is not None`. A S2 reproduz esse -2 em todas as chamadas entre a criação do processo e o `wait4`; a S3 mostra que, no `wait4`, o atalho já segue esperando. As 6 chamadas são 5 `rt_sigprocmask` e 1 `rt_sigaction`, como o PR descreve.

### O caso do Ctrl+C
Confere o mesmo de antes: o `claude` recebe o INT, o atalho continua vivo, sai com o código 7 do `claude`, a limpeza do fim roda e nada sobra. O teste ainda espera o `claude` abrir antes do sinal. Se o `wait4` parado fosse de outro filho, essa espera estouraria o prazo e o teste cairia, sem passar por engano.

### O caso da criação do claude
Confere o mesmo de antes. A contagem das posições, o ponto do sinal, a recusa da criação antes da posição e o retorno são os mesmos; o laço só foi para `entradas`. O vigia de 20 s continua cancelado ao sair do laço, porque o gerador fecha no retorno.

O aviso da catraca (valor esperado trocado) vem só do texto de uma mensagem: `antes da chamada {posicao}` virou `antes da chamada esperada`. A condição conferida é a mesma. A mensagem perde o número da posição nessa falha, custo pequeno e sem necessidade de correção.

### Quem usa de verdade
Na prática, a janela só afeta o teste. Ela existe no atalho, mas são 6 chamadas de sistema logo após a criação do processo. Para o Ctrl+C fechar o atalho com a sessão aberta, ele teria de ficar fora da CPU durante toda a abertura do `claude`, com a tecla apertada nesse intervalo. Antes de o `claude` instalar o próprio tratador, o mesmo Ctrl+C encerra os dois, que é o esperado na abertura. O tempo de abertura do `claude` real não foi medido, nem pelo autor nem aqui.

### Limite
O número do `wait4` em aarch64 (260) confere com a tabela do kernel, sem rodada nessa máquina.

### Tamanho e commits
Só teste e changelog, um comportamento, um commit com mensagem clara. Não rodei a suíte nem a mutação do CI.
