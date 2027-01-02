---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-volta-so-do-autor
commit: 0b9ccca97c78b4e25a7897db23084a06fb7ca87a
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2027-01-02
---
# QA: v052, a volta só entrega ao autor o que o papel dele grava (PR 2119)

- ci: 0b9ccca97c78b4e25a7897db23084a06fb7ca87a verde

## Achados
- A3 (recomendado) bin/forge-check:10967 · recomendação trazida por --incluir cujo texto cita entre crases um arquivo que o papel não grava reprova o forge-check brief mesmo decidida (escrita: barrada): a isenção do texto não lê a marca de incluído. A base recusa igual; sem --incluir, o brief passa

## Rodada 2 (volta 1, E900.1986): revalidação de cf88470b4 a 0b9ccca97

### Achados da rodada 1
| Achado | Situação | Prova (mesma volta na base, no head anterior e no head novo; código de saída do `forge-check brief`) |
|---|---|---|
| A1, recomendado incluído e barrado saía sem a marca de incluído | resolvido | só a linha dele pendente, ou toda linha de preenchimento apagada: base 1, anterior 0, novo 1; texto trocado também volta a ser recusado |
| A2, recomendado barrado saía sem pedir decisão | resolvido | só a linha dele pendente: base 1, anterior 0, novo 1 |

São os mesmos dois defeitos que o code review do head anterior deu como bloqueantes. O A3 de lá (a conferência de escrita mais dura que o hook numa cópia da fábrica) ficou fora de propósito e não bloqueia.

### Achado novo (A3 acima)
- A lista à parte põe o recomendado incluído com a marca de incluído, e a conferência de escrita só isenta o texto das linhas com a marca comum. O caminho entre crases do texto vira arquivo a gravar.
- Prova: incluída, com crases, decidida e com DECISÃO TÉCNICA: base 1, anterior 0, novo 1, com a linha `escrita: barrada "docs/qa/p.md"`. O anterior só passava porque perdia a marca (o A1). Sem crases: base 0, anterior 0, novo 0.
- Também é anterior a esta mudança para achado no próprio arquivo do autor: incluída em `src/app.txt` que cita `docs/qa/p.md` entre crases reprova nas três versões.
- Por que não bloqueia: falha fechada, não afrouxa nada e a base recusa igual. Contorno: não usar `--incluir` nesse achado; ele segue como recomendado comum, que passa depois de decidido.
- Alcance sobre o critério: "decidido o recomendado de outro papel, o brief passa, e o caminho entre crases não vira arquivo a gravar" vale para o recomendado comum, não para o incluído com caminho entre crases.

### Critério → teste → resultado
| Critério (E900.1986) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CB-1 bloqueantes anteriores resolvidos | CT-07 | linha de preenchimento apagada, texto trocado | passou |
| CB-2 o head novo recusa tudo o que a base recusa | CT-07 | bloqueante, recomendado, incluído; com e sem terminal | passou: 0 leituras mais frouxas em 416 |
| CB-3 decidido o recomendado, o brief passa na conferência | CT-08 | caminho protegido entre crases | passou no recomendado comum; falha no incluído, igual à base (A3) |
| CB-4 bloqueante de outro papel, volta sem outro papel e provas numeradas iguais ao anterior | CT-09 | texto gerado | passou |
| CB-5 o último commit não muda o diff do PR | CT-10 | diff contra a develop | passou |

### Cenários e resultado real
Sonda refeita nesta instância, em pasta própria, com as três árvores por `git archive`: base 79c8c25be, anterior cf88470b4 e novo 0b9ccca97. Só pedidos e briefs de mentira; a linha de selo do brief anterior é gravada pelo auxiliar dos testes. O `forge-check brief selar` não foi rodado: "passa" aqui é a conferência `forge-check brief` com saída 0.

