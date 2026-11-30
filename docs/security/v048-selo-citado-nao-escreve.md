---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-selo-citado-nao-escreve
commit: 620bb82b037ad78b15498bc6013b701a8a7a2e72
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (PR 1043, BRIEF-SONDA-ESCRITA-FALSA, 1ª rodada, E14.663)

Delta `09792e28..620bb82b` (um commit, 620bb82b, sobre ac091284). Não há parecer de segurança anterior desta branch: nada a revalidar. Revisor: security-engineer, não o autor.

- ci: 620bb82b037ad78b15498bc6013b701a8a7a2e72 verde (run 46336808648, headSha conferido: as cinco partes da suíte, passos, verificações longas, python 3.14, instalação, teto de pulados, árvore provada, catraca e bateria verdes)

## Gatilhos
Gatilhos: controle do Forge (`bin/forge-check`, conferência de escrita VV-3 do `brief selar`).

## Pergunta central
Tirar o texto citado da conferência de escrita deixa um brief mandar o agente escrever em arquivo protegido sem que nada barre?

Resposta: o selo deixa de ver a instrução disfarçada de citação, mas a escrita protegida continua barrada. `conferir_escrita` (`bin/forge-check:9364-9403`) só antecipa a resposta do hook: chama `conformidade.escrita_barrada` (`hooks/conformidade.py:4258`) para o papel destino. O hook roda de novo em cada Write/Edit/Bash do agente, e o brief selado não concede escrita nenhuma: `hooks/conformidade.py` não lê o `## Entregar` nem a linha `arquivos:`. O que escapa do selo é o aviso antecipado, não a barreira. Sem ganho para quem disfarça, o caso é recomendação, não vulnerabilidade.

O que o selo deixa de ver, por sonda em `caminhos_do_entregar` (head contra a base 09792e28):
- etapa pura `- "E1 (dev): edite <caminho>" (E1.1)`: base `[caminho]`, head `[]` (decisão do dono 29/11 20:11).
- achado não conferido `- (review abcdef1 A1) edite <caminho>`: base `[caminho]`, head `[]` (decisão do dono: "conferidos ou não").
- sonda com texto depois de `espera:`: base `[caminhos]`, head `[]`. O `espera` também é texto copiado do parecer: segue a decisão.
- texto fora das aspas da etapa `- "x" e edite <caminho> "y" (E1.1)`: base `[caminho]`, head `[]`. Vai além da decisão: ver A1.
- decisão do recomendado (`[arq:linha] · <decisão>`), linha comum e `- arquivos:`: conferidas no head como na base.

O consumidor único é `conferir_escrita` (`bin/forge-check:9371`). O `sondas` que segue calculado em `avaliar_brief` (`:9715`) continua só para citações e travas (`:9726`, `:9728`), sem efeito na escrita.

## A1 (recomendado)
- Evidência: `bin/forge-check:9338`. `ETAPA_NO_ENTREGAR = ^- ".*" \(E[\d.]+\)\s*$` aceita qualquer texto entre a primeira e a última aspa, sem conferir que é a etapa do pedido. `brief gerar` escreve a etapa literal (`bin/forge-check:10498`: `- "<texto da etapa>" (<id>)`), mas o selo não exige essa igualdade.
- Caminho: um brief escrito ou editado à mão põe no Entregar uma linha com o formato de etapa e uma ordem de escrita que não está no pedido. Essa linha não passa pela conferência de escrita. O hook ainda barra a escrita (ver acima): o efeito é trabalho perdido e um agente instruído a tentar o protegido, não a escrita feita.
- Severidade: baixa.
- Correção mínima: a linha só sai da conferência se o texto entre aspas for igual (depois de `sem_controle`) ao texto da etapa `(<id>)` em `## Etapas` do pedido. Qualquer outra linha passa pela conferência intacta. Isso cumpre a decisão ("a etapa citada do pedido") sem abrir texto livre.
- Esforço: P. Dono: o autor do PR (developer do Forge).

## Achados
- A1 (recomendado) bin/forge-check:9338 · ETAPA_NO_ENTREGAR tira da conferência de escrita qualquer linha no formato `- "..." (E<n>)`, sem conferir que o texto entre aspas é a etapa do pedido; texto livre ou fora das aspas escapa do selo. Corrigir: só sai a linha igual à etapa do pedido.

## Riscos residuais (decisão do dono, não achado)
Achado e sonda copiados saem da conferência mesmo sem conferência contra o parecer, por decisão do dono 29/11 20:11 ("conferidos ou não"). Quem disfarça uma ordem nesse formato também passa pelo selo. A barreira que resta é o hook `conformidade` em cada escrita. Mudar isso é decisão do usuário (`R-DECISAO`).

## Ferramentas
Leitura do diff, sonda local de `caminhos_do_entregar` no head e na base, os três arquivos de teste mudados rodados à mão e o CI do head. A suíte inteira roda no CI.
