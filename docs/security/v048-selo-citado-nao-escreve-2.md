---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-selo-citado-nao-escreve-2
commit: 4fc58df3480d93601872273cb0d4f054665ca006
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 (PR 1054, selo isenta só a cópia fiel, 1ª rodada, E14.744)

Delta `cb885d9a..4fc58df3`, um commit. É a 1ª rodada desta branch e não há parecer anterior a revalidar. Esta rodada reabre o PR 1043 e corrige o A1 da segurança E14.663 (`ETAPA_NO_ENTREGAR` isentava a linha pelo formato). Revisor: security-engineer, que não é o autor.

- ci: 4fc58df3480d93601872273cb0d4f054665ca006 verde

Run CI 46427076671, headSha conferido: as cinco partes da suíte, passos, verificações longas, pareceres, python 3.14, instalação, teto de pulados e árvore provada estão verdes. O run Catraca 46427076759 está vermelho só por R-CONTRIB: faltam as seções "Projeto de origem" e "Como medir" no texto do PR. Também falta o rótulo `afrouxa-regra`, que o dono põe depois dos pareceres. Nenhum dos dois toca o código revisado. Quem corrige o texto do PR é o autor.

## Gatilhos
Gatilhos: controle do Forge (`bin/forge-check`, conferência de escrita VV-3 do `brief selar`).

## Pergunta central
Uma ordem de escrita forjada ainda consegue selar?

Não, salvo a cópia fiel de uma etapa do pedido. `linhas_citadas` (`bin/forge-check:9338-9341`) monta o conjunto exato `{LINHA_DO_GITHOOKS} ∪ {- "<sem_controle(texto da etapa)>" (<id da mesma etapa>)}`. `caminhos_do_entregar` (`:9348`) só tira da conferência a linha que, sem o `\n`, é igual a um item desse conjunto. A comparação é de igualdade de string, sem regex nem prefixo. O `ETAPA_NO_ENTREGAR` por formato do PR 1043 não existe no head. O conjunto só é unido aos `sondas` dentro de `conferir_brief` (`:9424`), e o único consumidor é `conferir_escrita` (`:9426`). Os tuplos de `sondas_conferidas` (achado e sonda relidos do parecer na volta) seguem como antes e não colidem com as strings.

Provas:
- As sondas S1 a S3 do review do PR 1043 e a das aspas gulosas do QA viraram testes. São os casos de `TextoCitadoNaoEscreve.test_linha_com_o_formato_e_outro_texto_segue_barrada` (`tests/test_brief_sonda_escrita.py:171-184`), com rc=1 e `escrita: barrada ".claude/settings.json"`. A K-252 alterada continua barrada (`:186-190`). Rodei o módulo no clone de revisão: 17 testes OK.
- Sonda própria sobre `caminhos_do_entregar` com o conjunto de `linhas_citadas`:
  - A cópia fiel de uma etapa que cita `.claude/settings.json` dá `[]`.
  - O mesmo texto com o id de outra etapa, um espaço no fim, um tab no lugar do espaço ou um U+2028 seguido de uma ordem de escrita dão `['.claude/settings.json']`.
  - Ou seja, qualquer variação falha fechada.

## Achados

## Sondas

## Detalhe dos achados
Nenhum achado. O A1 da E14.663 foi corrigido no head: a isenção pelo formato deu lugar à igualdade com a etapa do pedido, que era a correção mínima proposta.

## Riscos aceitos e ferramentas
O risco residual vem da decisão do dono de 29/11 20:11 e 30/11 09:1x (E14.726); não é achado. A cópia fiel de uma etapa do pedido sai da conferência mesmo quando o texto da etapa cita um caminho protegido. Para forjar essa linha, é preciso escrever a ordem no próprio pedido, e quem escreve o pedido também escreve o brief. A barreira real continua sendo o hook `conformidade`, que confere cada escrita do agente e não lê o brief. Nenhum risco aceito novo.

Ferramentas: leitura do diff, o módulo de teste tocado rodado à mão, uma sonda local de `caminhos_do_entregar` e o CI do head. O delta não traz credencial, workflow nem dependência, então não precisei de varredura externa.
