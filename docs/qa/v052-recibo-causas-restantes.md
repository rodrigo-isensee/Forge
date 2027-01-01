---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-recibo-causas-restantes
commit: 767a39785be43cf745c61c6a9583ae9b0c6ad354
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2027-01-01
---
# QA: recibo, causas restantes (E900.1619, PR 2074)

O frontmatter vale pela revalidação no head `767a39785`, no fim deste arquivo. Antes dela, as rodadas anteriores, como foram dadas.

## Rodada do head 959d0d06d55a9703dc47752e5196f4aa5e4b9914 (reprovado)

Este parecer substituiu o publicado antes no mesmo head (aprovado), que não foi commitado e não provou as entradas de A1 e A2.

- ci no head 959d0d06: verde (suíte em 10 partes, instalação, mutação das duas specs e catraca).

## Achados da rodada do head 959d0d06

- A1 (bloqueante) hooks/recibo.py:159 · a leitura para trás pode passar de uma fala do dono que está no trecho já lido e aceitar a linha de um contador anterior a ela; a base devolve a mesma entrada. O controle fica mais fraco.
- A2 (bloqueante) hooks/recibo.py:128 · o tempo cresce com o quadrado das chamadas que citam o contador e passa dos 10 s do prazo do hook (31 s com 6000 chamadas em 6,6 MB; base 0,12 s). Hook que estoura o prazo não devolve a fala.
- A3 (recomendado) hooks/recibo.py:159 · agente sem recibo antes dos 4 MB, no mesmo turno, era devolvido na base pela cobrança do contador e agora passa; o limite está em docs/hooks.md, sem teste que fixe a escolha.
- A4 (recomendado) hooks/recibo.py:172 · com outro motivo junto, a mensagem passa do teto e a forma que passa sai cortada.
- A5 (recomendado) hooks/recibo.py:172 · "faltou até a 2ª" não diz 2ª de quê; em rodada longa com o recibo dado antes do trecho lido, a dica não ajuda quem lê.

## Sondas da rodada do head 959d0d06

- S1 · contador de outra rodada fora dos 4 MB e fala do dono com caractere especial dentro · espera: devolve · obtido: head passa; base devolve
- S2 · rodada sem contador, 1500, 3000 e 6000 chamadas que citam o contador sem o quadro · espera: menos de 10 s · obtido: 2,2 s; 8,7 a 13,3 s; 31,4 s (base até 0,33 s)
- S3 · agente sem recibo antes dos 4 MB, contador da rodada antes dele, fala certa · espera: registrar a diferença · obtido: head passa; base devolve pedindo o contador
- S4 · agente sem recibo e fala sem a linha do contador · espera: os dois motivos e a forma · obtido: os dois motivos; a forma sai cortada pelo teto

## Revalidação no head f3202f15531ea8c6b686ca9acee0c875c62d11a1 (reprovado)

Os cinco achados anteriores ficaram fechados. O conserto trouxe um defeito: um teste de regra do hook caía no head, e o CI estava vermelho.

| Achado anterior | Estado | Prova |
|---|---|---|
| A1 | fechado | S5: a fala do dono com U+2028, U+2029, U+0085, DEL ou byte inválido encerra a rodada, antes e dentro dos 4 MB |
| A2 | fechado | S6: 6000 chamadas em 0,9 s; teste de trabalho em linha reta, sem relógio |
| A3 | fechado | S7 e `test_agente_sem_recibo_antes_da_leitura_volta` |
| A4 | fechado | S8: a forma sai inteira com um, dois e três motivos (o tamanho da linha é o A8) |
| A5 | fechado | S8: diz a ordem da ferramenta no turno, ou que só o fim do turno foi lido |

CI naquele head: `suíte (python 3.12, parte 4/10)` e `bateria` em `fail`; o resto verde.

Afrouxamento real naquele head: sim, um caso estreito (A7).

## Achados da rodada do head f3202f15

- A6 (bloqueante) hooks/recibo.py:171 · principal passou a chamar `conferir`, mas tests/hooks/recibo/erro-interno.json força o erro em `falhas`, que não roda mais: `test_fixtures_fatia_2` cai no head (CI e local) e nenhum teste prova que erro interno libera a fala.
- A7 (recomendado) hooks/recibo.py:62 · há uma forma de fala do dono que o filtro não reconhece e que, antes dos 4 MB, não encerra a rodada: o head aceita o contador da rodada anterior e a base devolve. Dentro dos 4 MB as duas aceitam. Detalhe no relatório.
- A8 (recomendado) hooks/recibo.py:173 · a recusa do recibo sai com uns 350 caracteres (a ADR 0003, item 1, diz até uns 200) e sem pontuação entre "refaça a fala" e "Passa assim".

## Sondas da rodada do head f3202f15

