---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-contador-conta-cartoes
commit: 7f42e85e39c7726bed863c933337026ea6b9bcec
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: o contador da versão conta cartões (v052 E900.1160, PR 2012)

**Aprovado, com duas recomendações não exploráveis.** Lido o diff inteiro da base 5aaf8f115f4a89cade139088033f58fe03ecf8c1 até o `commit:`: `bin/forge-contador`, `bin/forge-fechar`, a nota, o documento do fechamento e os testes.

- ci: 7f42e85e39c7726bed863c933337026ea6b9bcec verde

afrouxamento real: não. A unidade da contagem muda de PR para cartão por ordem do dono de 30/12; o teto, a forma da linha e tudo o que vem depois do corte ficam iguais. Um caso antes recusado passa a ser aceito: cartões no teto com menos PRs que o teto (reproduzido, ver abaixo). É o efeito da ordem, e não a perda de um controle: o corte só abre o PR da marca em rascunho, que segue com pareceres, CI e o merge da main pelo dono.

## Gatilhos
Gatilhos: nenhum da lista fixa; revisto a pedido do brief, porque o corte da versão passa a depender do quadro.

## Achados
- A1 (recomendado) bin/forge-contador:210 · não explorável: linha de cartão com espaço antes da barra, ou com o ID vazio (linha 215), fica fora da conta sem entrar no aviso (reproduzido). Só diminui o N. Correção: somar essas linhas às que o aviso já conta.
- A2 (recomendado) bin/forge-contador:219 · não explorável: o mesmo ID em duas linhas conta duas vezes, e data no futuro conta em toda versão, sem aviso (reproduzido). O corte pode abrir a marca cedo. Correção: contar cada ID uma vez e deixar data futura fora, com aviso.

## Sondas

## O que foi conferido
- **O quadro é só dado.** O texto passa por separação de células e leitura de data; nada dele vai a comando. O `forge-fechar` usa só a primeira linha da saída, e só na forma `<versão>: N de teto`, com números. Sonda: texto de comando no ID, no título e na data não executou nada.
- **O aviso não repete texto do quadro**, só a quantidade; sequência de terminal no cartão não chega à tela.
- **Linha torta:** célula a mais ou a menos, falta da barra final, separador de linha Unicode (U+2028) no título e data ilegível ficam fora e entram no aviso. A exceção é o A1.
- **Falha fechada:** quadro que não é UTF-8, versão sem commit que a traga e data ilegível no commit da marca saem com erro, e o corte para. Sem quadro, o corte não acontece e diz por quê.
- **Tamanho:** linha de 2 MB, 200 mil barras e 200 mil contrabarras seguidas terminam em até 0,5 s.
- **Leitura do git:** a versão entra escapada na busca, depois de validada como três números, e as leituras seguem pela função que neutraliza a config da cópia.

## O corte contra o critério de hoje
Três cortes simulados, com teto 2, quadro e servidor de mentira:

| PRs | Cartões | Resultado |
|---|---|---|
| 1 | 2 | abre a marca em rascunho; antes, não abria |
| 1 | 1, repetido em duas linhas | abre a marca em rascunho (A2) |
| 0 | 2 | para com erro: não há fragmento para a seção da versão |

Pelo critério em vigor, que é de entregas, o corte não fecha com menos, salvo o quadro com erro do A2. O corpo do PR diz que o corte "passa a recusar o que antes aceitava"; a primeira linha da tabela mostra que também aceita o que antes recusava. Convém o autor acertar essa frase.

A contagem deixa de vir de arquivos da `develop`, que passam por PR, e passa a vir do quadro, que é local e não passa. Quem grava o quadro já podia mover cartões; o ganho possível é adiantar um PR em rascunho.

## Detalhe dos achados
**A1, severidade informativa, esforço P, dono: `tech-lead`.** A ferramenta que move cartões nunca grava essas formas; só a edição à mão. O erro atrasa a versão, não a adianta.

**A2, severidade baixa, esforço P, dono: `tech-lead`.** A ferramenta tira a linha repetida ao mover e grava a hora do momento, então o caso também pede edição à mão. Não há ganho para um atacante: quem edita o quadro pode escrever linhas inteiras, e a correção só pega o engano.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodado aqui: `tests/test_contador_conta_cartoes.py` (14 testes, verdes), 17 sondas do contador e três do corte. A suíte e a mutação são as do CI. No CI do head, só o check que espera este parecer está pendente.
