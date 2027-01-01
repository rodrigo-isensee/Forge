---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-copia-conteudo-no-servidor
commit: 965a55f5ff61505ee18e144aa5fa786fc5edc6a1
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: v052, conteúdo no servidor não segura a cópia (PR 2049, E900.1463)

Três rodadas neste arquivo. A que vale é a terceira, a partir de "Segunda revalidação"; as outras ficam como registro.

## Primeira rodada, head e2026ff39c552832f6c89010bba2007e804fc929 (reprovado)

Lido: o diff inteiro contra a `develop` (`38a4e64fbbc09d3d2c5e852a84ab80b6f26a167b`), 9 arquivos, o `so_no_reflog` do `bin/forge-fechar` e quem chama a conferência no `bin/forge-copia`.

### Achados da primeira rodada
- A1 (bloqueante) bin/forge-copia:1720 · no ensaio, a busca nova renova a data de objetos dentro da cópia, e o ensaio não pode gravar nela: test_enxerto_que_esconde_commit_nao_enviado_segura falha (parte 2/10 vermelha). Com -c fetch.unpackLimit=1 no trazer(), passa
- A2 (bloqueante) bin/forge-copia:1904 · a catraca está vermelha por R-QA: `rede or lido` sem mutante por operando; o que existe não conta, porque tira a condição inteira. Declarar um mutante com `False or lido` e outro com `rede or False`
- A3 (recomendado) tests/test_copia_conteudo_no_servidor.py:38 · o retrato() do módulo novo tira a data da comparação e por isso não viu o A1; com a correção do A1 ele é desnecessário: apagar
- A4 (recomendado) bin/forge-copia:1904 · reflog que cita commit ausente: o so_no_reflog segura, aqui a cópia sai, porque o aviso do rev-list é descartado. Nada recuperável se perde, mas é o ponto em que o critério é menos estrito; segurar também ou dizer no texto

### Sondas da primeira rodada
- S1 · tests.test_forge_copia_gerados.HistoricoTrocado no head, 3 vezes · espera: OK · obtido: FAIL nas 3, com a data de 4 objetos mudada em duas cópias depois do varrer --seco; no código da base, 6 testes OK
- S2 · a mesma classe e o módulo novo sem o retrato() próprio, com fetch.unpackLimit=1, numa cópia temporária · espera: OK · obtido: 22 testes, OK
- S3 · forge-mutante --cobertura e tests/catraca.py contra a base, com os dois mutantes do A2 numa cópia temporária · espera: nada sem mutante · obtido: nenhuma linha `sem mutante`, catraca rc=0
- S4 · limpar --seco com o parecer já no servidor e um commit ausente citado no reflog · espera: fica, como no so_no_reflog · obtido: sairia

### O que a primeira rodada concluiu
Reprovado por A1 e A2. O critério de então comparava só o conteúdo final de cada arquivo, contra o servidor inteiro, e aceitava o commit local que devolvia um arquivo a uma versão que o servidor já teve. A segurança mostrou que isso solta uma reversão só local; esta revisão tinha visto o caso e o aceitou, o que foi um erro.

## Primeira revalidação, head e2da4c37cc0e1e4529e512fc139e945a72ce6232 (reprovado)

Lido: o delta `e2026ff39c552832f6c89010bba2007e804fc929..e2da4c37cc0e1e4529e512fc139e945a72ce6232` (6 arquivos), a regra nova inteira, quem a chama e, de novo, o `so_no_reflog`.

### Achados da primeira revalidação
- A5 (bloqueante) tests/test_forge_copia.py:751 · o cenário novo cria repositório bare sem remoto_sem_manutencao: test_todo_repositorio_bare_recebe_a_configuracao_no_remoto falha e deixa vermelhas a parte 6/10 e a bateria. Importar a função de ambiente_git e chamar remoto_sem_manutencao(nu) depois do clone
- A6 (recomendado) bin/forge-copia:1784 · o histórico do servidor é relido a cada conta, até 3 vezes por cópia que sai, e a limpeza ao fechar a sessão é cortada em 300 s: cópia presa no começo da lista gasta o tempo das seguintes. Guardar a lista de commits do servidor por rodada
- A7 (recomendado) bin/forge-copia:1779 · em clone raso o histórico local vem cortado, e a mudança repetida não é vista: a reversão refeita só na cópia sai, e no clone inteiro fica. O forge-copia não cria clone raso; segurar quando `git rev-parse --is-shallow-repository` der true

### Sondas da primeira revalidação
- S5 · o teste do A5 no head, numa cópia temporária · espera: OK · obtido: FAIL em test_forge_copia.py:749, o mesmo do CI; com o import e a chamada, ele e o teste da worktree passam
- S6 · a.md no servidor v1, v2, v1, v2 e uma branch viva parada no v1; na cópia, volta ao v1; limpar em clone inteiro e em clone raso · espera: fica nos dois · obtido: fica no inteiro, apagada no raso

### O que a primeira revalidação concluiu
Reprovado só pelo A5, uma falha de teste. A1 a A4 fechados: a busca guarda o pacote inteiro, há um mutante por operando, o `retrato()` próprio saiu e o clone com commit ausente no reflog fica.

No clone inteiro, não achei caso em que se perca uma mudança que o servidor não tenha. Cada sonda rodou o ensaio e o `limpar` de verdade em repositório fictício:

