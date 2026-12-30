---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-recibo-le-a-fala-certa
commit: 599446a7ed5078fd95d4e4a68fbcec03f54fc331
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052 (E900.1174, PR 2017, o hook do recibo lê a fala certa, head 599446a7)

Gatilhos: controle do Forge em `hooks/` (`hooks/recibo.py`, conferência da fala no Stop).

## Resumo
O texto de uma mensagem que também aciona ferramenta deixa de fechar o turno, mesmo quando o cliente grava a mensagem em vários registros com um aviso no meio. Aprovado, com uma recomendação sem caminho de ataque.

- afrouxamento real: não. Os casos que deixam de voltar têm recibo antes do agente, e a base já os aceitava sem o aviso no meio; a regra (`hooks/recibo.py:119`) não está no diff, e o head ainda recusa casos que a base deixava passar.
- ci: 599446a7ed5078fd95d4e4a68fbcec03f54fc331 verde

## Respostas do brief
1. **Alguma fala sem recibo passa a ser aceita?** Não, com transcrito na forma que o cliente grava. Na sonda diferencial, 376 combinações passaram de recusa a aceite, e em todas há um texto com a linha do contador antes do primeiro agente. A fala final de outra mensagem segue sem valer como recibo do agente acionado depois do aviso.
2. **Transcrito torto ou sem id falha para o lado certo?** Sim para id ausente, nulo, número, lista, objeto ou booleano, id em só um dos registros, ids diferentes, linha JSON partida e `message` ausente ou que não é objeto: o head decide como a base e recusa, sem exceção de código. Duas formas que não se sabe que o cliente grave passam a ser aceitas: id de texto vazio ou só de espaço (A1) e chamada de ferramenta em registro que não é do assistente, com o id do texto (`hooks/recibo.py:111` não olha o tipo do registro).
3. **Fica mais rígido onde?** Agente acionado antes do recibo na mesma mensagem, com aviso depois, agora volta. É o que a regra já pedia, e o PR o declara.

## Provas
- Sonda diferencial, base e head, em transcritos de mentira: 24498 combinações de até 5 registros (recibo, nota, agente e outra ferramenta em duas mensagens, aviso, resultado). Iguais: 23508. De recusa a aceite: 376. De aceite a recusa: 614.
- Os 376 casos, sem os avisos, passam todos na base.
- Forma do id e do registro: 16 casos, sem exceção de código em nenhum.
- Teste do diff: `tests/test_recibo_le_a_fala_certa.py`, 7 testes, OK.
- CI do head: suíte (10 partes), catraca e mutação das duas specs do diff verdes; só a `bateria` espera os pareceres. A suíte e a mutação não foram rodadas aqui.

## Achados
- A1 (recomendado) hooks/recibo.py:67 · não explorável: id de texto vazio ou só de espaço conta como id válido, e duas mensagens assim viram uma só (reproduzido: a base recusa, o head aceita). Correção: tratá-lo como ausente, com o caso no teste.

## Sondas

## Detalhe dos achados
**A1**, informativa, esforço P, dono: quem mantém o hook. O transcrito é gravado pelo cliente, e não há registro de que ele grave id vazio. Quem pudesse escrever no transcrito escreveria o próprio recibo, então o caso não dá ganho a ninguém. Fica como coerência com a regra do próprio diff, de que id inválido vale como ausente. A outra forma da resposta 2 tem a mesma análise e não pede mudança.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e do hook, sondas locais e os checks do PR 2017. O `gitleaks` não está no ambiente: a varredura de segredos do diff foi só por leitura, sem achado. O diff não toca dependências.
