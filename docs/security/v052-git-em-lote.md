---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-git-em-lote
commit: 67d392f7b8b1c2e6e296624886767a500b71fac5
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v052, leitura dos conferidos em lote (E900.26, PR 1736)

## Gatilhos
Gatilhos: arquivo protegido do controle (`bin/forge-check`)

## Achados

- A1 (recomendado) bin/forge-check:3123 · não explorável: sha de tag anotada no registro deixou de equivaler ao commit dela (reproduzido). Só o jarvis escreve o registro, e os portões de merge não usam esta leitura. Correção: resolver o sha até o commit ou recusar o que não é commit

## Sondas

## Parecer
Aprovado, sem bloqueante.

afrouxamento real: não. Nenhuma guarda sai nem fica mais larga para o sha de commit, a forma que o registro usa. A diferença do A1 não dá a ninguém resultado que já não pudesse obter antes, e na entrega conferida ela só recusa a mais.

**Falha do git ou saída cortada segue fechada?** Sim. O `trabalho_da_branch` descarta a saída quando o código não é zero (`bin/forge-check:3270`) e devolve vazio quando a ref não resolve. Com vazio, a entrega não conta como da branch, e o parecer é tratado como fora da ref, o mesmo resultado de antes. Forcei quatro códigos de falha com uma saída que trazia todos os shas citados: nenhuma virou ok. Teste na branch: `test_ref_ausente_ou_rev_list_que_falha_nao_da_o_parecer_por_dentro_da_ref` e `test_entrega_conferida_e_da_branch_so_na_ref_e_fora_da_base`.

**Algum parecer não conferido passa a contar como conferido?** Não. A lista de conferidos sai da mesma leitura do registro, que não mudou; o PR só troca a pergunta "está na ref?". O sha que o git não lê segue como erro.

**Comparação das duas versões** (Base-sha e head) em repositórios de brinquedo: 144 casos sorteados, com merges, sha ausente, sha que não é commit, ref ausente e base que não resolve. Nenhuma diferença; 46 casos com parecer fora da ref e 42 com entrega da branch.

**Alcance do A1:** as duas funções mudadas só servem à geração e à conferência do brief de volta. O `forge-check pr`, a `entrega` e a catraca conferem o parecer por outra leitura, que o PR não toca. Severidade: baixa. Esforço: P. Dono: o autor do PR, ou cartão do tech-lead.

**Testes rodados aqui:** `tests.test_forge_check_git_em_lote` e `tests.test_conferida_por_branch`, 23 testes, OK. Suíte e mutação lidas do CI.

- ci: 67d392f7b8b1c2e6e296624886767a500b71fac5 verde

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código, testes do diff e comparação local; sem ferramenta faltando.
