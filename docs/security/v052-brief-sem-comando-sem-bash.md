---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-brief-sem-comando-sem-bash
commit: f315f8541bbb9095d575ac8e862e4cd66c492c05
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: v052, E900.1944 (volta do PR 2116)

Aprovado, sem achado aberto. Na volta a papel sem Bash, a prova mantém número e tipo, e a conferência da entrega volta a recusar tudo o que a base recusa.

Gatilhos: caminho protegido da catraca (`bin/forge-check`).

- ci: f315f8541bbb9095d575ac8e862e4cd66c492c05 verde

## Achados

## Sondas

## Rodada 2: o delta
Lido: `7f313fb20717980d3076fa736a4aac917b4b7f17..f315f8541bbb9095d575ac8e862e4cd66c492c05`, um commit, quatro arquivos.

**A1 (bloqueante) fechado.** A prova numerada só ganha o dono no rótulo, `PQ-2 (cmd, de quem conduz a sessão)`, e o resto da linha fica inteiro (`bin/forge-check:12587-12588`). As sondas S1 e S2 da rodada 1 foram refeitas:
- a prova de sha fora da branch volta a reprovar;
- `forge-check entrega --pedido`, com a volta selada, volta a imprimir `prova: PQ-2 (cmd): diverge de 'rc=0' (rc=1)`, como na base.

**A2 (recomendado) fechado.** Na volta, o comando com ` · ` dentro das crases, a condição e o `cobre: C-1` saem inteiros (S3 refeita).

### A mesma volta nas três árvores
Provas que falham, lidas pela `conferir_provas`, para software-architect e ux-designer, dentro e fora do Forge. Base: `a58aeac44e1ec42e23e999532f338f9726ae12a3`.

| Prova | Base | Head anterior | Head novo |
|---|---|---|---|
| cmd | recusa | não lida | recusa |
| push | recusa | não lida | recusa |
| sha | recusa | não lida | recusa |
| pr | só informa | não lida | só informa |
| arquivo | recusa | recusa | recusa |

- O brief anterior da sonda tinha 19 provas, em formas variadas: com e sem `do autor`, negrito, recuo, sem marcador, tipo em maiúscula, espaço no tipo e dono já escrito. Com as duas que o gerador acrescenta, são 21: as 21 têm no head o mesmo resultado da base. O head anterior lia 2 delas.
- O head cobra uma prova a mais, a de arquivo a preencher.
- No modo só leitura o resultado também é igual ao da base.
- O `conferir_pq` dá a mesma saída da base, inclusive em quem verifica cada prova.

### Brief comum
Foram comparados 256 casos (8 papéis, 8 valores de etapa, dentro e fora do Forge, com e sem PR); em 40 deles, de papel sem Bash, a geração é recusada igual nas duas árvores.
- **Papel sem Bash:** a conferência lê as mesmas provas na base e no head, em todos os casos. A prova de comando segue como texto, sem número, e a base já a retirava: nada do que a base cobrava se perde.
- **Papel com Bash:** 168 de 192 são idênticos. Nos outros 24, a única diferença é a frase que pede o rascunho ao tech-lead. A volta ao tech-lead é idêntica à da base.
- O texto do head novo é igual ao do head anterior nos 256.

### Recomendados dos três pareceres
| Origem | Ponto | Estado |
|---|---|---|
| Code review A2 | citação a `PQ-n` trocada recusava a volta | resolvido: a recusa some na sonda |
| Code review A3, segurança A2, QA A2 | corte em ` · ` e perda do `cobre:` | resolvido na volta; no brief comum a troca só alcança a linha que o gerador escreve |
| Code review A4 | o escrito à mão depois do `comece por` sumia | resolvido: fica (`bin/forge-check:12580`, com teste) |
| QA A1 | o Objetivo copiado era reescrito | resolvido: sai byte a byte (`bin/forge-check:6463`, com teste) |
| QA A3 | prova de entrega repetida na volta | recusado: a base já a repete, e a repetição não tira prova |
| QA A4 | linha de código de saída em brief antigo | recusado: o Relatório é copiado byte a byte, e só a transição é atingida |

### Afrouxamento real de controle
**afrouxamento real: não.** Nenhuma recusa da base se perde na volta nem no brief comum, e nenhuma função da conferência mudou. O "sim" da rodada 1 valia para o head anterior. O corpo do PR diz o mesmo.

### Provas da rodada 2
- `tests.test_brief_gerar_sem_bash`: 17 testes, `OK`, na cópia de revisão. O teste novo passa a volta gerada pela `conferir_provas` e pelo `conferir_pq` e a compara com a do papel com Bash, como a rodada 1 pedia.
- Mutação da spec do diff, lida no registro do CI: os 16 mutantes de `tests/mutantes/v052-brief-sem-comando-sem-bash.json` morreram.
- Suíte: verde no CI do commit revisado. Faltam só os status que esperam o parecer e o rótulo.
- Risco aceito: nenhum. Ferramentas: leitura do diff, as sondas acima em repositórios de mentira e o teste do item.

## Rodada 1 (E900.1923), sobre 7f313fb20717980d3076fa736a4aac917b4b7f17
Texto da rodada anterior, que foi `reprovado`. Os dois achados estão fechados acima.

Reprovado por um ponto: na volta a papel sem Bash, a prova trocada por frase deixa de ser lida pela conferência da entrega, que passa a aceitar o que antes recusava. O resto do pedido está cumprido.

