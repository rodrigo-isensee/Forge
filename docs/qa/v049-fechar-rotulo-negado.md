---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-rotulo-negado
commit: 5a9e70c8b4c5d70fe90c439ca05d26fae80002e7
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 2
data: 2026-12-27
---
# QA: v049, item que nega o rótulo não para o passo 5 (PR 1830, E1.4070)

Reprovado por um bloqueante (A3). Dois pontos recomendados, de severidade baixa, para cartão. Este texto substitui o "aprovado" do commit `20eeae84b`, em que o QA classificou A3 como recomendado sem rodar o caso até o merge.

- ci: 5a9e70c8b4c5d70fe90c439ca05d26fae80002e7 verde

No commit revisado, as dez partes da suíte, a mutação das duas specs e a `catraca` estão verdes. A `bateria` esperava os pareceres.

## Achados
- A1 (recomendado) bin/forge-fechar:3137 · a parada por item marcado só manda esperar o rótulo; não diz que, se ele não se aplica, basta desmarcar a caixa ou escrever a forma que nega
- A2 (recomendado) bin/forge-fechar:839 · com o texto do modelo intacto, marcado e seguido de ": não se aplica", o passo 5 ainda para; a forma que nega não aceita o parêntese de orientação antes dos dois-pontos
- A3 (bloqueante) bin/forge-fechar:840 · critério mudou: reproduzido até o merge, contra o "na dúvida para" da entrega. Item que nega e depois diz que o dono ainda vai aplicar, na mesma linha ou na seguinte, mescla (rc 0); na develop parava

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Caixa vazia do modelo não para | jornada; `test_caixa_desmarcada_segue` | caixa sem marca | passou |
| Item marcado que nega, na forma do modelo, não para | jornada; os 4 testes `*_segue` de "não se aplica" | com e sem motivo, fim de linha CRLF | passou |
| Item marcado que pede, sem rótulo, para | jornada; `test_na_duvida_para`, `test_outro_item_marcado_que_pede_vence_o_que_nega` | dois itens | passou |
| Na dúvida, para | três sondas ponta a ponta | ressalva depois da negação, item em duas linhas | falhou (A3) |
| Item que pede, com o rótulo posto, segue | jornada | rótulo aplicado | passou |
| Título que cita o rótulo para | `test_titulo_que_cita_o_rotulo_vence_o_item_que_nega` | título | passou |
| A catraca segue barrando o item que nega | `test_a_catraca_que_pede_o_rotulo_barra_o_item_que_nega` | catraca vermelha ou à espera | passou |

## Cenários e resultado real

### Jornada de quem junta
No repositório descartável dos testes, com `gh` falso. A base é `91917c8cd`.

| Corpo | `develop` | branch |
|---|---|---|
| caixa vazia | rc 0, mescla | rc 0, mescla |
| marcada com não se aplica | rc 1, para no passo 5 | rc 0, mescla |
| marcada pedindo, sem rótulo | rc 1, para no passo 5 | rc 1, para no passo 5 |
| marcada pedindo, com rótulo | rc 0, mescla | rc 0, mescla |
| marcada pedindo, sem rótulo, `--dry-run` | rc 0, nada mescla | rc 0, nada mescla |

A mensagem da parada é a mesma nos dois lados: "o rótulo afrouxa-regra foi pedido por um item marcado do corpo e o dono ainda não o aplicou; o script nunca aplica rótulo; depois que o dono aplicar o rótulo, rode de novo com --esperar-rotulo". Ela diz o que fazer quando o rótulo é devido, não quando não é (A1).

### Na dúvida (A3)
Mesmo repositório descartável, `catraca` verde. Os três itens começam marcados e com "não se aplica", e depois dizem que o rótulo ainda falta: em outra frase, depois de um traço, e na linha de continuação.

| Ressalva | `develop` | branch |
|---|---|---|
| outra frase na mesma linha | rc 1, sem merge | rc 0, merge |
| depois de um traço | rc 1, sem merge | rc 0, merge |
| na linha de continuação | rc 1, sem merge | rc 0, merge |

Esperado: parar no passo 5, como descrevem o PR e `docs/fechamento-integrador.md`. O passo 4 continua barrando o que a catraca detecta. Dono da correção: o autor do PR. Sugestão: aceitar só uma forma fechada, lendo o item inteiro, e levar os três casos a `test_na_duvida_para`.

### Últimos 30 PRs mesclados
Só leitura: a função da branch e a expressão da `develop` aplicadas ao título e ao corpo de cada um (1784 a 1824), em dois locales.

- 30 PRs: 28 seguem nas duas leituras e 2 param pelo título nas duas (1793 e 1824). Nenhum muda de resultado.
- Fora dos 30, o PR 1595, origem do cartão: para na `develop` e segue na branch.

## Testes do PR
`python3 -m unittest tests.test_fechar_rotulo_negado`: 9 testes, `OK`.

`bin/forge-testes --vermelho 91917c8cd01416cb86b49a5623bd14e5f0d0a895 --modulos test_fechar_rotulo_negado`, na cópia do QA:

```
vermelho: base=91917c8cd014 head=9c96dc4f5d03 módulos=test_fechar_rotulo_negado (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v049-fechar-rotulo-negado.md, docs/fechamento-integrador.md, docs/security/v049-fechar-rotulo-negado.md
test_nao_se_aplica_com_crlf_segue · H=ok · B=falha · prova (asserção)
test_nao_se_aplica_com_motivo_segue · H=ok · B=falha · prova (asserção)
test_nao_se_aplica_segue · H=ok · B=falha · prova (asserção)
test_pedido_ao_dono_nao_se_aplica_segue · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=5; prova (asserção)=4
```

Os 5 que passam na base guardam comportamento que não devia mudar.

## Mutantes
Cobertura local (`bin/forge-mutante --cobertura --base 91917c8cd…`): rc 0, nenhuma condição mudada sem mutante. A rodada é a do CI no commit revisado (jobs 160939680137 e 160939643505):

```
tests/mutantes/v049-fechar-rotulo-negado.json: 5 de 5 morreram (bin/forge-fechar:839, 841 e 842)
tests/mutantes/fechar-esperar-rotulo.json: 8 de 8 morreram (bin/forge-fechar:3124 a 3136)
```

## Não verificado
- Suíte inteira e mutação local: não rodadas, por causa da carga da máquina; valem as do CI.
- Acessibilidade: não se aplica, sem tela.