- **CT-07:** 52 voltas (tech-lead, com terminal, e software-architect, sem), 8 variantes de cada uma, 416 leituras. Aprovadas: base 194, anterior 314, novo 194. O anterior aprovava 120 leituras que a base recusa; o novo, nenhuma, e não recusa nenhuma que a base aprova. Achados barrados: parecer de QA, postura de segurança e gancho do git.
- **CT-08:** recomendado comum decidido, com e sem crases: 0 nas três versões. Incluído decidido com DECISÃO TÉCNICA: 0 sem crases; 1 com crases na base e no novo.
- **CT-09:** bloqueante de outro papel (12 voltas) e volta sem achado de outro papel: texto gerado igual ao do head anterior, normalizados os shas. Linhas `PQ-n` iguais nas 52.
- **CT-10:** o diff `79c8c25be...66dbbb257` e o `79c8c25be..0b9ccca97` são idênticos byte a byte (4 arquivos, `cmp`).

### Vermelho antes do verde
```text
vermelho: base=cf88470b4e94 head=0b9ccca97c78 módulos=test_brief_volta_do_autor (restrito por --modulos)
test_incluida_barrada_segue_cobrada_sem_a_linha_de_preenchimento · H=ok · B=falha · prova (asserção)
test_recomendado_barrado_sai_do_autor · H=ok · B=falha · prova (asserção)
test_recomendado_barrado_sem_decisao_reprova_o_brief · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=10; prova (asserção)=3
```
Saída 0. Os 13 passam no head; os 10 que passam no anterior guardam o que a volta 1 não mudou. O delta de produção é `bin/forge-check`, só em `gerar_volta`.

### Mutação
Lida do registro do CI (job 165036856409, `base=79c8c25be`, sobre o merge de 79c8c25be com 0b9ccca97), sem rodar nesta máquina: os 16 mutantes de `tests/mutantes/v052-volta-so-do-autor.json` morreram. `bin/forge-mutante --cobertura --base 79c8c25bef0a7b18b4617dded14855b3558da82c`, saída 0: as 10 linhas de guarda mudadas saem `coberta`.

### Afrouxamento real
Não. Contra a develop, o diff de `bin/forge-check` só toca o gerador da volta e a função nova que pergunta ao hook; nenhuma conferência nem hook muda, e nas 416 leituras o head novo não aprova nada que a base recusa. As duas diferenças da rodada 1 (A1 e A2) sumiram.