| Caso | Resultado |
|---|---|
| desfazer de uma vez dois commits enviados | fica |
| desfazer de novo o que já foi desfeito e refeito no servidor | fica no clone inteiro; saía no raso (A7) |
| reaplicar o que o servidor desfez | fica |
| junção só local, comum e com `-s ours` | fica |
| branch extra só local; nota do `git notes` só local | fica |
| nome de arquivo com dois-pontos, asterisco e quebra de linha | sai se foi levado, fica se não foi |
| reversão local igual à que outra branch viva já fez | sai |
| dois commits locais, cada um inteiro numa branch diferente | sai |

Os dois últimos seguem a regra escrita no PR: a mudança, com o mesmo antes e depois, está no servidor. O que some é o fato de ela ter sido feita também nesta branch.

Tempo, medido com 11.626 commits, 99 refs e carga 16 em 4 processadores: 4,4 a 5,7 s por conta, só para a cópia com commit local. O ensaio faz uma conta por cópia, e a limpeza de verdade, três por cópia que sai. Ao fechar a sessão, o corte de 300 s cobre umas 20 cópias por vez, sempre na mesma ordem. É o motivo do A6. São contas a partir da medida de uma cópia; a limpeza geral não foi rodada.

## Segunda revalidação, head 965a55f5ff61505ee18e144aa5fa786fc5edc6a1

Lido: o delta `e2da4c37cc0e1e4529e512fc139e945a72ce6232..965a55f5ff61505ee18e144aa5fa786fc5edc6a1`, 1 commit e 5 arquivos, a `mesmo_conteudo` inteira, a `sombra` e, de novo, o critério do `bin/forge-fechar`.

## Achados
- A6 (recomendado) bin/forge-copia:1787 · segue aberto, fora deste PR por escolha do autor e já registrado nas ideias do quadro: o histórico do servidor é relido a cada conta, e a limpeza ao fechar a sessão, cortada em 300 s, pode não chegar às cópias do fim da lista. Não segura o merge

## Sondas
- S7 · a S6 de novo, no ensaio e nos três modos, em clone inteiro e em clone raso de profundidade 1, 2 e 3 · espera: fica em todos · obtido: fica em todos, por commit fora da origem
- S8 · worktree com o parecer já levado por cherry-pick, com o repositório principal tornado raso · espera: fica · obtido: fica, no ensaio e nos três modos; com o principal inteiro, o teste do módulo mostra que ela sai

## Parecer
**Aprovado.** O A5 e o A7 estão fechados, e o conserto não trouxe defeito novo. Resta o A6, recomendado, que não segura o merge.

afrouxamento real: sim. Comparado à `develop`, passa a sair a cópia limpa cujo commit local está inteiro num commit do servidor; perdem-se a mensagem, o autor e a data dele e o nome de branch ou tag local. É a decisão do dono de 30/12, item 5. O rótulo já está no PR. O delta desta rodada só aperta.

- ci: 965a55f5ff61505ee18e144aa5fa786fc5edc6a1 verde

### Os achados da rodada anterior
| Achado | Situação |
|---|---|
| A5 | fechado: o cenário chama `remoto_sem_manutencao(nu)` depois do clone; `tests.test_ambiente_git` passa aqui, e a parte 6/10 está verde |
| A6 | aberto, recomendado: registrado para depois |
| A7 | fechado: com commit local fora do servidor, o clone raso fica |

### A conferência de clone raso
- **Só solta com resposta certa.** O git tem de sair com 0 e dizer exatamente `false`. Raso, erro ou resposta estranha seguram, e há um mutante para o raso e outro para o erro.
- **Vale também na leitura protegida.** Antes de apagar, a cópia é lida por uma pasta de git à parte, que recebe o arquivo `shallow` da cópia ou, na worktree, o do principal. A resposta é a mesma nos dois lugares (S7 e S8).
- **Não prende à toa.** Ela vem depois de "não há commit fora do servidor": o clone raso com tudo enviado continua saindo, e há teste para isso.
- O texto do topo do arquivo, o da função, o fragmento e o corpo do PR dizem o mesmo que o código.

### Comparação com o `so_no_reflog`
O critério em Python é mais estrito em todos os pontos em que os dois diferem; não achei ponto em que seja menos.

| Ponto | `forge-fechar` | `forge-copia` |
|---|---|---|
| o que se compara | o arquivo depois da mudança | o arquivo antes e depois |
| onde tem de estar | espalhado por quaisquer commits do servidor | inteiro num commit só |
| mudança repetida no histórico local | sai | fica |
| commit vazio | sai | fica |
| commit que só uma tag local `arquivo/*` guarda | não conta | conta |
| clone raso com commit fora do servidor | não confere | fica (novo nesta rodada) |
| commit ausente citado no reflog | fica | fica no clone; na worktree não se aplica |

Fora do `so_no_reflog`, a conferência vizinha dele, `git_ilegivel`, segura o reflog com linha estragada, e o `forge-copia` não. Já era assim antes deste PR, está registrado à parte e não conta contra ele.

### Os testes mudados
- `test_worktree_com_commit_fora_da_origem_fica` ganhou só a configuração do remoto. O que ele exige é igual.
- Os dois testes de clone raso conferem primeiro que o clone é mesmo raso, então não passam por engano.
- A leitura que falha ganhou o caso da pergunta nova, na mesma tabela das outras.

### Testes e CI
- CI do head concluído e verde: as 10 partes, a instalação, a catraca e as 5 specs de mutação. Falta só o que espera este parecer.
- Mutação: vale o CI no mesmo head.
- Aqui rodei os 4 testes que o delta toca, `tests.test_ambiente_git` (39 testes) e as sondas, tudo OK e em repositório fictício. Nenhuma cópia de verdade foi apagada nem ensaiada.
