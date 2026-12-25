---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-arquivar-em-lote
commit: 5d805ca6643800dd19f1300d895e9c9edd75f7ea
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-25
---
# QA: v052, etapas conferidas lidas em lote (E900.74 e E900.94, PR 1745)

Aprovado. Afrouxamento real: não.

- ci: 5d805ca6643800dd19f1300d895e9c9edd75f7ea verde

Suíte, mutação, instalação e verificações longas concluídas e verdes nos check-runs do sha. A `catraca` vermelha nesse sha espera o rótulo; a rodada mais nova (head do PR, só pareceres depois) está verde.

## Achados

- A1 (recomendado) tests/mutantes/v052-arquivar-em-lote.json:30 · o mutante da guarda "local vence origin" apaga a leitura da local em vez de inverter a precedência: cai porque somem as branches só locais. O teste distingue a precedência; o mutante não a prova.

## Perguntas do brief

**Num registro grande com branches reais, a lista de arquivadas é a mesma?** Sim. Cópias do registro, git só de leitura, função da base contra a do head:

| Sonda | Resultado |
|---|---|
| Commits por branch, 1879 nomes dos briefs, em dois repositórios (213 e 78 com ref) | 0 divergentes, 0 fora do lote |
| Etapas conferidas, por pedido, nos mesmos dois | iguais em todos; no maior, de 1145 processos do git em 6,60 s para 2 em 0,60 s |
| Arquivamento completo, por pedido, cada lado na sua cópia (lotes de 7 a 1218 etapas) | pedido e arquivo iguais byte a byte |

No pedido vivo, a 1.ª comparação divergiu porque ele mudou entre as duas cópias; refeita sobre uma cópia única, igual byte a byte.

Uma diferença, fora do registro: `Branch:` escrita como expressão de revisão, e não como o nome de uma ref de branch, era resolvida pela base e agora não conta (a etapa fica aberta). É mais estrito, segue a condição de nome completo e exato, e nenhum brief do registro usa essa forma.

**Quem grava ao mesmo tempo perde algo?** Não. Repositório de brinquedo, 3 rodadas: 4 escritores pela trava do pedido (400 linhas de histórico e 400 etapas) com 2 arquivadores reescrevendo o pedido. Em todas: 400 de 400 marcas, 400 de 400 etapas no pedido ou no arquivo, nenhuma repetida, selos intactos.

**Cada guarda tem mutante que cai pelo motivo certo?** Toda condição Python mudada tem mutante (`--cobertura` sem linha descoberta) e as 5 specs do diff passaram no CI do sha. Motivo conferido por leitura de cada mutante contra o teste declarado, sem rodar mutação aqui (ordem do brief): um é impreciso (A1); os demais caem pelo comportamento que a guarda protege, inclusive os que caem por exceção em vez de asserção, porque sem a guarda o código quebra.

**Afrouxamento real: não.** A resposta é igual nos dados reais e nas bordas sondadas, ou mais estrita. Nas duas specs antigas editadas nenhum mutante saiu nem perdeu a morte no CI: os testes de cada um foram estreitados, os trechos acompanham as linhas novas e saiu uma isenção. O teste da falha do delta ficou mais exigente.

## Critério → teste → resultado

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Mesma resposta do `rev-list` por branch | `test_mesma_resposta_do_rev_list_de_cada_branch`, clone raso, ref com tag, nome fora do UTF-8 e sondas reais | local e origin, merge de três pais, branch sem ref | passou |
| Git que falha não fecha etapa nova e avisa | `test_lote_com_codigo_de_erro...`, `test_branch_quebrada...`, `test_lote_que_falha_avisa...` | código 128, ref quebrada | passou |
| Prazo esgotado sobe sem mudar o pedido | `test_prazo_esgotado_no_lote...` | pedido intacto | passou |
| Entrada do lote só com shas | `test_o_lote_recebe_shas...` | nome vindo do brief | passou |
| Número de processos não cresce | `test_processos_do_git_iguais...` | 3 e 30 linhas | passou |

## Cenários e resultado real

- `python3 -m unittest tests.test_forge_check_git_em_lote tests.test_entrega_git_falha`: 58 testes, OK.
- Bordas em brinquedo (base contra head): branch sem ref, ref simbólica, ref local ilegível ou apontando para árvore com origin boa: iguais.
- Entrada vazia ao `rev-list --stdin` (git 2.53): sai sem erro.

Vermelho antes do verde (`bin/forge-testes --vermelho d744a265c35318d441a47db5920a2c58ea1b84c3 --modulos test_forge_check_git_em_lote`; os testes `GitEmLote` e `NomesEmLote`, anteriores a esta entrega, omitidos):

```
vermelho: base=d744a265c353 head=7495b03237c5 módulos=test_forge_check_git_em_lote (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v052-arquivar-em-lote.md, docs/reviews/v052-arquivar-em-lote.md, docs/security/v052-arquivar-em-lote.md
AlcanceEmLote.test_branch_quebrada_derruba_o_lote_e_as_outras_seguem_uma_a_uma · H=ok · B=ok · não prova (passa na base)
AlcanceEmLote.test_branch_quebrada_nao_muda_a_saida_nem_o_codigo_do_proximo · H=ok · B=falha · prova (asserção)
AlcanceEmLote.test_ciclo_por_git_replace_acaba · H=ok · B=erro · prova (API ausente)
AlcanceEmLote.test_head_fora_do_grafo_segue_a_leitura_da_branch · H=ok · B=ok · não prova (passa na base)
AlcanceEmLote.test_lote_com_codigo_de_erro_nao_vale_nem_com_saida_bem_formada · H=ok · B=falha · prova (asserção)
AlcanceEmLote.test_lote_que_falha_avisa_o_passo_so_no_stderr · H=ok · B=falha · prova (asserção)
AlcanceEmLote.test_mesma_resposta_do_rev_list_de_cada_branch · H=ok · B=ok · não prova (passa na base)
AlcanceEmLote.test_mesma_resposta_no_clone_raso · H=ok · B=ok · não prova (passa na base)
AlcanceEmLote.test_nome_de_ref_fora_do_utf8_nao_quebra · H=ok · B=ok · não prova (passa na base)
AlcanceEmLote.test_o_lote_recebe_shas_pela_entrada_e_nunca_nomes · H=ok · B=falha · prova (asserção)
AlcanceEmLote.test_o_selo_depois_da_entrega_nao_vale_para_ela · H=ok · B=ok · não prova (passa na base)
AlcanceEmLote.test_prazo_esgotado_no_lote_sobe_e_o_pedido_nao_muda · H=ok · B=falha · prova (asserção)
AlcanceEmLote.test_processos_do_git_iguais_com_3_e_com_30_linhas_e_branches · H=ok · B=falha · prova (asserção)
AlcanceEmLote.test_sem_entrega_ou_sem_selo_antes_dela_nao_roda_o_git · H=ok · B=ok · não prova (passa na base)
AlcanceEmLote.test_sha_que_so_aparece_como_pai_nao_conta · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=26; prova (API ausente)=1; prova (asserção)=7
```

Os que passam na base são de equivalência: a resposta não devia mudar.
