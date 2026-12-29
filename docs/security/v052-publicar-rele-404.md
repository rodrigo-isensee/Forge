---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-publicar-rele-404
commit: d6bd8808097acb6d6d6f844c72377e61cf93e264
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v052, PR 1920 (E900.568)

Gatilhos: controles do Forge (publicação de parecer, `R-REVIEW` e `R-SEGURANCA`)

afrouxamento real: não. Todo status continua dependendo de comentário relido e conferido, e nenhuma recusa foi retirada. O comentário aproveitado passa pela mesma releitura, registro e status do novo. O rótulo é pedido só porque `bin/forge_pareceres.py` é arquivo protegido.

Lido: o diff `38ac85aab..d6bd88080` e, fora dele, quem chama o `publicar` (`bin/forge-check`) e quem lê o que ele grava (`vigentes`, `ler`, `conferir_publicacao` da catraca).

## Achados

## Sondas

## O que não pode afrouxar (seção 3 do desenho)
- **Texto relido diferente: mantido.** `bin/forge_pareceres.py:686` compara o corpo na primeira leitura que responde, sem repetir (M5.3). Vale também para o comentário aproveitado e editado entre a lista e a releitura: recusa, sem status nem registro.
- **Nenhum status nem registro sem comentário relido: mantido.** O `registrar` e o primeiro `gravar_status` vêm depois da releitura e das conferências de corpo e URL (`:685-691`). Com 404 até o teto, nada é gravado além do comentário.
- **Comentário de outra conta ou de outro PR: nunca aproveitado.** `sem_status` (`:647-662`) exige a conta dona, o texto igual e a URL exata deste PR com o id do comentário. Nas sondas, autor nulo ou de nome parecido, PR 71 no lugar do 7, outro repositório, outro host e id trocado levam a um comentário novo.
- **Só o 404 da releitura repete: mantido.** `reler` só é chamado no `publicar`. Os erros 400, 401, 403, 410, 422, 429, 500, 502 e 503 recusam na primeira leitura. O 404 na criação do comentário, na leitura ou na gravação de status recusa na hora.
- **Comentário apagado: recusado na hora.** `conferido` e `de_outra_branch` seguem no `gh`, sem espera. Se o comentário aproveitado some antes da releitura, a publicação espera até o teto e recusa sem status.

## Outros caminhos de abuso
- **Aprovado antigo sem status não vence reprovado.** Com um comentário aprovado órfão no PR e um reprovado publicado no mesmo commit, repetir o aprovado é recusado por `recusar_troca`, que roda antes da busca; a leitura segue no reprovado.
- **A busca não segura o reprovado.** Erro HTTP na lista ou nos statuses e 16 respostas fora da forma: o comentário e o status `failure` saem em todos os casos.
- **Um comentário por status: mantido.** O comentário já apontado por qualquer status do commit, de qualquer contexto ou conta, não é aproveitado. Se o servidor ainda não mostra um status recém-gravado, dois status podem apontar para o mesmo comentário; a leitura recusa por `repetido`, ou seja, falha fechada.
- **Outro commit:** o texto traz o `commit:`, e `bin/forge-check` tira dele o commit em que publica; texto igual implica o mesmo commit.
- **Mudança de comportamento, sem perda de controle:** se a gravação do status cai depois do registro, repetir o comando usa o mesmo comentário, e a linha do registro passa a ter o status dela. Antes, essa linha ficava sem status e a leitura do PR recusava. O texto, o veredito e o commit são os mesmos.
- **Mensagem de erro:** ganha o método e a rota; não traz credencial.

## Provas e ferramentas
- Rodado aqui: `tests/test_publicar_releitura.py` e `tests/test_forge_pareceres.py` (263 testes, OK) e 12 sondas locais com `gh` fictício (OK). Nenhuma sonda usou o GitHub.
- Suíte e mutação: só no CI, verdes no head revisado.
- Não verificado: a publicação contra o servidor real e a duração do atraso, que o PR também declara.
- Riscos aceitos: nenhum.

- ci: d6bd8808097acb6d6d6f844c72377e61cf93e264 verde
