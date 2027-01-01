---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-modelo-sem-teste-repetido
commit: 783408570d5ae7f4e7539537e4c7cdb9e3436766
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, PR 2021 (E900.1168, revalidação da E900.1231)

## Parecer
Aprovado, sem achado aberto. O recomendado A3 fechou, e o modelo só pula a suíte quando o PR mesclado tem uma rodada só no head e nunca trocou de base; na dúvida, ela roda.

afrouxamento real: não. O delta só acrescenta exigência: antes valiam várias rodadas verdes no mesmo head, agora só uma; e o PR que já trocou de base sempre roda a suíte. Nenhum conteúdo chega à branch sem a suíte verde sobre a mesma árvore, e o check `ci` segue exigido. O que se perde é a segunda execução na junção, que pegaria falha de fora do conteúdo; o changelog diz isso.

### Delta lido
`ec6c6e3f96d9836177f7bb30d8296eeb34381069..783408570d5ae7f4e7539537e4c7cdb9e3436766`: dois commits, seis arquivos (modelo de CI, guia, changelog, teste e as duas specs de mutação).

### Os pontos do brief
**1. O A3 fechou?** Sim. O teste novo põe a rodada na base `develop-2` com a junção em `develop`: a suíte roda. A spec ganhou o mutante que tira só a comparação por linha inteira, e a mutação do CI está verde.

**2. A condição está certa?** Sim.
- **Rodada única:** a consulta exige exatamente uma rodada de PR deste workflow no head, concluída, verde e na primeira tentativa. Nenhuma, duas verdes, vermelha junto da verde ou reexecutada: a suíte roda.
- **Base nunca trocada:** a consulta lê os eventos do PR e recusa os dois de troca, a pedida e a automática. Lista vazia, página cheia (100, que pode estar cortada) ou API sem resposta: a suíte roda. PR mesclado tem ao menos o evento da junção, então a lista vazia é mesmo dúvida.
- **Permissão:** continua só de leitura; o comentário da permissão de PR agora cita os eventos.

**3. O guia diz a condição completa?** Sim: PR do próprio repositório, para aquela branch, sem troca de base, uma só rodada no head, verde e na primeira tentativa, e a árvore igual. Guia e changelog também avisam que a condição sugerida para publicar vale em push só de documento.

### O que foi conferido
- **Testes:** `tests.test_modelo_sem_teste_repetido` (18) e `tests.test_modelo_ci` (35), verdes, um por vez.
- **API de verdade, só leitura:** os eventos de um PR já mesclado deste repositório vêm em lista, no formato que o filtro espera, com a junção entre eles.
- **Conflito com a `develop`:** `git merge-tree` com `8a868fa30`, sem conflito.
- **CI do head:** suíte, mutação das duas specs, instalação e catraca verdes.
- **Não verificado:** um PR real com troca de base (nenhum entre os 100 últimos daqui; os nomes dos dois eventos na API não foram vistos num caso real) e o fluxo inteiro num repositório com o modelo.

- ci: 783408570d5ae7f4e7539537e4c7cdb9e3436766 verde
