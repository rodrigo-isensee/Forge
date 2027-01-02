---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-brief-sem-comando-sem-bash
commit: f315f8541bbb9095d575ac8e862e4cd66c492c05
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052, PR 2116 (rodada 2, E900.1943; rodada 1, E900.1922)

## Parecer
Aprovado. Na volta a papel sem Bash, a prova mantém o número e o tipo e diz o dono no rótulo, e a conferência da entrega volta a recusar tudo o que a base recusa. Nenhum achado novo.

afrouxamento real: não. Nenhuma recusa da base se perde no head novo. O corpo do PR diz o mesmo: o head anterior afrouxava, este não.

- ci: f315f8541bbb9095d575ac8e862e4cd66c492c05 verde

Pendentes no `gh pr checks 2116` só os dois status que esperam o parecer e o rótulo.

## Rodada 2
Delta lido: `7f313fb20717980d3076fa736a4aac917b4b7f17..f315f8541bbb9095d575ac8e862e4cd66c492c05`, um commit, 4 arquivos.

### A mesma volta, com provas que falham, nas três versões
Volta gerada por cada versão e lida pela `conferir_provas` dela, para `software-architect` e `ux-designer`, dentro e fora do Forge.

| Prova | Base | Head anterior | Head novo |
|---|---|---|---|
| push | recusa | não lida | recusa |
| cmd | recusa | não lida | recusa |
| sha | recusa | não lida | recusa |
| arquivo | recusa | recusa | recusa |
| pr | só informa | não lida | só informa |

- **Outras grafias:** a prova em negrito, a recuada, a de marcador `*`, a de tipo com maiúscula e a de rótulo com mais de um termo também recusam como na base.
- **Forma e verificador:** na volta conferida pelo `forge-check brief`, número, tipo, espera e verificador de cada prova saem iguais aos da base.
- **A mais que a base:** só a prova de arquivo a preencher, que recusa enquanto não for preenchida.
- **Briefs reais:** apliquei a troca a 17.984 briefs (55.076 provas), 410 deles a papel sem Bash. O que a conferência lê (número, tipo, comando e espera) ficou igual em todos, e aplicar a troca duas vezes não muda nada.
- **Outros leitores da prova:** o gerador do arquivo de provas, a medida e as checagens do selo leem o tipo antes da vírgula; o rótulo novo não os afeta.

### Achados anteriores
| Origem | Achado | Situação |
|---|---|---|
| Review A1, segurança A1 (bloqueante) | prova da volta deixa de ser lida | resolvido, pela tabela acima; o teste novo compara a volta com a do papel com Bash |
| Review A2 | selo recusa quando o Ler ou o Relatório cita a prova trocada | resolvido: a recusa por citação aparece no head anterior e some no novo |
| Review A3, segurança A2, QA A2 | prova cortada em ` · ` e sem o `cobre:` | resolvido: a linha sai inteira; o corte ficou só na linha `PQ-N` do gerador |
| Review A4 | o escrito à mão depois do `comece por` some | resolvido: o texto fica |
| QA A1 | o Objetivo copiado era reescrito | resolvido: a troca começa no Ler |
| QA A3 | prova de entrega repetida na volta | recusado com motivo: a base já a repete; sem defeito novo |
| QA A4 | linha do código de saída na volta de brief antigo | recusado com motivo: o Relatório é copiado byte a byte e o selo o exige; só na transição |

### Brief comum
- **Papel sem Bash:** nada do que a base cobrava se perde. A base já retirava dali as provas que não são de arquivo, e a linha que o head põe no lugar não tem número, então a conferência lê o mesmo nas duas versões.
- **Papel com Bash:** comparei 108 gerações pela base e pelo head (os 9 agentes de `agents/`, 6 etapas, dentro e fora do Forge), 20 delas recusadas igual nas duas. Nos papéis com Bash, a única linha que muda é a que pede o rascunho ao tech-lead. A volta ao tech-lead sai igual.

### Observação, sem achado
Em brief gerado quando a linha do `comece por` era mais curta, a volta deixa no Ler a frase solta "siga o que a ferramenta disser". Não pede comando ao papel e não afeta a conferência.

### Provas da rodada 2
- Mutação, lida do registro do CI: os 16 mutantes de `tests/mutantes/v052-brief-sem-comando-sem-bash.json` morreram. Não rodei mutação aqui.
- Na cópia de revisão: `tests.test_brief_gerar_sem_bash`, `tests.test_pq_entrega_do_head` e `tests.test_agentes_copia_por_link`, 45 testes, `OK`.

## Rodada 1 (reprovado, commit 7f313fb20717980d3076fa736a4aac917b4b7f17)

### Achados da rodada 1
- A1 (bloqueante) bin/forge-check:6463 · Na volta a papel sem Bash, as provas `cmd`, `push` e `sha` perdem o `PQ-n (<tipo>)` que a `conferir_provas` lê: a conferência da entrega deixa de conferi-las e de reprovar. Mantenha número e tipo e diga o dono no rótulo, como já se faz com `cmd, do autor`.
- A2 (recomendado) bin/forge-check:6463 · A volta sai reprovada no `forge-check brief` quando o Ler ou o Relatório do anterior cita a `PQ-n` trocada ("citado fora do Pronto quando não existe nele"), e o Relatório não pode ser editado. O conserto do A1 resolve os dois.
- A3 (recomendado) bin/forge-check:12568 · A troca corta a prova em ` · ` sem olhar as crases: `grep -c "a · b" x` sai truncado. Também some tudo que não começa por `espera:`, como `cobre: C-1`. Corte só as ordens ao autor conhecidas.
- A4 (recomendado) bin/forge-check:12574 · A troca do `comece por` apaga a linha inteira do Ler copiado do anterior, com o que alguém escreveu depois do comando (`... e leia docs/z.md`). Case a linha exata do gerador, como a `PROVA_RETIRADA` faz.

