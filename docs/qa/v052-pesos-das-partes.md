---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-pesos-das-partes
commit: 318cffbf3108dab4348dda5f119a1cec67420c57
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-31
---
# QA: pesos das partes da suíte (v052, E900.1484, PR 2052)

## Parecer anterior (head 7cf8166b3, não enviado)

Sem achado. A parte mais lenta caiu de 682 s para 484 s de job, com os mesmos 14719 testes.

afrouxamento real: não. O diff muda só os pesos, um documento e um fragmento de changelog; o peso distribui, não escolhe o que roda. Número de partes, prazos, guarda de completude, teto de pulados e o teto de 225 s por peso não mudam, e nenhum teste muda, sai ou passa a ser pulado.

Run 53009707997, primeira tentativa, no head 7cf8166b3: verdes fora o status `bateria (espera parecer)`; nenhuma parte caiu por prazo.

### Critério → teste → resultado (head 7cf8166b3)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| União das 10 e das 5 partes igual à lista completa, na develop e no head | listagem por parte e por processo, contra o `unittest` direto | falta e repetição | passou |
| Classe ou módulo novo sem peso cai numa parte | sonda temporária, só listada | unidade sem peso | passou |
| Parte mais lenta contra o PR 2046 | durações dos jobs pela API | 682 s | passou: 484 s |
| Divisão por chave respeita o teto de peso | `tests/test_pesos_teto.py` (2 testes) | 225 s | passou |

Na rodada anterior a anotação de tempos da parte 10 chegou cortada em 4096 caracteres, e 14 unidades ficaram sem medida. É o que o head novo conserta.

## Revalidação no head 318cffbf3

Sem achado. O conserto fecha o corte das anotações: as 10 partes chegaram inteiras pela API, a maior com 3706 caracteres. Os pesos não mudaram.

afrouxamento real: não. O limite por anotação cai de 12000 para 3900 caracteres. O teto de 8 anotações passa a valer cerca de 31 mil caracteres por parte; hoje a maior parte usa 2 blocos. A anotação de falha também passa a parar em 3900, abaixo do que a API já entregava (4096). Nenhuma guarda, prazo ou teste sai, e a asserção do teste ficou mais estrita (4096 fixo, no lugar do limite mais 400).

- ci: 318cffbf3108dab4348dda5f119a1cec67420c57 verde

Run 53013801531: checks concluídos e verdes fora o status `bateria (espera parecer)`.

### Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Cada anotação cabe no que a API devolve | `test_muitas_unidades_viram_blocos_e_acima_do_limite_nenhuma` | 4096 caracteres e 8 blocos | passou; com 12000 falha (11532 > 4096) |
| Anotações da rodada chegam inteiras | leitura pela API das 10 pernas | corte no meio do JSON | passou: 11 blocos, todos legíveis |
| `pesos-do-ci.py` lê a rodada | `perna_valida` e `ler_anotacao` sobre as anotações salvas | anotação descartada inteira | passou na árvore do merge: 696 de 696 unidades, 0 inválidas |
| União das 10 e das 5 partes, na develop e no head | listagem contra o `unittest` direto | falta e repetição | passou |
| Parte mais lenta contra o PR 2046 | durações dos jobs pela API | 682 s | passou: 458 s |

Na árvore só da branch, o `pesos-do-ci.py` descarta a anotação da parte 6 porque o CI rodou o merge com a develop, que já tem `test_mescla_le_protecoes`. Depois do merge a unidade existe no plano; não é corte.

### União por listagem (sem rodar teste)
| Árvore | Testes | Unidades | Sem peso | 10 partes | 5 partes |
|---|---|---|---|---|---|
| develop 8e2891ce | 14737 | 673 | 152 | 0 falta, 0 repetido | 0 falta, 0 repetido |
| head 318cffbf3 | 14719 | 695 | 0 | 0 falta, 0 repetido | 0 falta, 0 repetido |
| merge dos dois (bea17e0f) | 14737 | 696 | 1 | 0 falta, 0 repetido | 0 falta, 0 repetido |

A diferença de 18 testes entre a develop e o head são testes que entraram na develop depois da base 823e10b5.

### As 10 partes do run 53013801531
"Previsto" é a soma dos pesos; "medido", a soma dos tempos das anotações. A coluna do PR 2046 é de outra divisão: compare o máximo, não a linha.

| Parte | Unidades | Previsto (s) | Medido (s) | Blocos | Passo da suíte (s) | Job (s) | Job no PR 2046 (s) |
|---|---|---|---|---|---|---|---|
| 1 | 62 | 1306 | 1128 | 1 | 298 | 316 | 682 |
| 2 | 63 | 1306 | 1046 | 1 | 303 | 325 | 485 |
| 3 | 62 | 1306 | 1576 | 1 | 437 | 458 | 344 |
| 4 | 63 | 1306 | 1642 | 1 | 436 | 455 | 499 |
| 5 | 62 | 1306 | 1190 | 1 | 334 | 353 | 296 |
| 6 | 63 | 1299 e 1 sem peso | 1230 | 1 | 329 | 361 | 318 |
| 7 | 134 | 1306 | 1478 | 2 | 384 | 400 | 370 |
| 8 | 62 | 1306 | 1506 | 1 | 403 | 422 | 580 |
| 9 | 63 | 1306 | 877 | 1 | 242 | 276 | 365 |
| 10 | 62 | 1306 | 1180 | 1 | 316 | 347 | 442 |

Parte mais lenta: 458 s contra 682 s (224 s a menos). Uma rodada de cada lado.

### Vermelho e mutação
- `bin/forge-testes --vermelho 7cf8166b3516241cc4ef1ac4ffa8a20f2ae1b7dc --modulos test_suite_partes`: saída 0, `contagem: não prova (passa na base)=81; prova (asserção)=1`. O teste que prova é o único mudado; repetido sozinho com o limite em 12000, numa cópia: `AssertionError: 11532 not less than or equal to 4096`.
- Mutantes: a única linha de guarda mudada é o limite, coberta por M1. O `forge-mutante` local foi recusado por carga; vale o check `mutação (specs do diff) (tests/mutantes/v052-anotacao-de-tempos-no-limite.json)`, verde no mesmo head.

### Não verificado
- O Diário (5 partes) não roda neste PR: dele só foi provada a cobertura.
- A divisão por processo dentro de cada parte não foi listada de novo; `suite-paralela.py` e os pesos não mudaram.
