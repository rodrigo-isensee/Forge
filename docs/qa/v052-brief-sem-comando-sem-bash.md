---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-brief-sem-comando-sem-bash
commit: f315f8541bbb9095d575ac8e862e4cd66c492c05
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 3
data: 2027-01-02
---
# QA: v052, brief a papel sem Bash sem ordem de comando (PR 2116, E900.1945, volta)

Delta `7f313fb20717980d3076fa736a4aac917b4b7f17..f315f8541bbb9095d575ac8e862e4cd66c492c05`, base `a58aeac44e1ec42e23e999532f338f9726ae12a3`. Aprovado, com três bugs baixos abertos, cada um vira cartão (`R-QA`).

- ci: f315f8541bbb9095d575ac8e862e4cd66c492c05 verde

Lido em `gh pr checks 2116`: tudo concluído e verde (há jobs pulados por serem de push na develop e a cobertura informativa); pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

**Correção da rodada 1:** o "Afrouxamento real: não" que este papel deu no head `7f313fb20` estava errado. A volta a papel sem Bash tirava o `PQ-n (<tipo>)` das provas `cmd`, `push` e `sha`, e a conferência da entrega deixava de lê-las. O QA não comparou a conferência entre as árvores; o review e a segurança provaram o defeito (A1 deles), e esta rodada o reproduz e confirma o conserto.

## Achados

- A3 (recomendado) bin/forge-check:6461 · na volta a papel sem Bash a prova de entrega do brief anterior é copiada e a nova entra abaixo, e sai repetida; a base já repete igual. Recusado nesta volta: não é desta mudança
- A4 (recomendado) bin/forge-check:6466 · volta de brief gerado antes do conserto mantém no Relatório a linha Código de saída: com a forma de comando. Recusado nesta volta: o Relatório é exigido byte a byte; só na transição
- A5 (recomendado) bin/forge-check:12580 · comece por em redação antiga do gerador é tratado como texto à mão e a volta a papel sem Bash deixa o item solto "- siga o que a ferramenta disser"; no head anterior a linha saía inteira; cosmético

## Sondas

- S5 · volta a software-architect e ux-designer, uma prova de cada tipo que falha, lida por conferir_provas · espera: recusa tudo o que a base recusa · obtido: base e head recusam push, cmd e sha; o head anterior só arquivo
- S6 · anterior com Ler e Relatório citando PQ-2 e Objetivo com Código de saída:, volta pelo head e brief selar · espera: as recusas da base · obtido: iguais às da base; o head anterior recusa também citação e Objetivo
- S7 · volta ao tech-lead pela base e pelo head, no Forge e fora dele · espera: texto e conferência iguais · obtido: iguais, com shas normalizados
- S8 · brief comum a papel sem Bash, com e sem PR, no Forge e fora dele · espera: as linhas PQ e a conferência da base · obtido: iguais
- S9 · troca do head aplicada do Ler em diante aos briefs reais do registro local · espera: nenhuma prova numerada some · obtido: 17972 briefs, 55076 provas, nenhuma some

## Rodada 2: resultado

### Bloqueantes anteriores

Este papel não tinha bloqueante. O A1 do review e o A1 da segurança (o mesmo defeito) estão **resolvidos**: S5, `test_a_conferencia_cobra_do_papel_sem_bash_o_que_cobra_do_papel_com_bash` (falha no head anterior, passa neste) e os mutantes SC-M11 a SC-M14.

### Recomendados dos três pareceres

| Parecer e achado | Situação | Prova ou motivo |
|---|---|---|
| review A2, volta recusada quando Ler ou Relatório cita a `PQ-n` trocada | resolvido | S6 |
| review A3, segurança A2, QA A2: corte em ` · ` dentro das crases e perda do `cobre:` | resolvido | a prova numerada sai inteira; `grep -c 'a · b'` e `cobre:` ficam na volta gerada |
| review A4: a troca do `comece por` apaga o escrito à mão | resolvido | `test_o_escrito_a_mao_no_comece_por_e_o_objetivo_ficam`, SC-M16; ver o A5 novo |
| QA A1: a volta reescreve o Objetivo | resolvido | S6, o mesmo teste, SC-M15 |
| QA A3: prova de entrega repetida | recusado | a base já repete: com a prova no anterior, a volta da base sai com PQ-3 e PQ-4 de entrega, no Forge e fora dele |
| QA A4: `Código de saída:` no Relatório de brief antigo | recusado | o Relatório é copiado byte a byte; só em brief anterior ao conserto; nenhum defeito novo |

### Conferência da mesma volta, por papel e por tipo de prova

Pedido de mentira, uma prova de cada tipo que falha, `conferir_provas` de cada árvore. Os resultados no Forge e fora dele são iguais.

