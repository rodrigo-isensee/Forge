---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-volta-so-do-autor
commit: 0b9ccca97c78b4e25a7897db23084a06fb7ca87a
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052, PR 2119 (E900.1955, E900.1984)

## Achados
- A4 (recomendado) bin/forge-check:6446 · Recomendação incluída de outro papel com caminho entre crases no texto: mesmo com a DECISÃO TÉCNICA, o selo recusa por `escrita: barrada`. A develop recusa igual. O teste tira as crases e não diz por quê: isente o texto conferido ou registre o limite.

## Sondas
- S3 · a S1 da rodada anterior, em docs/qa/p.md e .githooks/pre-push, para tech-lead e software-architect · espera: reprovado por falta de preencher, como na develop · obtido: reprovado com a mesma linha
- S4 · a S2 da rodada anterior, com a linha PREENCHER apagada, para tech-lead e software-architect · espera: recomendação A2 sem DECISÃO TÉCNICA, reprovado · obtido: reprovado com a mesma linha
- S5 · recomendado de outro papel com `docs/qa/p.md` no texto, decidido na própria linha · espera: aprovado, sem escrita barrada · obtido: aprovado, rc=0
- S6 · recomendação incluída com `docs/qa/p.md` no texto e a DECISÃO TÉCNICA no Histórico, para o tech-lead · espera: aprovado · obtido: escrita barrada, rc=1, igual na develop

## Parecer
Aprovado. Os dois bloqueantes estão resolvidos, e nas voltas que gerei o head novo recusa tudo o que a `develop` recusa. Delta lido: `cf88470b4e947948310383856ead4c37660165f5..0b9ccca97c78b4e25a7897db23084a06fb7ca87a`.

afrouxamento real: não. A conferência não muda neste PR, e o gerador voltou a escrever as duas marcas que ela lê. Nas 360 leituras abaixo, nenhuma recusa da `develop` some. O rótulo que a catraca pede vem de o `bin/forge-check` ser arquivo protegido.

- ci: 0b9ccca97c78b4e25a7897db23084a06fb7ca87a verde

Pendentes no `gh pr checks 2119` só os dois status que esperam o parecer e o rótulo.

### Achados da rodada anterior
- A1, bloqueante: resolvido. A linha do recomendado de outro papel leva `PREENCHER: quem grava corrige ou corta`, e o brief reprova até alguém decidir (S3). Motivo e decisão ficam num trecho só, e o caminho entre crases do achado não vira arquivo a gravar (S5).
- A2, bloqueante: resolvido. A recomendação incluída mantém a marca `(incluído ...)`, com o motivo na linha de baixo. Sem a DECISÃO TÉCNICA, ou com o texto trocado, o brief reprova (S4).
- A3, recomendado: fora deste PR de propósito, anotado na lista local. Não bloqueia.

### A mesma volta nas três versões
Foram 12 voltas, 10 variantes de cada e 3 papéis: tech-lead, software-architect (sem terminal) e qa-engineer. Cada árvore gerou e leu os próprios briefs, em repositório descartável. As variantes: sem decisão, decidida, linhas de preenchimento apagadas, texto trocado, achado retirado e marca trocada, com e sem a DECISÃO TÉCNICA.

| Versão | Aprovados em 360 | Leituras que a `develop` reprova e a versão aprova |
|---|---|---|
| `develop` (79c8c25be) | 221 | referência |
| head anterior (cf88470b4) | 265 | 44 |
| este head | 221 | nenhuma; as linhas de recusa também são iguais |

A comparação também mostra que este head não recusa nada que a `develop` aprova.

Um limite que já existia e continua igual: quem apaga por inteiro a linha do recomendado, e não só decide nela, tem o brief aprovado nas três versões. A cobrança do recomendado comum é a marca `PREENCHER`, e ela sai junto com a linha.

### O que tinha de ficar igual ao head anterior
- Bloqueante de outro papel, com e sem sonda: texto gerado igual.
- Volta só com achado que o papel grava, também o incluído: texto gerado igual ao do head anterior e ao da `develop`.
- Provas `PQ-n`: iguais nas três versões, em todas as voltas.

### Por que o A4 não bloqueia
A recusa é a mesma da `develop`, e erra para o lado seguro: o brief não sela. Há saída: não incluir a recomendação e decidi-la na lista à parte. Ele importa porque o PR passou a levar essa recomendação à lista de outro papel, onde ela não é ordem de gravar. A causa é que a `sem_texto_de_achado` só reconhece a marca do achado comum, não a da inclusão.

### O último commit
O `0b9ccca97` só traz a `develop`. O diff do PR contra a base é o mesmo no `66dbbb257` e nele: mesmo `git patch-id`, 4 arquivos, 381 linhas a mais e 6 a menos.

### Provas
- Mutação, lida do registro do CI: os 16 mutantes de `tests/mutantes/v052-volta-so-do-autor.json` morreram, incluídos os dois novos, os das marcas do A1 e do A2. Não rodei mutação aqui.
- Na cópia de revisão: `tests.test_brief_volta_do_autor` e `tests.test_brief_gerar_sem_bash`, 30 testes, `OK`.
- O corpo do PR diz o que o head anterior deixava passar e como ficou.

## Rodada anterior (E900.1955)
Commit `cf88470b4e947948310383856ead4c37660165f5`, 2027-01-02, reprovado. Texto mantido como estava; só os títulos mudaram de nível e a linha do CI virou texto corrido.