### CI
`gh pr checks 2119` no head: suíte (10 partes), mutação, instalação, verificações longas e `bateria (pareceres)` verdes. Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`. A suíte completa não foi rodada nesta máquina.

### Não verificado
O comando de selar; volta real de um pedido em andamento; repositório com o manifesto da fábrica e o papel ux-designer nesta rodada (entraram na rodada 1).

## Rodada 1 (E900.1957), head cf88470b4

CI da rodada 1: verde em cf88470b4e947948310383856ead4c37660165f5. Parecer: aprovado, com 2 recomendados.

### Achados da rodada 1, como saíram
- A1 (recomendado) bin/forge-check:6445 · recomendado incluído e barrado sai sem a marca de incluído: sem a DECISÃO TÉCNICA no Histórico, o brief sela no head (apagada a linha PREENCHER); a base recusa. Cobrar a decisão também na lista à parte
- A2 (recomendado) bin/forge-check:6459 · recomendado barrado sai sem a marca de entra ou corta: o brief como saiu sela no head; a base recusa até a decisão. O corpo do PR declara; decidir se a lista à parte deve pedir a decisão

### Afrouxamento real (rodada 1)
Não. Nenhuma função de conferência nem hook muda, nada entra no trabalho do autor sem conferência, e bloqueante tirado, sonda tirada e prova que falha são recusados como na base. Há duas diferenças no selo, só com recomendado que o papel não grava (A1 e A2): ele sela sem a decisão que a base cobra. O corpo do PR declara apenas a de A2.

### Plano
| Critério (E900.1957) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 nenhum achado some | CT-01 | autor, outro papel, arquivo inexistente ou genérico | passou |
| CA-2 a volta preenchida sela | CT-02 | brief com lista à parte | passou |
| CA-3 bloqueante ou sonda tirados são recusados | CT-03 | do autor, de outro papel, sem arquivo | passou, igual à base |
| CA-4 prova vazia ou que falha é recusada | CT-04 | crase vazia, envio, arquivo, sha | passou, igual à base |
| CA-5 o papel grava o que fica e não grava o que sai | CT-05 | todos os papéis do plugin | passou |
| CA-6 os testes novos provam a mudança | CT-06 | vermelho na base, mutação no diff | passou |

### Cenários e resultado real
Pedidos de mentira em repositório temporário, em pasta só desta etapa. Base bc1dc22b04b2 (cópia por `git archive`) e head cf88470b4e94.

- **CT-01, CT-02 e CT-03:** tech-lead (com terminal), ux-designer e software-architect (sem terminal), em projeto; tech-lead e ux-designer também em repositório com o manifesto do Forge. Dois pareceres (review e qa), 11 achados, 1 sonda. Entre eles, arquivo `n/a:0`, `-:0` e `PR:1`, caminho entre crases no texto e o separador ` · ` dentro do texto.
  - Nos 5 casos: 11 achados na base e 11 no head, com o mesmo texto e posição; provas `PQ-n` iguais.
  - No head, 5 achados vão à lista à parte (parecer de QA, postura de segurança, gancho do git, pedido). Os de arquivo inexistente ou genérico ficam com o autor.
  - Selo: rc 0 na base e no head. Sem um bloqueante (do autor, de outro papel, do gancho ou sem arquivo) ou sem a sonda: rc 1 nos dois, com as mesmas linhas.
  - `entrega --pedido`, com e sem `--so-leitura`: mesmo rc e mesmas linhas de escopo, prova e resultado na base e no head.
  - Achado sem `<arquivo>:<linha>`: a leitura do parecer recusa a linha na base e no head (não há descarte em silêncio).
- **CT-04:** prova com crase vazia não sela, na base e no head. Depois do selo, com commit sem envio e o arquivo da prova apagado, a entrega reprova igual nos dois: envio (PQ-3), arquivo (PQ-4) e sha (PQ-5). Brief alterado depois do selo não vale nos dois.
- **CT-05:** a resposta de `por_que_nao_grava` foi varrida nos arquivos versionados e nos caminhos da política, para os 12 agentes. 4004 motivos distintos, nenhum vira alvo de escrita no Entregar nem traz o separador ` · `. Sobre 2911 achados dos pareceres do repositório, os que sairiam do trabalho do tech-lead (105) são recusa do próprio hook (gancho do git, arquivos em vigor, pareceres de outro papel).
- **CT-06:** abaixo.

### Vermelho antes do verde (rodada 1)
```text
vermelho: base=bc1dc22b04b2 head=cf88470b4e94 módulos=test_brief_volta_do_autor (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v052-volta-so-do-autor.md
mantidos no HEAD: tests/mutantes/v052-volta-so-do-autor.json, tests/test_brief_volta_do_autor.py
contagem: não prova (passa na base)=4; prova (API ausente)=2; prova (asserção)=5
```
Os 11 passam no head. Os 4 que passam na base guardam o comportamento que não muda.

### Mutação (rodada 1)
Lida do registro do CI do PR (job 165011581386, `base=bc1dc22b04b20ece3b6363209b10e99805f423ad`), sem rodar nesta máquina: os 14 mutantes de `tests/mutantes/v052-volta-so-do-autor.json` morreram. `bin/forge-mutante --cobertura --base bc1dc22b04b20ece3b6363209b10e99805f423ad`: as 10 linhas de guarda mudadas saem `coberta`.

### CI (rodada 1)
`gh pr checks 2119` no head: suíte (10 partes), mutação, instalação e verificações longas verdes. Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`. A suíte não foi rodada nesta máquina.

### Não verificado (rodada 1)
Volta real de um pedido em andamento; papel de stack node-react e python como destino nos cenários de selo (entraram só na varredura do CT-05).
