---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-tamanho-duas-funcoes
commit: f9517063f11baaa6b6c50331a9bf4f6b41ed0e29
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-01
---
# Review de segurança: v052 E900.1745 (PR #2093)

Gatilhos: controles do Forge (`bin/forge_tamanho.py`, arquivo protegido pela catraca), entrada não confiável (o diff do autor).

Lido: o diff inteiro de `aafe2446` a `f9517063` e os chamadores do corte (`bin/forge-check:1692-1766`, `tests/catraca.py`, `violacoes_do_tamanho`). Suíte: CI do head verde (run 53229103269: as dez partes, python 3.14, instalação, mutação do diff, teto de pulados); só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes. Rodado aqui: a classe `CorteSugerido` (11 testes, OK) e as sondas abaixo.

afrouxamento real: não. O total que decide a recusa vem do `--numstat` (`linhas_de_codigo`), que o PR não toca; `linhas_por_funcao` só alimenta o texto do corte sugerido. O teto, a exceção no corpo do PR e a recusa ficam iguais. A catraca aponta o arquivo só por ele ser protegido.

## Achados
- A1 (recomendado) bin/forge_tamanho.py:142 · não explorável: o nome da função nova sai sem limite de tamanho (S3); o contexto do `@@` o git já cortava em 80 bytes. Só alonga a mensagem, sem controle, espaço nem mudança na recusa. Correção: cortar o identificador em 80 caracteres em `linhas_por_funcao`.

## Sondas
- S1 · função, classe e casca novas com escape de terminal, bidi, U+2028 e frase depois do nome · espera: só o identificador ou `topo` · obtido: `a`, `f`, `g`, `h` e `topo`, sem controle nem espaço
- S2 · 60 mil trechos sorteados, com controle, bidi e cabeçalho falso · espera: nenhuma exceção, soma igual à da base e nome só com letras, dígitos, `_` e `.` · obtido: igual
- S3 · função nova com nome de 200 mil letras e 160 linhas, na abertura · espera: recusa com nome curto · obtido: recusa, com mensagem de 200 mil caracteres
- S4 · sete formas de trecho de 250 mil a 1 milhão de caracteres (palavra repetida, espaços, decoradores, cabeçalhos) · espera: tempo proporcional ao tamanho · obtido: até 0,25 s em 1 milhão
- S5 · 40 mil funções novas de uma linha, na abertura e na volta · espera: recusa sem travar · obtido: recusa nas duas, 0,79 s no total
- S6 · cabeçalho de trecho falso dentro de uma linha do autor, com número enorme · espera: recusa pelo total real · obtido: recusa com 161 linhas; só o corte sugerido sai com número errado, como na base

## Detalhe dos achados
**Nome na tela.** `FUNCAO_NOVA` só decide se a linha abre função; o nome sai de `IDENTIFICADOR_DO_CONTEXTO`, a mesma redução do contexto do `@@`, e `sem_controle` ainda passa em todo nome no `texto_do_corte`. Toda linha que casa a primeira expressão casa a segunda, logo não há exceção por nome ausente (S2).

**Travamento.** As duas expressões novas não têm repetição aninhada ambígua (S4). O `corte_sugerido` cresce mais que o proporcional com o número de funções, e agora um arquivo novo chega a muitas; o custo é da mesma ordem do que a base já tinha com muitos contextos (40 mil: 0,29 s aqui, 0,61 s na base com contextos distintos).

**Acima do teto.** Nenhuma sonda passou. Erro no cálculo do corte encerra a conferência com falha, sem gravar resultado aprovado (falha fechada).

**A1.** Quem: o autor do PR. Ganho: nenhum sobre o controle, só uma mensagem longa no próprio PR. Severidade: informativa. Esforço: P. Dono: `tech-lead`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática e sondas locais em repositório descartável. O diff não traz credencial, dependência nem configuração.
