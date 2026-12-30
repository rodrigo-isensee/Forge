---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-hook-portao-pelo-resultado
commit: e1d7b3066d16792e0bfae38273d6b50f2637b7cd
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, a trava do pedido decide pelo resultado da edição (E900.1178, PR 2018)

**Veredito:** aprovado, com uma recomendação de gravidade baixa.

afrouxamento real: não. As leituras novas só se somam às de antes, e basta uma recusar. Em 20 mil edições sorteadas, nenhuma recusa da base sumiu nas três conferências.

Gatilhos: controles do Forge (`hooks/conformidade.py`).

- ci: e1d7b3066d16792e0bfae38273d6b50f2637b7cd verde

## Achados
- A1 (recomendado) hooks/conformidade.py:1945 · a guarda da linha de portão normaliza a quebra de linha do pedido antes de conferir (linha 1866); a da linha protegida e a da decisão (linha 2058) não. Falta alinhar as três. Reproduzido; nessas duas, igual à base.

## Sondas

## Detalhe dos achados
**A1.** Gravidade baixa, esforço P, dono: `tech-lead`.
- **Evidência:** com o mesmo pedido de mentira, as três guardas respondem igual na quebra simples e diferente na quebra dupla. O PR fecha a da linha de portão e deixa as outras duas como na base, então não piora nada.
- **Alcance:** nenhum pedido da pasta de controle usa quebra dupla hoje, e a conversão de um pedido que já tem linha protegida é recusada.
- **Correção mínima:** aplicar às linhas 1945 e 2058 a mesma normalização da linha 1866, no caminho do Edit e do MultiEdit, sem mudar o do Write, com um caso de quebra dupla no teste de cada guarda.

## O que foi conferido
- **O caso inteiro ou só o exemplo:** com quebra simples, as três guardas comparam o texto antes e depois da edição, sem depender do trecho do exemplo; ocorrência única, todas as ocorrências, lista de edições e aspas de outra forma passam pela mesma função (`hooks/conformidade.py:1957-1979`). Com quebra dupla, falta o A1.
- **Erro ao calcular o resultado:** injetei um erro na função e rodei o hook inteiro. Num projeto, a edição do pedido é recusada; nas duas sessões testadas, a resposta é a mesma da base. Não achei entrada que provoque erro no código novo.
- **Edição que o hook não lê:** com linha protegida no pedido, recusa. O PR não muda essa resposta.
- **Texto com as aspas convertidas:** o reaproveitamento entre as edições de uma lista manteve todas as recusas da base no sorteio, que incluiu listas e aspas das duas formas.
- **Custo:** 300 edições sobre um pedido de 240 mil bytes levaram 0,41 s, contra 1,99 s na base.

## CI e testes
No head revisado, as 10 partes da suíte, a instalação, a conferência da catraca e as cinco specs de mutação do diff terminaram verdes; só `bateria (espera parecer)` e `catraca (espera rótulo)` estavam pendentes. Aqui rodou `tests/test_portao_pelo_resultado.py` (4 testes, verdes), além do sorteio e das sondas locais.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas locais com texto de mentira. O comportamento do editor na quebra dupla vem do comentário do código e do teste do autor; não o medi aqui. Não rodei varredura de segredo nem análise estática.
