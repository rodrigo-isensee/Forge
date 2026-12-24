---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-grava-git-neutro
commit: 741646f9bc1a8b8ed97a12ff4f0628ab5ec37f3c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049, a volta de versão em projeto que ignora a pasta `.forge` (PR 1738, E1.3955)

Delta lido: de 7973c21f7ab5dbb733df2e8e2a25b70412b47e58 a 741646f9bc1a8b8ed97a12ff4f0628ab5ec37f3c. O resto do PR foi lido nas rodadas anteriores.

- ci: 741646f9bc1a8b8ed97a12ff4f0628ab5ec37f3c verde

## Achados
- A9 (recomendado) bin/forge-voltar-versao:77 · reproduzido: com checkout esparso ligado depois da atualização e um arquivo restaurado fora dele, o git add por nome sai 1 e a volta não conclui; na base ela dizia ter concluído sem registrar esse arquivo. Passar `--sparse` ao git add resolve.

## Parecer
Aprovado, com uma recomendação que não bloqueia. O conjunto do PR segue bom.

afrouxamento real: não. O `-f` recebe só nomes exatos de arquivos que a volta restaurou, a falha do `git add` continua saindo com erro, e nenhum teste, limiar ou mutante saiu.

**Por que o A9 não bloqueia:** o arquivo que já estava fora do checkout esparso quando a atualização rodou não entra no ponto de retorno, e aí a volta conclui (medido). O caso só aparece se a pessoa restringe o checkout entre a atualização e a volta. Nada se perde, a mensagem diz a verdade e o ponto de retorno continua disponível. Com `--sparse`, a mesma sonda concluiu e registrou os dois arquivos.

## Estado dos achados anteriores
- **A7 (segurança): fechado.** O registro é por nome, com `-f`, e o `git add` não é chamado sem arquivo restaurado. Os testes cobrem os dois casos que reprovaram.
- **A5: segue fechado.** Com a trava do índice só no `git add`, a volta avisa, sai com 1, não marca o ponto de retorno e deixa os arquivos restaurados na branch nova, como a mensagem diz.
- **A2, A3 e A6: cortados** por decisão técnica (E1.3948).

## Perguntas do pedido de revisão
- **Quem chama `restaurar_arquivos` foi atualizado?** Sim. Há um só chamador, `bin/forge-voltar-versao:73`, e nenhum teste chama a função direto.
- **O registro deixa entrar algo que a volta não restaurou?** Não. O nome só entra na lista depois da cópia, o arquivo local que ela pula fica fora, e o nome vale ao pé da letra. Nomes com espaço, acento, aspas, quebra de linha ou começados por `-` e `:` entraram só com o próprio arquivo.
- **Com `skip-worktree`, a mensagem final diz a verdade?** Sim, mas não conta tudo. Se só esse arquivo difere, ela diz que os arquivos já estão como antes, e no disco estão. Se há outros, ela anuncia o registro novo sem dizer que esse ficou fora. É o A8 do parecer de segurança, igual na base; concordo com ele e não o repito aqui.
- **O texto dos comandos diz que os submódulos ficam como estão?** Em parte, como antes: o `forge-upgrade` avisa no fim; o `forge voltar-versao` não diz (A6, cortado). O corpo do PR e o fragmento do changelog dizem.
- **Há afrouxamento real?** Não, pelo motivo acima.

## O que foi conferido
- CI do commit revisado, lido com `gh pr checks 1738`: suíte verde nas 10 partes, os 10 jobs de mutação das specs do diff verdes, instalação e catraca verdes. Pendente só o job que espera o parecer.
- Teste do diff rodado aqui: `tests.test_atualizar_grava_git_neutro`, 28 testes, verdes, no git 2.53.0.
- Mutantes de `tests/mutantes/v049-atualizar-grava-git-neutro-4.json`, conferidos à mão: as seis trocas atingem as linhas do delta, e o teste indicado cai em cada uma pelo motivo que a guarda descreve. Não rodaram aqui: a execução é a do CI, verde.
- Sondas em repositório de brinquedo, com a troca do plugin simulada: `skip-worktree` sozinho e com outro arquivo, `assume-unchanged`, checkout esparso, nomes difíceis e trava do índice.
- Tamanho: 146 linhas em `bin/`, como o PR declara, dentro do teto.
- Segurança: parecer próprio do `security-engineer`.
