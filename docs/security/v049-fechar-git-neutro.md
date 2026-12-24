---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-git-neutro
commit: 955915b6b086a5f45dd8e0898e5d8702a675fdb8
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049-fechar-git-neutro (E1.3918, PR 1721)

Revalidação pelo delta `8c0eb0ad..955915b6`: `bin/forge-fechar`, os testes, uma spec de mutação e o fragmento do changelog. Os três achados da rodada anterior fecharam; nenhum novo.

## Gatilhos
Gatilhos: controle do Forge que decide o envio (pasta de ganchos, destino e rede da cópia).

## Achados

## Sondas

## Achados anteriores
- **A1, fechado** (`bin/forge-fechar:169` e `:198`): toda chave da seção de ganchos vinda da config da cópia recusa push, commit e merge, com rc 128 e sem o git do comando rodar. Sondei nove formas (com e sem valor, com e sem nome, caixa trocada, dois tipos de inclusão condicional, arquivo malformado) e a falha de leitura: todas recusam. A do usuário não é recusada nem trocada.
- **A2, fechado** (`bin/forge-fechar:235`): em envio real a uma pasta local, só a referência pedida chega ao destino. Sondei também outros cinco ajustes de envio da cópia: nenhum acrescenta referência; o de espelho faz o git falhar sem enviar.
- **A3, fechado** (`bin/forge-fechar:76` e `changelog.d/v049-fechar-git-neutro.md:5`): o aviso de usar só em pasta de confiança está nos dois lugares.

## Respostas às perguntas do brief
- **A conferência da pasta de ganchos e do destino pode ser contornada?** Não pela config da cópia, nas formas sondadas nesta rodada e na anterior. O conteúdo da pasta de ganchos do projeto fica fora da conferência: é o risco aceito abaixo.
- **O texto promete só o que o código faz?** Sim: cabeçalho, comentários, mensagens e changelog batem com o que foi sondado.
- **Afrouxamento real: não.** O delta só acrescenta uma recusa e uma neutralização; a junção da leitura numa função só mantém a recusa em caso de falha. Nenhum portão, check ou gancho sai, e o gancho do usuário segue valendo.

## Riscos aceitos e ferramentas
O dono aceitou em 24/12 o risco que resta no `forge-fechar`, com o aviso de usá-lo só em pasta de confiança (`docs/pedidos/v049.md`). O aviso está no texto entregue; este parecer não depende de aceite novo.

Suíte: as 10 partes e as 7 specs de mutação verdes no head. O teste do gancho na config do usuário rodou na parte 8 do CI, com git 2.56.1 e nenhum teste pulado: o script se comporta como o git comum daquela versão. Rodei aqui as classes `ProgramaDaCopia` e `EnvioConferido`: 33 testes OK.
- ci: 955915b6b086a5f45dd8e0898e5d8702a675fdb8 verde

Ferramentas: leitura do delta, sondas em repositório descartável sem rede e testes locais, com git 2.53.0. Lacuna: não há git 2.55 ou mais novo nesta máquina; nessa versão, a prova é a do CI.