| Papel | Tipo | Base | Head anterior | Este head |
|---|---|---|---|---|
| software-architect, ux-designer | push | recusa | não lida | recusa |
| software-architect, ux-designer | cmd (inclusive `do autor`) | recusa | não lida | recusa |
| software-architect, ux-designer | sha (inclusive em negrito e recuada) | recusa | não lida | recusa |
| software-architect, ux-designer | pr | só informa | não lida | só informa |
| software-architect, ux-designer | arquivo | recusa | recusa | recusa |
| tech-lead (com Bash) | os cinco | igual | igual à base | igual à base |

No papel sem Bash, o head recusa tudo o que a base recusa e, a mais, a prova de arquivo a preencher que ele acrescenta (`<caminho>` não existe, até ser preenchida). O `conferir_pq` reprova a mesma linha na base e no head.

**Brief comum a papel sem Bash:** a prova de comando segue como texto, sem número, e a base já a retirava. As linhas `PQ-` e o resultado do `conferir_pq` são iguais aos da base (S8), e o texto é igual ao do head anterior: nada do que a base cobrava se perde.

**Brief de quem tem Bash:** as três chamadas de `sem_ordem_de_comando` dependem de `destino_sem_bash`; a volta ao tech-lead sai igual à da base (S7). O brief comum com Bash não é tocado pelo delta; a frase do tech-lead é a da rodada 1.

### Vermelho antes do verde

`bin/forge-testes --vermelho 7f313fb20717980d3076fa736a4aac917b4b7f17 --modulos test_brief_gerar_sem_bash`, na cópia de revisão:

```
VoltaSemComando.test_a_conferencia_cobra_do_papel_sem_bash_o_que_cobra_do_papel_com_bash · H=ok · B=falha · prova (asserção)
VoltaSemComando.test_o_escrito_a_mao_no_comece_por_e_o_objetivo_ficam · H=ok · B=falha · prova (asserção)
VoltaSemComando.test_volta_a_papel_sem_bash_fora_do_forge_diz_de_quem_sao_os_logs · H=ok · B=falha · prova (asserção)
VoltaSemComando.test_volta_a_papel_sem_bash_no_forge · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=13; prova (asserção)=4
```

### Mutantes

Nada de mutação nesta máquina. No registro do job `mutação (specs do diff)` do CI, SC-M1 a SC-M16 saem `morreu`. `bin/forge-mutante --cobertura --base a58aeac44e1ec42e23e999532f338f9726ae12a3`: as três condições mudadas cobertas. Nas linhas da tabela de trocas mudadas pelo delta sem mutante próprio (a remoção do `comece por` sozinho e a de `PENDENTE_DO_CI`), os testes afirmam o efeito (`forge-check proximo` e `não espere o CI` ausentes), conferido por leitura.

### Afrouxamento real

**afrouxamento real: não.** Em relação à base, nenhuma recusa some: a conferência da entrega lê as mesmas provas numeradas e recusa as mesmas (S5), `do autor` continua no rótulo e mantém o verificador, e o brief a quem tem Bash não muda. O que o head anterior afrouxava está consertado.

Acessibilidade e permissões de tela: não se aplicam (só texto de brief).

**Não verificado:** suíte completa local (fica com o CI); brief com código fora do repositório (`--codigo-em`) e `--citar` a papel sem Bash; `brief selar` com aprovação completa (a fixture da sonda para num `Cobre:` posto por ela, igual na base e no head).

## Rodada 1 (head 7f313fb20717980d3076fa736a4aac917b4b7f17, E900.1924)

Mantida como registro; a situação atual de cada item está na rodada 2.

Base `a58aeac44e1ec42e23e999532f338f9726ae12a3`, head `7f313fb20717980d3076fa736a4aac917b4b7f17`. Quatro bugs baixos abertos.

CI lido no head `7f313fb20717980d3076fa736a4aac917b4b7f17`: tudo concluído e verde; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

### Achados da rodada 1

- A1 (recomendado) bin/forge-check:6463 · volta a papel sem Bash reescreve também o Objetivo copiado: linha dele que abre com Código de saída: some e o selo recusa por bloco Objetivo difere; na base selava. Falha fechada, contorno: recopiar a linha à mão
- A2 (recomendado) bin/forge-check:12567 · prova de comando com ` · ` dentro das crases é cortada nesse ponto: o comando some do brief e quem conduz recebe um comando partido; só em prova escrita à mão
- A3 (recomendado) bin/forge-check:6462 · na volta a papel sem Bash a prova de entrega do brief anterior é copiada e a nova entra abaixo: sai repetida no Forge; fora dele sai uma sem --desde e outra com --desde
- A4 (recomendado) bin/forge-check:5674 · volta de brief gerado antes do conserto mantém no Relatório a linha Código de saída: com a forma de comando, porque o Relatório é copiado byte a byte; só na transição

### Sondas da rodada 1

