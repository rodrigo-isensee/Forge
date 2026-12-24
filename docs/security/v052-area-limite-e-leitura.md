---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-area-limite-e-leitura
commit: 49544236cf300a9c2d111568b9e1e2ff4f3ad731
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v052, E900.83 (PR 1744)

Aprovado, sem achados. O salvamento da área passa a conferir tipo e tamanho do que de fato é salvo, recusa em mais casos do que a base e segue sem mostrar o valor encontrado.

Gatilhos: controles do Forge (`bin/forge-check`), segredos e configuração (busca de credencial antes de salvar a área).

- ci: 49544236cf300a9c2d111568b9e1e2ff4f3ad731 verde

## Achados

## Sondas

## O que foi conferido
- **Medição:** os mesmos 24 casos em áreas descartáveis, com a versão da base e a do head, só com credencial falsa montada em partes. Nenhuma credencial que a base barrava passa a ser salva no head.
- **Limite de tamanho:** `bin/forge-check:7500-7513` lê modo e tamanho do que está preparado, sem abrir o conteúdo. Arquivo acima do limite com acento, com quebra de linha no nome ou renomeado era salvo na base e é recusado no head.
- **Filtro do git na config pessoal:** o limite e a busca olham o mesmo conteúdo, o que é salvo e enviado. Com um filtro que troca o arquivo por um ponteiro, só o ponteiro sai da máquina, e os ganchos de envio ficam desligados pela chamada. Com um filtro que aumenta o arquivo, a base salvava acima do limite e o head recusa.
- **Busca de credencial:** a linha como está continua sendo lida, e a leitura sem o byte nulo isolado só soma achados (`bin/forge-check:7534-7535`). Texto de dois bytes por letra, nas duas ordens de byte, passa a ser recusado.
- **Tipo de arquivo:** a condição agora é uma lista do que se aceita, arquivo comum ou apagado (`bin/forge-check:7578`). Atalho novo e arquivo comum trocado por atalho são recusados.
- **Falha de leitura:** lista ou tamanho que o git não lê recusa o salvamento e desfaz o preparado (`bin/forge-check:7574-7577`).
- **Avisos:** trazem o nome do arquivo, a linha e o tipo, nunca o trecho encontrado no conteúdo. Os nomes passam pela mesma limpeza de caracteres de controle (`bin/forge-check:7578-7589`).
- **Ordem:** todas as recusas vêm antes do commit e do envio.

## Tabela de guardas
Conferida à mão contra o código. Cada condição nova tem mutante que a desliga e um teste que falha por causa dela. As duas isenções valem: uma é a condição da base com a variável renomeada; a outra é a escolha entre dois avisos, que deixou de existir.

As duas specs do PR 1739 ainda provam o que provavam: a guarda da leitura que falha continua desligada pelo mutante e barrada pelo mesmo teste, só com o trecho atual da linha. O mutante acrescentado prova que a credencial achada recusa o salvamento. Nenhum mutante saiu. As quatro specs terminaram verdes no CI.

## Há afrouxamento real de controle?
**Afrouxamento real: não.** Um único caso medido passou de recusado a salvo: arquivo grande no disco que o filtro pessoal troca por um ponteiro pequeno. O arquivo grande não é salvo nem enviado, então o limite continua valendo para o que sai da máquina. Nos demais casos que mudaram, o head recusa o que a base aceitava. Nos testes, nenhuma asserção foi retirada; a do aviso de credencial ficou mais exigente.

## CI e testes
No head revisado, as 10 partes da suíte, a instalação, a bateria e as quatro specs de mutação terminaram verdes. Restam o portão que espera os pareceres e o rótulo do dono. Os 25 testes do arquivo tocado passam também aqui.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sonda local em áreas descartáveis e os testes do arquivo tocado. Suíte e mutação não rodaram aqui, só no CI.