### Achados da rodada 1
- **A1, bloqueante**, `bin/forge-check:12579`: na volta a papel sem Bash, a prova (cmd), (push) ou (sha) perde o `PQ-n`, e o `conferir_provas` só lê linha com `PQ-n`: a que reprovava a entrega na base some no head, sem aviso. O requisito é a conferência não aceitar mais do que aceitava.
- **A2, recomendado**, `bin/forge-check:12567`: a prova é cortada em todo ` · `: comando com esse texto dentro sai truncado, e o `cobre: C-n` e as condições fora da `espera:` somem; separe o comando pela crase e mantenha o `cobre:`.

### Sondas da rodada 1
- **S1:** volta ao software-architect com `- PQ-4 (sha): 1111111111111111111111111111111111111111` no brief anterior, lida pelo `conferir_provas`. Esperado: reprova, como na base (`fora da branch`). Obtido: nenhuma linha para essa prova.
- **S2:** volta selada com PQ-2 (cmd) da lista permitida e vermelho, `forge-check entrega --pedido exemplo --branch melhoria/x --etapa codigo`. Esperado: `prova: PQ-2 (cmd): diverge de 'rc=0' (rc=1)`, como na base. Obtido: a linha não aparece.
- **S3:** brief anterior com PQ-5 (cmd) de comando `grep -c 'a · b' src/app.py` e `cobre: C-1`, volta ao software-architect. Esperado: comando inteiro e `cobre: C-1`. Obtido: comando cortado em `grep -c 'a` e sem o `cobre:`.

### Detalhe dos achados da rodada 1
**A1.** Severidade: baixa. Esforço: P. Dono: o autor da branch.
- Evidência: a troca está em `bin/forge-check:12579` e é aplicada à volta em `bin/forge-check:6462-6465`. A conferência lê as provas em `bin/forge-check:13631-13682` e pula a linha sem `PQ-n` e tipo.
- Alcance: só a volta. No brief comum a papel sem Bash, a base já retirava essas provas, e o head passa a dizê-las: ali só melhora.
- Caminho: o autor de uma volta entrega com a prova vermelha, e quem conduz a sessão roda a conferência e não vê a falha. Não há ganho para terceiro de fora.
- O que ainda segura: a gravação exige a ponta da branch no `origin` (`bin/forge-check:13742`), o que cobre o (push) fora do `--so-leitura`; no Forge, o CI do PR é lido na etapa de código. Fora do Forge, o pronto não roda na conferência, e a prova (cmd) da lista permitida era a única execução dela.
- Limite da sonda S2: no cenário, a entrega também era recusada por escopo, nas duas árvores. A prova do achado é a linha que reprovava e sumiu, não o resultado final.
- Correção mínima: manter a linha como prova numerada e dizer de quem ela é no rótulo, por exemplo `- PQ-2 (cmd, de quem conduz a sessão): ...`. O `conferir_pq` e o `provas_do_brief` leem o tipo antes da vírgula e aceitaram essa forma numa conferência local. Com ela, o aviso ao papel continua, e a conferência lê o mesmo que lia. Falta um teste que passe a volta gerada pelo `conferir_provas` e compare com a do papel com Bash.

**A2.** Severidade: informativa. Esforço: P. Dono: o autor da branch. A perda do `cobre:` falha fechada (o critério sai não entregue), mas a prova chega incompleta a quem vai rodá-la.

### Respostas às perguntas da rodada 1
1. **Alguma prova some?** No texto, não: cada uma fica escrita como de quem conduz a sessão, com as perdas do A2. Na conferência, sim, na volta (A1).
2. **O brief de quem tem Bash muda?** Só numa frase. Foram comparados 128 briefs comuns (8 papéis, 8 valores de etapa, dentro e fora do Forge). Dos 96 de papel com Bash, 72 são idênticos. Nos 24 de review e QA sem PR, a única diferença é pedir o rascunho ao tech-lead, e não ao autor (`bin/forge-check:12393`, commit próprio, declarado no PR). Nenhuma prova ou ordem muda. Na volta ao tech-lead, as provas saíram iguais.
3. **A prova do teste alheio enfraqueceu?** Não. Em `tests/test_agentes_copia_por_link.py:220`, o objeto de conteúdo fixo cai na pasta `77`, nunca na `4b` da árvore vazia, e garante as duas pastas que a asserção já exigia. As asserções (`None`, ao menos 2 pastas, nenhum erro) não mudaram, nem o código que o teste prova. No caso comum há agora 3 pastas para um mínimo de 2, folga sem efeito prático.

### Afrouxamento na rodada 1
Resposta de então: sim. Nenhuma recusa saía do código, mas a conferência da entrega deixava de receber provas que lia e reprovava (A1). Com a correção proposta, passaria a não.

### Provas da rodada 1
- Base das comparações: `a58aeac44e1ec42e23e999532f338f9726ae12a3`, em repositórios de mentira.
- `tests.test_brief_gerar_sem_bash` e `tests.test_agentes_copia_por_link`: 35 testes, `OK`, na cópia de revisão.
- Mutação da spec do diff, lida no registro do CI do PR: os 10 mutantes de então morreram. Nenhum deles cobria a leitura das provas pela conferência.
- Suíte: verde no CI do commit revisado. Faltavam só os status que esperam o parecer e o rótulo.
- Nenhum risco aceito. Ferramentas: leitura do diff, as sondas acima e os testes tocados. Suíte e mutação só no CI.