- S1 · Objetivo do brief anterior sem Bash com linha que abre com Código de saída: · espera: volta sela · obtido: base sela; head recusa com bloco Objetivo difere do anterior
- S2 · prova cmd escrita à mão com grep -c 'a · b' a papel sem Bash · espera: comando inteiro · obtido: o comando termina em grep -c 'a
- S3 · anterior sem Bash gerado pela base, volta pelo head · espera: sela sem ordem de comando · obtido: sela; resta a linha Código de saída: no Relatório
- S4 · anterior sem Bash, volta com destino a papel com Bash · espera: recusa ou brief coerente · obtido: selo recusa, a etapa coberta é de outro papel

### Critério → teste → resultado

| Critério (brief da etapa) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: só muda o brief de papel sem Bash | pedido de mentira, 12 papéis, 8 etapas e a volta, base e head, no modo Forge e no modo projeto | papel com Bash | passou |
| CA-2: no brief sem Bash não sobra ordem de comando | mesma geração, leitura dos briefs e `tests/test_brief_gerar_sem_bash.py` | comum e volta | passou na cadeia gerada pelo head; ver A4 |
| CA-3: volta do papel sem Bash, preenchida, sela | `brief selar` nos dois papéis, nos dois modos | selo | passou; borda em A1 |
| CA-4: o teste do item falha sem o conserto | `forge-testes --vermelho` só no módulo dele | n/a | passou |
| CA-5: a prova do teste alheio não enfraqueceu | defeito posto de propósito em cópia de rascunho | pasta que some | passou |

Acessibilidade e permissões de tela: não se aplicam (só texto de brief).

### Cenários e resultado real

**Base contra head, por papel** (pedido de mentira em pasta vazia; caminhos e shas normalizados).

| Papel | Comum (sem etapa e código) | Volta |
|---|---|---|
| software-architect, ux-designer (sem Bash) | muda | muda |
| agile-coach, conferente, devops-engineer, jarvis, node-backend, python-backend, qa-engineer, react-frontend, security-engineer, tech-lead (com Bash) | igual | igual |

- Etapas `review`, `seguranca`, `qa`, `pr` e as duas de merge a papel sem Bash seguem recusadas, como na base.
- Nos briefs sem Bash do head saem o começo pelo `proximo`, a criação da cópia, o `pgrep`, a gravação dos logs e o modo de gravar o código de saída; cada prova de comando vira prova de quem conduz a sessão, com o comando e a espera.
- A volta ganha o aviso de papel sem Bash, uma vez só, e uma prova de arquivo a preencher.
- Selo: comum e volta de software-architect e ux-designer selam no head, no Forge e fora dele. O comum do conferente não sela em base nem em head porque a fixture manda escrever código e o papel não escreve.
- A troca de texto "peça ao tech-lead o PR em rascunho" não é exercida pela geração acima; os testes existentes a conferem pela constante, no CI.

**Vermelho antes do verde** (`bin/forge-testes --vermelho a58aeac44e1ec42e23e999532f338f9726ae12a3 --modulos test_brief_gerar_sem_bash`, rc=0):

```
vermelho: base=a58aeac44e1e head=7f313fb20717 módulos=test_brief_gerar_sem_bash (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v052-brief-sem-comando-sem-bash.md
contagem: não prova (passa na base)=10; prova (asserção)=5
```

Provam: `test_nao_manda_rodar_comando_e_diz_de_quem_e_a_prova`, `test_no_forge_a_prova_do_ci_fica_sem_a_ordem_ao_autor`, `test_o_aviso_e_a_prova_de_arquivo_do_anterior_nao_se_repetem`, `test_volta_a_papel_sem_bash_fora_do_forge_diz_de_quem_sao_os_logs` e `test_volta_a_papel_sem_bash_no_forge`. No head, o módulo roda 15 testes, OK.

**Mutantes** (do registro do CI, job de mutação do head; nada rodado aqui com a ferramenta de mutação): os 10 declarados saem `morreu`, nas guardas de `bin/forge-check` das linhas 6462 (duas), 6463, 12568 (duas), 12579 (duas), 12771 e 12782 (duas). `bin/forge-mutante --cobertura --base a58aeac44e1ec42e23e999532f338f9726ae12a3`: rc=0, as três condições mudadas (6462, 12568, 12782) cobertas.

**Teste alheio** (`tests/test_agentes_copia_por_link.py`): o objeto acrescentado tem conteúdo fixo e cai na pasta `77`, diferente da `4b` da árvore vazia, e as asserções não mudaram. Com o defeito posto de propósito em `tem_link` numa cópia de rascunho (a pasta que some deixa de ser tolerada), o teste do head falha, como o da base.

**Afrouxamento real (rodada 1, corrigido acima): não.** O diff só muda o texto de brief e não tira recusa nem conferência; o brief a papel com Bash sai igual. Na volta a papel sem Bash as provas de comando deixam de ser `PQ-n` do papel, que não tinha como cumpri-las, e ficam atribuídas a quem conduz; `corrigir_derivados` acha a linha `forge-check entrega` pelo texto, então segue recalculando os shas dela (lido no código).

**Não verificado:** suíte completa local (fica com o CI); brief com código fora do repositório (`--codigo-em`) e `--citar` a papel sem Bash.
