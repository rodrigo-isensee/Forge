---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-fila-a01
commit: 8a940cc2bd38cacd146fdb7493eec81e5989daea
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: v052, item A01 (E900.1833, PR 2103)

Aprovado, com uma recomendação não explorável. O item A01 só aperta: a conferência da entrega passa a pedir o resultado de cada id das specs da branch, na rodada da própria spec.

Gatilhos: controle do Forge (`bin/forge-check`)

## Achados
- A1 (recomendado) bin/forge-check:4930 · não explorável: id fora do formato aceito pela ferramenta de mutação, com um caractere que não se codifica em UTF-8, recusa a entrega (rc 1) com erro de execução no lugar do motivo (reproduzido). Correção: tratar o id fora do formato como `id ilegível`.

## Sondas

## Detalhe dos achados
**A1:** severidade baixa, esforço P, dono: o autor da branch. Não há ganho para ninguém: a entrega segue recusada, e a ferramenta de mutação recusa a mesma spec antes de rodar. A base já falhava assim pelo campo `pedido`; o item leva o caso também ao id. Cabe em cartão.

**O que foi provado** (base e head lado a lado, com registros montados num repositório descartável)
- O registro completo segue aceito.
- Incompleto, com resultado de outra classe, ou com os resultados na rodada de outra spec: aceito na base, recusado no head.
- De outro head, de outro pedido ou de rodada parcial: recusado nos dois.
- Nenhum registro testado era recusado na base e passou a ser aceito no head.
- Id com controle de terminal, quebra de linha e marca de direção: a mensagem sai numa linha só, sem o controle (`bin/forge-check:4999`). Id de 5 milhões de caracteres: mensagem cortada, em 0,6 s.
- Linha de 7 milhões de caracteres e 300 mil linhas de resultado: lidas em 0,2 s.

**Limite do controle:** o registro é um arquivo de quem entrega, e a conferência o lê sem rodar nada. Isso já era assim. A prova independente é a mutação do CI, que roda a spec do diff. O item não muda esse limite. O detalhe foi entregue fora deste arquivo.

**Catraca:** pede o rótulo pelo arquivo protegido. Afrouxamento real: não. As condições anteriores seguem, com a mesma mensagem, e a nova só recusa a mais. Nenhum teste foi apagado ou enfraquecido.

**Provas:** suíte, instalação, conferência da catraca e mutação das specs do diff verdes no CI do head (rodadas 53251273635 e 53251273565).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do diff e sondas locais; suíte e mutação são as do CI, sem repetir aqui. Nenhuma ferramenta faltou.
