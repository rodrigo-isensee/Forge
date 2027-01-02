---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-tamanho-duas-funcoes
commit: f9517063f11baaa6b6c50331a9bf4f6b41ed0e29
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-01
---
# Review: v052 (E900.1760), corte sugerido com as linhas de cada função nova (PR 2093)

Lido: o diff inteiro contra a base (`aafe24463cf1cbf709e2c2bc8fccab8087c896c6`), 2 commits e 4 arquivos; no `bin/forge-check`, quem chama `linhas_por_funcao` (`corte_do_intervalo`) e quem decide a recusa pelo tamanho.

## Sondas
- S1 · os 11 testes da classe `CorteSugerido`, no head · espera: verdes · obtido: 11 OK
- S2 · a entrada do primeiro teste novo no módulo da base · espera: tudo no contexto do cabeçalho · obtido: `velha` 11 e `LIMITE` 3, sem as funções novas
- S3 · 513 diffs reais de arquivo, das 150 últimas junções da base: soma nova, soma antiga e `--numstat` · espera: iguais · obtido: iguais nos 513; a divisão mudou em 224
- S4 · git real: duas funções novas abaixo de `velha` · espera: cada uma com as suas linhas · obtido: `velha` 2 (linhas em branco), `a` 4, `b` 2; soma 8
- S5 · git real: classe nova com dois métodos; classe antiga com dois métodos novos · espera: tudo na classe, nos dois casos · obtido: isso
- S6 · git real: função removida; assinatura trocada · espera: a linha removida no contexto · obtido: isso, com a soma igual ao `--numstat`
- S7 · git real: decorador de 4 linhas sobre função nova de 2 · espera: soma igual, parte do decorador no contexto · obtido: isso
- S8 · git real: texto sem recuo dentro de função nova · espera: soma igual · obtido: soma igual; do texto em diante, as linhas vão ao contexto
- S9 · shell: `nome() {`, `function nome {` e chave na linha de baixo · espera: só a primeira forma separada · obtido: isso, com a soma igual
- S10 · linha com CR solto no meio, seguido de `+def z():` · espera: soma igual · obtido: soma igual, com o contexto em -1
- S11 · junção simulada com a `develop` em f55cc27c22776c2b9ffaca273d1cb906e4e97810 · espera: sem conflito · obtido: sem conflito

## Parecer
**Aprovado**, sem achado.

afrouxamento real: não. A mudança fica em `linhas_por_funcao`, que só alimenta o texto do corte sugerido. A recusa sai de `linhas_de_codigo`, do teto e do motivo no corpo do PR, e nada disso está no diff. A catraca aponta só `bin/forge_tamanho.py`, por ser arquivo protegido.

- ci: f9517063f11baaa6b6c50331a9bf4f6b41ed0e29 verde

### O que foi pedido
- **Função nova:** num trecho com funções novas, cada uma leva as suas linhas. O resto e as linhas removidas ficam no contexto do cabeçalho.
- **Soma:** cada linha que vai para uma função nova sai do contexto na mesma conta, então o total do arquivo não muda. Os 513 diffs reais confirmam.
- **Nome exibido:** segue só o identificador, pela mesma expressão de antes; o resto da linha do autor não chega ao terminal.

### O método conta na classe
Está certo para o corte sugerido. É o que o git já faz com o método novo em classe antiga, e assim a classe nova e a antiga têm o mesmo critério. A classe é também a menor parte que costuma ir sozinha num PR. O custo: uma classe nova acima do teto sai inteira, marcada para cortar à mão, como antes.

### Os limites escritos no PR
Aceitáveis neste item. Em todos, a linha fica no contexto do cabeçalho, como na base, e o total não muda.

- **Outras linguagens e `function nome`:** nada piora em relação à base.
- **Decorador de várias linhas:** as linhas do meio ficam no contexto; a função de baixo perde poucas linhas na sugestão.

Dois limites que o PR não lista, ambos só na sugestão e sem necessidade de correção:

- **Texto sem recuo dentro da função** (texto de várias linhas ou heredoc): dele em diante, as linhas voltam ao contexto. O comentário da expressão já diz que a linha sem recuo encerra a função.
- **CR solto no meio da linha:** o contexto pode sair com número negativo na sugestão. Não apareceu em nenhum dos 513 diffs.

### Testes e CI
- Os dois testes novos cobrem a função nova, o decorador, o comentário, a linha sem dona, a removida, a classe e o contexto que fica sem linhas. Nenhum teste antigo mudou.
- A spec declara um mutante para cada uma das quatro guardas novas, e a mutação dela passou no CI.
- CI do head: as 10 partes da suíte, a instalação, a conferência da catraca e a mutação da spec concluídas e verdes. Pendentes, só `bateria (espera parecer)` e `catraca (espera rótulo)`.
- Aqui rodei só a classe de teste tocada e as sondas. Não rodei a suíte nem a mutação.

### Tamanho e commits
31 linhas de código e um comportamento só, em dois commits com mensagem clara. O fragmento do changelog descreve o que muda e o que não muda.
