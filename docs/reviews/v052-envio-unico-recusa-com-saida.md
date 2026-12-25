---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-envio-unico-recusa-com-saida
commit: 032fa9acd517cf80630c77f10d580a2ae9482ddd
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, PR 1772 (E900.216, parecer da E900.266)

## Achados
- A1 (recomendado) bin/forge-enviar-pareceres:31 · Com `CHERRY_PICK_HEAD` e `sequencer` juntos, o `--quit` sugerido tira as duas marcas (reproduzido), mas o texto não diz que os commits que faltam não entram; só o do `sequencer` sozinho diz. Sugestão: acrescentar esse aviso.

## Parecer
Aprovado, com uma recomendação de texto. Cada marca leva a um comando que tira a operação do caminho sem apagar a resolução, e a condição de recusa é a mesma da develop.

afrouxamento real: não. Comparado com a develop, a lista `EM_CURSO`, a leitura dos caminhos e o teste de existência são os mesmos; só muda o texto da recusa. Nenhum teste saiu, e o de cada marca ficou mais exigente: compara o texto inteiro.

### As perguntas do brief
**1. Cada marca leva à saída certa?** Sim. Em repositório descartável, com git 2.53.0, a função do head leu operações paradas de verdade e o comando sugerido rodou de outra pasta:
- **Cherry-pick (um e vários commits) e revert:** `--quit` sai 0, tira as marcas e a resolução fica no arquivo.
- **Sequência sozinha, vinda de um revert:** `cherry-pick --quit` também a tira.
- **Merge:** `merge --continue` sai 0, com a resolução gravada.
- **Rebase, nos dois modos, e `git am`:** `--continue` grava a resolução. Onde o commit seguinte também conflitou, ele parou de novo, e a segunda volta terminou.
- **Rebase com `edit`:** duas voltas de `--continue` o terminam.
- **Merge dentro de `rebase --rebase-merges`:** a primeira marca é a do merge; depois dele, a recusa mostra a do rebase, e a junção fica com os dois pais. O corpo do PR dava esse caso como não verificado.

**2. A condição de recusa é a mesma da develop?** Sim, por leitura do diff. `achadas` passou de lista a dicionário, com a mesma origem e o mesmo filtro, e a recusa segue em `if achadas`. O `applying` só escolhe o texto, depois de decidida a recusa.

**3. O código é simples?** Sim. É uma tabela de textos por marca e um desvio só, o do `applying`. O caminho sai absoluto e com aspas. São 22 linhas novas no comando.

**4. O corpo do PR confere com o diff?** Sim. O que muda, a métrica (6 para 0, provada marca a marca no teste) e os limites batem. A pasta de rebase vazia, em que o `--continue` não resolve, está declarada como fora deste PR.

### Mutação
A spec tem 9 mutantes, e nenhum é declarado equivalente. O check da spec está verde no commit revisado. O passo do CI repassa o código de saída do `forge-mutante`, que só é 0 quando todos morrem. O registro mutante por mutante não foi lido aqui, e a mutação não foi rodada de novo.

### Provas
- `python3 -m unittest tests.test_pareceres_envio_unico` na cópia de revisão: 34 testes, `OK`.
- Checks do commit revisado: concluídos e verdes, fora o que espera parecer. Os pulados são os jobs só do push na develop e a cobertura informativa.

- ci: 032fa9acd517cf80630c77f10d580a2ae9482ddd verde
