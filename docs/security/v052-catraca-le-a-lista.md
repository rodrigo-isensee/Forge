---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-catraca-le-a-lista
commit: c6727e4c1b3d0d03a20f8397d5e3592695683d7d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, E900.1151 (PR 2011)

Aprovado, com duas recomendações. Nenhuma forma nova de texto dispensa o rótulo do dono para arquivo protegido. Nas sondas, nenhum item escondido em comentário passou a contar na lista da main. O passo do texto fica mais fraco em poucas formas, e uma parte delas não está na descrição do PR (A1 e A2).

Gatilhos: controles do Forge (`tests/catraca.py`).

- ci: c6727e4c1b3d0d03a20f8397d5e3592695683d7d verde

## Achados
- A1 (recomendado) tests/catraca.py:2052 · não explorável: em poucas formas de etiqueta ou de cerca recuada, a página mostra a linha `Rótulo: sem afrouxamento` e o passo do texto deixa de barrá-la; a develop barra. O rótulo segue exigido no passo de regras.
- A2 (recomendado) tests/catraca.py:2514 · não explorável: o texto alternativo de uma imagem conta como o qualificador da linha do modelo, embora a página mostre a imagem; a develop barra. O rótulo segue exigido no passo de regras.

## Sondas

## O que deixa de ser recusado
| Forma | O que muda | Serve para esconder um afrouxamento? | Outro passo ainda exige o rótulo? |
|---|---|---|---|
| 1. Item da lista da main, ou seção, depois de um sinal de comentário que é só texto | O sinal citado como código ou escapado não apaga mais o que vem depois. O item, que a página mostra, passa a contar. | Não. O item fica à vista de quem lê o PR. | Sim, para arquivo protegido. A presença do item na lista só é conferida aqui, e o item visível cumpre o que ela pede. |
| 2. Linha que declara não haver afrouxamento, quando a página não a mostra | O texto escondido não reprova mais o passo do texto. | Não. Quem lê o PR não vê a declaração, e ela não libera nada. | Sim. |
| 3. Linha do modelo do PR escrita com entidade | É lida como a linha do modelo, que a develop já aceita na grafia comum. | Não. A página mostra a mesma frase. | Sim. |

O passo de regras decide pelos arquivos do diff, pelos eventos do rótulo e pelo título. Ele não lê o corpo do PR para dispensar o rótulo (`regra_protegidos`, `tests/catraca.py:1331`; o corpo do PR só entra no modo `pr-texto`, na linha 2962, na lista da main, que só acrescenta recusa, e no relato dos rotulados, que só informa). O workflow roda os dois passos, e o check exigido `catraca` não sai enquanto o de regras espera o rótulo (`.github/workflows/catraca.yml:48-74` e `115-136`).

## Há afrouxamento real de controle?
**afrouxamento real: sim**, pequeno e só no passo do texto. Nas três formas da tabela, o que sai é recusa indevida. Em A1 e A2, a develop barra uma declaração que a página mostra, e esta branch não. A exigência do rótulo do dono não muda em nenhum caso.

## Detalhe dos achados
- **A1.** Severidade baixa. Na dúvida, a linha que barra deveria seguir contando, e nessas formas ela é descartada: a etiqueta é lida através de uma linha em branco, que na página a encerra, e o conteúdo da cerca recuada não é tratado como código (`tests/catraca.py:2038-2064`). Quem escreve o PR não ganha liberação: o rótulo continua pendente, e uma frase comum com o mesmo sentido já não é barrada na develop. Correção mínima: no modo que barra, não atravessar linha em branco na etiqueta, e não abrir comentário dentro de cerca duvidosa, com um caso de teste para cada. Esforço P. Dono: autor da branch.
- **A2.** Severidade baixa, com o mesmo alcance de A1. Correção mínima: não usar o texto da imagem como qualificador, com um caso de teste. Esforço P. Dono: autor da branch.
- **Descrição do PR.** A seção "Deixa de recusar algo" diz que a linha deixa de barrar quando a página não a mostra. A1 e A2 são casos em que a página mostra a linha, e convém que o dono os conheça antes de decidir sobre o rótulo.

## Provas
- Testes do diff na cópia de revisão: 11 testes, `OK`, inclusive o do maior corpo no prazo.
- Item da lista da main: mais de 22 mil corpos de mentira, comparados com um leitor de blocos escrito para a sonda. Nenhum item dentro de comentário foi aceito.
- Os dois passos, no diff real deste PR e sem o rótulo: com um corpo de mentira de cada forma da tabela e um de A1, o passo do texto passou e o de regras ficou na espera do rótulo (código 3, check exigido pendente). No controle, com a linha visível comum, o passo do texto reprovou e o de regras ficou na mesma espera. A2 foi reproduzido só na função que lê a linha.
- As trocas nas specs de mutação antigas mantêm as guardas e acompanham o texto novo do código. A mutação está verde no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, testes do diff e sondas locais. O leitor da sonda segue a especificação pública do formato e não cobre listas nem citações; não houve comparação com a página gerada pelo GitHub. Uma sonda extra de tempo não rodou, porque um controle local a recusou; o tempo fica provado só pelo teste do PR. Suíte e mutação só no CI.
