---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-rotulo-negado
commit: 1a3bb110a896941d809e52742582b413dd345ce3
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-27
---
# QA: v049, item que nega o rótulo não para o passo 5 (PR 1830, E1.4086)

Aprovado. Os três pontos do parecer anterior (A1, A2 e A3, no commit `922e78a1b`) fecharam. Reavaliado só o que mudou desde `5a9e70c8b`.

- ci: 1a3bb110a896941d809e52742582b413dd345ce3 verde

No commit revisado, `gh pr checks 1830` mostra as dez partes da suíte, a mutação das três specs e a `catraca` verdes. A `bateria` espera os pareceres.

## Pontos do parecer anterior
Cada caso foi levado até a junção no repositório descartável dos testes, com `gh` falso, na `develop` (`91917c8cd`), no commit anterior (`5a9e70c8b`) e no atual. Na `develop` e no atual, com o locale padrão e com `LC_ALL=C`, o resultado foi o mesmo.

| Ponto | Caso | `develop` | `5a9e70c8b` | `1a3bb110a` |
|---|---|---|---|---|
| A1 | a mensagem da parada diz como seguir quando o rótulo não se aplica | não diz | não diz | diz, fechado |
| A2 | texto do modelo marcado, seguido de ": não se aplica" | para | para | junta, fechado |
| A3 | ressalva em outra frase ou depois de um traço | para | junta em parte dos casos | para, fechado |
| A3 | ressalva na linha de continuação, colada ou recuada | para | junta | para, fechado |

## Item que pede o rótulo e que a `develop` parava
Não: nenhum caso provado em que o item marcado pede o rótulo e o PR vai à junção. Pararam as continuações recuada, colada, depois de linhas vazias, com tabulação, com fim de linha do Windows, em citação e em subitem, além de separadores de linha incomuns.

Vão à junção, e a `develop` parava, três casos em que o texto adicional está fora do item: outro parágrafo, outro item de lista sem caixa e outra caixa desmarcada. É o desenho descrito em `docs/fechamento-integrador.md` (o motivo vai em outro parágrafo). O script não lê esse texto; o rótulo devido continua cobrado pela catraca no passo 4.

Do lado que para: título ou item numerado colados logo abaixo da negação também param, como na `develop`. Basta uma linha em branco.

## Item do PR 1595
Segue parando, por causa do motivo entre parênteses. A mensagem basta: manda desmarcar a caixa ou deixar o item só com a forma aceita, que ela mostra por inteiro, e diz que o motivo vai em outro parágrafo do corpo. Seguindo as três saídas possíveis (só a forma aceita, forma aceita com o motivo em parágrafo próprio, caixa desmarcada), o caso foi à junção.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Caixa vazia não para | `test_caixa_desmarcada_segue` | caixa sem marca | passou |
| Negação exata do modelo não para | `test_negacao_exata_nao_pede`, `test_nao_se_aplica_segue`, `test_texto_do_modelo_marcado_so_nao_pede_com_a_negacao` | ponto final, marcadores, CRLF | passou |
| Qualquer outro texto no item para | `test_outro_texto_depois_da_negacao_pede`, `test_outra_redacao_pede`, `test_sondas_do_review_param_sem_merge` | mesma linha | passou |
| Continuação do item para | `test_continuacao_colada_pede`, `test_continuacao_recuada_pede` | linha vazia, recuo | passou |
| Falha de leitura para | `test_falha_da_leitura_pede` | ferramenta com erro | passou |
| A parada diz como seguir | `test_a_parada_pelo_item_diz_como_seguir_quando_nao_se_aplica` | mensagem | passou |
| A catraca segue barrando | `test_a_catraca_que_pede_o_rotulo_barra_o_item_que_nega` | passo 4 | passou |

## Testes do delta
`python3 -m unittest tests.test_fechar_rotulo_negado`: 17 testes, `OK`.

Vermelho antes do verde, na cópia do QA:

```
vermelho: base=5a9e70c8b4c5 head=1a3bb110a896 módulos=test_fechar_rotulo_negado (restrito por --modulos)
contagem: não prova (passa na base)=8; prova (asserção)=9
vermelho: base=91917c8cd014 head=1a3bb110a896 módulos=test_fechar_rotulo_negado (restrito por --modulos)
contagem: não prova (passa na base)=4; prova (API ausente)=11; prova (asserção)=2
```

Revertidos à base nas duas rodadas: `bin/forge-fechar`, o fragmento do changelog, `docs/fechamento-integrador.md` e os pareceres. Os que passam na base guardam comportamento que não devia mudar em relação a ela.

## Mutantes
Rodada do CI no commit revisado (jobs 160957416077, 160957416122 e 160957416076):

```
tests/mutantes/v049-fechar-rotulo-negado.json: 8 de 8 morreram
tests/mutantes/v049-fechar-rotulo-negado-2.json: 6 de 6 morreram
tests/mutantes/fechar-esperar-rotulo.json: 8 de 8 morreram
```

## Não verificado
- Suíte inteira e mutação local: não rodadas, por causa da carga da máquina; valem as do CI.
- Releitura do passo 6 no modo `--disparo`: fora do escopo do PR.
- Acessibilidade: não se aplica, sem tela.