### Sondas da rodada 1
- S1 · volta ao software-architect com `PQ-1 (push)` e o remoto em outro commit, lida por `conferir_provas` · espera: reprova, como antes da troca · obtido: a prova não é lida e nada reprova
- S2 · a mesma volta com `PQ-2 (cmd): python3 -m unittest tests.test_x`, que falha · espera: reprova (diverge de 'rc=0') · obtido: a prova não é lida e nada reprova
- S3 · a mesma volta com `PQ-3 (sha)` de um commit fora da branch · espera: reprova (fora da branch) · obtido: a prova não é lida e nada reprova

### Parecer da rodada 1
Reprovado, por um bloqueante. O brief comum, a troca de texto dos portões e o conserto do teste alheio estão certos. Na volta, a prova muda de dono no texto, mas a ferramenta que a conferia deixa de vê-la.

Afrouxamento real na rodada 1: sim, só na volta a papel sem Bash. Três recusas da conferência da entrega somem (S1 a S3), e o corpo do PR diz que nenhuma sai. Com o A1 corrigido, a resposta passa a ser não.

### As perguntas do brief da rodada 1
**1. As trocas casam só com as linhas do gerador?** Com o texto do pedido, sim; com o texto escrito à mão no brief anterior, não.
- **Texto do pedido:** etapa citada, decisão do dono, achado copiado e citação levam prefixo na linha, e nenhuma troca os alcança. Nos 410 briefs reais a papel sem Bash, as trocas caíram só no Ler, no Pronto quando e no Relatório.
- **Texto à mão no anterior:** a troca alcança a prova escrita à mão (A3) e o resto da linha do `comece por` (A4). Nas 284 provas trocadas nesses briefs, nenhuma perdeu a espera, ficou truncada ou perdeu o `cobre:`; por isso os dois são recomendados.
- **O que escapa da troca:** a prova sem tipo (`PQ-5: ...`) e a linha de cópia escrita em outra forma (`- cópia (novo): crie a sua com ...`) continuam pedindo comando ao papel. A prova `(Arquivo)`, com maiúscula, vira de quem conduz.

**2. O selo, a conferência da entrega e a volta seguinte continuam lendo o brief?** Não todos.
- **Conferência da entrega:** não. É o A1. Comparei a mesma volta com a condição nova desligada e ligada: antes, três provas reprovavam; depois, só a de arquivo é lida. No brief comum nada mudou, porque a base já tirava essas provas do papel sem Bash.
- **Selo:** lê, e aceita a forma nova, salvo no caso do A2. A recusa é visível e se contorna renumerando a prova de arquivo; nenhum dos 410 briefs é volta e os que citam prova assim são antigos, daí o recomendado.
- **Volta seguinte:** lê. Gerei a segunda volta a partir da primeira: o aviso não se repete e a numeração segue. As provas da entrega e do mutante aparecem de novo a cada volta.

**Por que o A1 bloqueia sem caso real ainda:** a leitura pela conferência é requisito desta entrega, o defeito está reproduzido, e o gatilho é o próprio caso que a mudança cria. A gravação da entrega ainda exige a branch enviada, e no Forge o CI cobre os testes; a prova de `sha` e a de comando fora do Forge ficam sem quem as leia.

**3. A troca em `SEM_PR_NO_PORTAO` vale para todo papel que a recebe?** Sim. Só os briefs de review e de QA trazem essa linha, e a política do hook só deixa o tech-lead abrir PR. Ao revisor que é tech-lead, o pedido vai a quem abre, que não é ele. Está em commit próprio, de uma linha.

**4. A prova do teste alheio enfraqueceu?** Não. A asserção segue exigindo ao menos duas pastas sumidas e nenhum erro registrado. O objeto novo tem conteúdo fixo e cai na pasta `77`, diferente da `4b` da árvore vazia, então há sempre duas pastas, seja qual for a data do commit.

### Na volta, como pedido na rodada 1
- Os testes de `VoltaSemComando` hoje exigem que nenhuma prova de comando fique como `PQ-n`: mudam junto com o A1.
- Falta um teste que passe a volta gerada pela `conferir_provas` e veja a reprovação de `push`, `cmd` e `sha`.

### Provas da rodada 1
- Mutação, lida do registro do CI do PR: os 10 mutantes de `tests/mutantes/v052-brief-sem-comando-sem-bash.json` morreram. Não rodei mutação aqui.
- Na cópia de revisão: `tests.test_brief_gerar_sem_bash` (15 testes), `tests.test_agentes_copia_por_link` (20) e `tests.test_pq_parecer_checks_espera` (4), todos `OK`.
- CI do commit da rodada 1: verde, menos os dois status que esperam o parecer e o rótulo. Os `skipping` são os jobs só do push na develop e a cobertura informativa.
