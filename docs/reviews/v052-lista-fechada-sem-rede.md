---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-lista-fechada-sem-rede
commit: f3b8d10b7b3830acd5bf007c4abb6c25c3669ad4
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, PR 2005 (E900.1086, revalidação da E900.1141)

## Parecer
Aprovado, com uma recomendação. Delta lido: `d2350b975199a1312290c6982973e8fbddd3d847..f3b8d10b7b3830acd5bf007c4abb6c25c3669ad4` (volta 1). O que veio antes foi aprovado no parecer do commit `bf7572a4b19e1a5b1047c272a3129f6bce7d1ac0` e não foi relido.

No código de produção mudou só o texto da recusa da `lista_fechada`. A condição que recusa e a leitura isolada do git são as mesmas. O resto do delta é o fragmento do changelog, três testes novos e dois mutantes que guardam o texto.

afrouxamento real: não. Nenhuma condição mudou, nenhum teste existente mudou nem saiu, e a conferência recusa nos mesmos casos do commit aprovado antes. A mensagem não ensina a pular o controle: as saídas que ela dá fazem o servidor certo responder.

## Achados

- A1 (recomendado) bin/forge_pareceres.py:604 · `origin` em http:// que responde no terminal (rc=0) é recusado, e o ramo "Se ele responder" culpa GIT_*, insteadOf e core.sshCommand; o motivo real, só https, ssh e arquivo valem, está só no ramo "Se ele falhar". Citar o protocolo também no segundo ramo

### Manter a recusa e explicar a causa cabe no desenho?
Sim.
- A leitura ignora de propósito a config global e as variáveis `GIT_*`, para que o ambiente não desvie o `origin` lido. Aceitá-las aqui reabriria essa decisão; explicar a causa resolve o achado bloqueante do QA sem tocar no controle.
- O texto confere com o código. `git_lido` tira as variáveis `GIT_*`, troca a config global por vazia e fixa o programa do ssh. Da config global ele repassa a credencial, então a saída "https com a credencial na config global" é coerente com a leitura.
- A mensagem é fixa: não mostra endereço nem saída do git.
- Ficou longa, mas separa os dois casos (o comando falha, o comando responde) e cada um termina numa ação.

### O achado A1
Sonda num repositório descartável, com um servidor http local: `git ls-remote origin refs/heads/develop` sai com 0 e devolve o commit; a `lista_fechada` recusa com a mensagem nova. Quem a segue procura uma causa que não tem. Não bloqueia: a recusa em si está certa e declarada no PR, os protocolos aceitos aparecem no texto e o caso é menos comum que os do QA.

### Os três testes novos provam a mensagem?
Sim. Com o código do commit aprovado antes, os três falham por asserção; com o do head, passam.
- **Atalho na config global e programa de ssh do usuário:** primeiro provam que o git do terminal responde, depois que a conferência recusa e diz a causa e a saída. Em seguida aplicam a saída (endereço completo, ou host no `~/.ssh/config`) e a lista é lida.
- **O programa de ssh do usuário não roda na conferência:** o registro de chamadas tem só a do terminal.
- **Chave que a sessão não vê:** confere que o ssh padrão foi chamado, que o texto cita o sandbox e que diz a saída.

Limite, já declarado no PR: o ssh é falso, e o https com credencial não foi rodado.

### Conflito com a develop
Nenhum. A junção com `3d13a07b73f4eca0f5899fcd822eb060df64d066` sai limpa, e o `git patch-id --stable` é o mesmo antes e depois (`fdfdae4dbb567f9ed1f168b79c59485c840e4ff2`). A suíte da árvore junta não foi rodada aqui.

### Provas
- `python3 -m unittest tests.test_lista_fechada_sem_rede` no commit revisado: 10 testes, `OK`.
- `bin/forge-testes --vermelho d2350b975199a1312290c6982973e8fbddd3d847 --modulos test_lista_fechada_sem_rede`: `não prova (passa na base)=7; prova (asserção)=3`. Os três que provam são os novos.
- A suíte e a mutação não foram rodadas aqui: valem as do CI do commit revisado, com as duas specs do diff verdes.

- ci: f3b8d10b7b3830acd5bf007c4abb6c25c3669ad4 verde
