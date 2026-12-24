---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-grava-git-neutro
commit: 741646f9bc1a8b8ed97a12ff4f0628ab5ec37f3c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049-atualizar-grava-git-neutro (PR 1738, E1.3956)

O achado que reprovou a rodada anterior está corrigido: a volta conclui também em projeto que ignora a pasta `.forge`, como na base. O registro leva só os arquivos que a volta restaurou. Fica uma recomendação, sobre um aviso que falta e que também faltava na base.

afrouxamento real: não. O `-f` do `git add` recebe só nomes exatos de arquivos restaurados, a falha do comando continua saindo com erro, e nenhum teste, limiar ou mutante saiu.

## Gatilhos
Gatilhos: execução de comando do git em pasta de projeto, no fluxo de atualização.

## Achados
- A8 (recomendado) bin/forge-voltar-versao:76 · não explorável: o arquivo com `skip-worktree` ou `assume-unchanged` volta no disco e fica fora do registro (reproduzido), mas a mensagem não diz isso e o `git status` não o mostra. Igual na base. Listar esses nomes na mensagem final.

## Sondas

## Detalhe dos achados
**Delta lido:** de 7973c21f7 a 741646f9b: `bin/forge-voltar-versao`, o teste, a spec `-4.json` e o fragmento do changelog.

**Achados anteriores:**
- **A7: fechado.** As duas sondas da rodada anterior foram refeitas no head e na base f0b87856, com o mesmo resultado final nas duas:
  - S1 (`/.forge/` fora do git, atualização que para no meio): a volta sai 0 nas duas vezes, diz que só o plugin voltou, marca o ponto de retorno e não deixa branch sobrando.
  - S2 (pasta ignorada com três arquivos versionados à força): sai 0, com os três arquivos no registro novo.
- **A1, A4 e A5:** seguem fechados. A conferência do código do `git add`, que fechou o A5, continua no lugar.
- **A2, A3 e A6:** cortados por decisão técnica (E1.3948).

**As gravações deixam de executar o que o projeto define?** Nos submódulos registrados, sim, como nas rodadas anteriores; o delta não muda isso. Os filtros e ganchos do próprio projeto continuam valendo na gravação, e o PR não promete o contrário.

**A volta atrás funciona se parar no meio?** Sim nos casos medidos, agora também com a pasta ignorada (S1).

**O que foi medido no registro por nome**, no head e na base:

| Caso | Resultado no head |
|---|---|
| Arquivo local que a volta pula | fica como estava no disco e fora do registro |
| Nome com curinga, com colchetes ou começado por `-` ou `:` | cada um entra pelo nome exato, e nenhum outro entra junto |
| `skip-worktree`, `assume-unchanged` e as duas marcas juntas | a volta conclui e o arquivo fica fora do registro, sem aviso (A8) |
| Atalho no lugar do arquivo | a volta conclui e o atalho fica como estava no registro |
| Submódulo com o nome do arquivo | a volta conclui e o commit do submódulo não muda no registro |
| Pasta trocada por submódulo ou por atalho | o `git add` falha, a volta avisa e sai 1, sem registro parcial; na base ela saía 0 sem registrar esse arquivo |
| Arquivo que a atualização tirou do git e passou a ignorar | volta ao registro com o conteúdo que o git já guardava |

A pasta trocada não vira achado: a atualização não faz essa troca, e a recusa diz a verdade onde a base dava a volta por completa. No último caso da tabela, se a pessoa marcou o arquivo e o mudou só para ela, o git recusa a troca de branch antes de qualquer registro.

A falha do `git add` por trava do índice é a do teste do próprio módulo, verde aqui: a volta avisa e sai com 1.

**A8.** Severidade informativa: nada se perde nem se expõe por causa do delta, e só quem pôs a marca passa por isso. Correção mínima: a mensagem final listar os arquivos restaurados que ficaram fora do registro. Esforço P. Dono: tech-lead.

**Mutantes da spec `-4.json`, conferidos à mão:** as seis trocas atingem as linhas do delta, e em cada uma o teste indicado falha pelo motivo que a guarda descreve. A execução é a do CI, verde.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Provas: leitura do delta; o módulo de teste do diff, 28 testes verdes aqui, no git 2.53.0; sondas em repositório de brinquedo, com a troca do plugin simulada. CI do PR 1738 no head revisado: suíte verde nas 10 partes e mutação verde em todas as specs do diff. A mutação não foi rodada aqui.