- S5 · contador de outra rodada e fala do dono com U+2028, U+2029, U+0085, DEL ou byte inválido, antes e dentro dos 4 MB · espera: devolve · obtido: head devolve em todos; o head anterior passava em quatro
- S6 · 1500, 3000 e 6000 chamadas que citam o contador sem o quadro · espera: menos de 10 s · obtido: 0,4 s; 0,7 s; 0,9 s (base 0,2 s)
- S7 · agente sem recibo antes dos 4 MB, contador da rodada antes dele · espera: devolve · obtido: devolve pedindo o recibo
- S8 · recibo em falta com um, dois e três motivos · espera: ponto e forma inteiros · obtido: inteiros; com três, o corte cai nos motivos
- S9 · 31 MB num turno: texto no idioma do dono; palavras de uma letra · espera: menos de 10 s · obtido: 5,0 a 5,3 s; 8,2 s (base 1,1 s)
- S10 · 99 mil linhas curtas e 4 MB; 250 mil linhas mínimas; 30 MB de listas vazias · espera: menos de 10 s · obtido: 2,3 s; 0,6 s; 2,8 s
- S11 · forma de fala do dono não reconhecida, antes dos 4 MB · espera: devolve · obtido: head passa; base devolve

## Revalidação no head 869d5a0fa57d1d393552ddcecd2fc454e83e8159 (aprovado)

Delta conferido: `f3202f155..869d5a0fa`. Os três achados da rodada anterior estão fechados. Resta um recibo falso num caso estreito, igual ao da base (A9, baixo).

- ci no head 869d5a0f: verde (suíte em 10 partes, instalação, mutação das quatro specs do diff, catraca e teto de pulados).

| Achado anterior | Estado | Prova |
|---|---|---|
| A6 | fechado | `principal` volta a chamar `falhas`, o ponto que a fixture força; `test_fixtures_fatia_2` passa |
| A7 | fechado | S12: antes dos 4 MB, fala com imagem encerra a rodada e a começada por `<` faz a fala voltar; contador de antes dela não vale |
| A8 | fechado | S14: pontuação posta; de uns 350 para 212 com um motivo e 276 a 278 com dois ou três, em que o excesso é a linha certa e os motivos |

Afrouxamento real naquele head: não visto pelo QA; a segurança achou depois o caso da fala não lida no fim do transcrito, corrigido na volta 4.

## Achados da rodada do head 869d5a0f

- A9 (recomendado) hooks/recibo.py:47 · rodada acima de 4 MB aberta por entrada do dono começada por `<` (comando com barra, bloco da IDE), ou com uma no meio, cobra de novo o contador já dado antes do trecho lido. Igual à base; escolha descrita em docs/hooks.md.

## Sondas da rodada do head 869d5a0f

- S12 · fala curta, longa, com imagem e só imagem; contador depois dela, contador antes dela e agente sem recibo; tudo antes dos 4 MB · espera: cala; devolve; devolve · obtido: head como esperado nos doze; o head anterior calava o contador antes da imagem
- S13 · fala começada por `<`, bloco da IDE com texto e comando com barra, contador da rodada depois dela e antes dos 4 MB · espera: cala · obtido: head devolve; head anterior cala; base devolve
- S14 · recibo em falta com um, dois e três motivos · espera: forma inteira e até uns 200 caracteres · obtido: forma inteira; 212, 276 e 278
- S15 · 99 mil linhas com marca do cliente; 31 MB em textos; 31 MB em palavras curtas; duas rodadas · espera: menos de 10 s · obtido: 1,9 a 2,0 s; 3,1 a 3,7 s; 5,8 a 7,4 s (base até 1,1 s)

## Revalidação no head 767a39785be43cf745c61c6a9583ae9b0c6ad354 (aprovado)

Delta conferido: `869d5a0fa..767a39785` (volta 4). Antes dos 4 MB, o contador anterior a uma mensagem do dono no meio do turno não vale, e o posterior vale. Nos 4 MB, o contador que está ali vale, como na base, e a mensagem impede a leitura para trás; docs/hooks.md diz assim. Os recibos falsos do cartão seguem calados: rodada longa com o contador dado passa, também com mensagem no meio do turno antes dele.

- ci: 767a39785be43cf745c61c6a9583ae9b0c6ad354 verde

Lido no `gh pr checks`: 29 em `pass` (suíte em 10 partes, instalação, mutação das quatro specs do diff, catraca); pendentes só `pareceres` e `bateria (espera parecer)`.

| Achado | Estado | Prova |
|---|---|---|
| A6, A7, A8 | seguem fechados | `test_fixtures_fatia_2` passa; S16; a mensagem da recusa não mudou no delta |
| A9 (QA, baixo) | aberto, igual à base | S17 |

