### Adicionado
- Hook `agentes`: o agente iniciado com brief selado que passa do prazo do registro vai para `interrompidos` com o motivo `tempo` (o de sessão morta, com `sessao`), em vez de sumir sem rastro; o fim do agente do mesmo id fecha o item. Primeira parte do M2-REFILA-POR-TEMPO: a leitura pela fila (`forge-check fila`) vem em outro item.