### Achados da primeira rodada
- A1 (bloqueante) bin/forge-check:6431 · O recomendado de arquivo de outro papel vai à lista à parte sem a marca `PREENCHER`. O mesmo brief que a develop reprova até alguém decidir sai aprovado aqui. Ponha a marca de decisão na linha do recomendado não incluído.
- A2 (bloqueante) bin/forge-check:6444 · A recomendação incluída e barrada perde a marca `(incluído ...)`. Sem ela, a `conferir_volta` deixa de cobrar a DECISÃO TÉCNICA e de comparar o texto com o do parecer: a develop reprova, aqui aprova. Mantenha a marca e a cobrança.
- A3 (recomendado) bin/forge-check:6316 · Numa cópia do Forge, a `escrita_barrada` barra `templates/projeto/.githooks/`, `.claude/` e `.forge/config.json`, que o hook deixa o tech-lead gravar. O achado sai do autor com "não corrija aqui" e "só o usuário altera", o que ali não vale.

### Sondas da primeira rodada
- S1 · volta com A1 bloqueante em src/app.txt e A2 recomendado em docs/qa/p.md, só a parte do autor decidida, lida por `forge-check brief` · espera: reprovado por falta de preencher, como na develop · obtido: resultado aprovado, rc=0
- S2 · volta com `--incluir` de A2 recomendado em docs/qa/p.md, sem DECISÃO TÉCNICA no Histórico e sem a linha PREENCHER dela · espera: recomendação A2 sem DECISÃO TÉCNICA, reprovado, como na develop · obtido: volta ok, resultado aprovado, rc=0

### Parecer da primeira rodada
Reprovado, por dois bloqueantes. Tirar do autor o que o papel dele não grava está certo, e nenhum achado some do texto. O que some é a cobrança: duas recusas do selo que a `develop` faz deixam de acontecer quando o arquivo é de outro papel.

afrouxamento real: sim. O corpo do PR diz não, porque nenhuma função de conferência muda. Mas a conferência lê as marcas que o gerador escreve, e o gerador deixou de escrever duas delas. Com A1 e A2 corrigidos, a resposta passa a ser não.

O CI do `cf88470b4` estava verde; pendentes no `gh pr checks 2119` só os dois status que esperam o parecer e o rótulo.

### As perguntas do brief, na primeira rodada

#### Algum achado pode sumir sem ninguém decidir?
Do texto do brief, não. Da decisão, sim, no recomendado.

| Achado de outro papel | No brief | Quem cobra depois |
|---|---|---|
| Bloqueante | escrito na lista à parte | a `conferir_volta` exige a marca dele, e a revalidação o reprova de novo |
| Recomendado | escrito na lista à parte | ninguém: a marca `PREENCHER` era a única cobrança da ferramenta |
| Recomendado incluído | escrito na lista à parte, sem a marca da inclusão | a linha `PREENCHER` da DECISÃO TÉCNICA; apagada, nada mais cobra |

**Por que bloqueia:** é defeito de comportamento provado, com a mesma entrada nas duas versões (S1 e S2), num arquivo de controle. Pesa mais no recomendado de segurança, que a `R-REVIEW` manda corrigir antes do merge: o brief diz ao autor para não corrigir, e o selo passa sem que alguém o tenha levado a quem grava.

**Cuidado no conserto do A1:** a `sem_texto_de_achado` só isenta o texto do achado seguido de um único trecho depois do último ` · `. Com motivo e decisão em dois trechos, o caminho entre crases no texto do achado voltaria a ser lido como arquivo a gravar, e o selo recusaria por engano. Junte motivo e decisão no mesmo trecho.

**Cuidado no conserto do A2:** a `conferir_volta` compara tudo o que vem depois da marca `(incluído ...)` com o texto do parecer. O motivo na mesma linha faria a comparação falhar.

Testes que faltam: a volta com recomendado barrado lida pelo `forge-check brief`, que deve reprovar; e a da recomendação incluída e barrada sem DECISÃO TÉCNICA, que também deve. O `test_recomendado_barrado_sai_do_autor` hoje exige que a lista não traga a marca e muda junto.

#### A pergunta usa a mesma regra do hook?
Sim, sem lista própria: a função nova chama a `escrita_barrada`, a mesma da `conferir_escrita`. Erro ao ler o hook ou a política não faz o achado sumir: ele vai à lista à parte com o motivo; o recomendado, também aí, sem a marca do A1.

A `escrita_barrada` é mais dura que a decisão do hook numa cópia do Forge (A3). A diferença já existia e está fora do diff; o que muda é o efeito. Nos pareceres das três pastas, 2.911 achados, a regra tira do tech-lead 105, e 15 deles são em `templates/projeto/`, todos recomendados. Por isso não bloqueia.

#### Convive com a volta a papel sem terminal, do PR 2116?
Sim. Gerei a mesma volta pela `develop` e por este head, para o tech-lead e o software-architect. Só mudam as linhas dos achados de outro papel. Número, tipo, dono e espera das provas saem iguais nas duas versões.

### Provas da primeira rodada
- Mutação, lida do registro do CI do PR: os 14 mutantes de `tests/mutantes/v052-volta-so-do-autor.json` morreram. Não rodei mutação aqui.
- Na cópia de revisão: `tests.test_brief_volta_do_autor` e `tests.test_brief_gerar_sem_bash`, 28 testes, `OK`.
- S1 e S2 rodaram em repositório descartável, com a árvore da `develop` em bc1dc22b0 e a deste head.
- Caminho entre crases no texto do bloqueante barrado não gera recusa falsa de escrita no selo.