**Afrouxamento real:** não. Em S16, o head não aceitou, onde a base devolvia, nenhum contador anterior à última fala do dono, lida ou não, nem agente sem recibo.

**Defeito novo:** nenhum que bloqueie. O aperto cobra de novo em mais entradas na rodada longa (S17): é o custo descrito em docs/hooks.md, e a base devolve nas mesmas entradas.

## Achados

- A9 (recomendado) hooks/recibo.py:55 · rodada acima de 4 MB com entrada do dono que o hook não lê por texto (começada por `<`: comando com barra, bloco da IDE) ou com mensagem no meio do turno depois do contador cobra de novo o contador já dado. Igual à base; escolha descrita em docs/hooks.md.

## Sondas

- S16 · base, head anterior e head sobre 6000 transcritos sorteados, com a janela reduzida a 150, 600, 1500, 3000 bytes e sem corte · espera: nada aceito que a base recuse sem contador depois da última fala do dono · obtido: nenhum caso
- S17 · só texto e mensagem no meio do turno: head anterior cala e head devolve, com contador depois da última fala · espera: nenhum · obtido: nenhum; com entrada `<` ou junto de resultado, o head devolve e a base também
- S18 · 99 mil linhas com marca do cliente; 30 MB de mensagens na fila, de textos e de palavras curtas; 6000 chamadas com mensagem antes · espera: menos de 10 s · obtido: head 0,1 a 0,6 s (base 0,1 s; head anterior até 0,9 s)

## Critério e teste no head 767a39785

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Rodada longa com o contador dado não é devolvida | `RodadaMaiorQueALeitura`; S16 | além de 4 MB, corte no meio da saída | passou, ressalva A9 |
| Sem o contador depois da fala do dono, devolvida | `test_fala_nao_lida_nao_deixa_passar_o_contador_de_antes_dela`; S16 | imagem, documento, `<`, linha ilegível, junto de resultado, meio do turno | passou |
| Mensagem no meio do turno não apaga recibo nem cobrança | `test_mensagem_do_meio_do_turno_nao_apaga_o_recibo_nem_a_cobranca_dele` | agente antes dela | passou |
| O que não é fala do dono não impede a leitura | `test_o_que_nao_e_fala_do_dono_no_fim_nao_impede_a_leitura_para_tras` | avisos, notificação, resultado, linha em branco | passou |
| Erro interno libera a fala | `test_fixtures_fatia_2`, fixture `recibo/erro-interno` | falha interna | passou |
| Dentro do prazo do hook | teste de uma busca só; S18 | 10 s | passou |
| Acessibilidade e permissões | n/a (hook sem tela) | n/a | n/a |

## Testes, vermelho antes do verde e mutantes

No head, `python3 -m unittest tests.test_recibo_le_a_fala_certa tests.test_hook_recibo tests.test_corpus_tipos_reais tests.test_hooks.Hooks.test_fixtures_fatia_2`: `Ran 102 tests`, `OK (skipped=1)`.

`forge-testes --vermelho 869d5a0fa57d1d393552ddcecd2fc454e83e8159 --modulos test_recibo_le_a_fala_certa`:

```
vermelho: base=869d5a0fa57d head=767a39785be4 módulos=test_recibo_le_a_fala_certa (restrito por --modulos)
revertidos à base: changelog.d/v052-recibo-causas-restantes.md, docs/hooks.md, hooks/recibo.py
test_contador_depois_das_mensagens_do_meio_do_turno_se_procura_uma_vez_so · H=ok · B=falha · prova (asserção)
test_fala_nao_lida_nao_deixa_passar_o_contador_de_antes_dela · H=ok · B=falha · prova (asserção)
test_mensagem_do_meio_do_turno_nao_apaga_o_recibo_nem_a_cobranca_dele · H=ok · B=erro · prova (exceção)
contagem: não prova (passa na base)=37; prova (asserção)=2; prova (exceção)=1
```

A mutação vale pelo check `mutação (specs do diff)` do CI neste head, as quatro specs em `pass`. `bin/forge-mutante --cobertura --base d30ecbb7f213d1448442d1803523fe36f4d0e9de`: 18 linhas `coberta`, nenhuma sem mutante, e o aviso `spec editada` na v048-recibo-contador-hook, cuja troca só acompanha a linha de guarda reescrita.

## Carga das medidas de tempo

`cpu.stat` do cgroup, sem `cpu.pressure`, em S18: início `usage_usec 55398923382`, `throttled_usec 29204818052`; fim `usage_usec 55411829787`, `throttled_usec 29206685135`.

## Não verificado

Transcrito de cliente real: todas as sondas usam transcrito de mentira. A forma que o cliente grava para a mensagem no meio do turno, o comando com barra e o bloco da IDE não foi conferida.
