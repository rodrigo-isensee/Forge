---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-leitura-de-teste
commit: 7d54081c9fcb55aa36a284aef8883c9f75ae6e36
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-31
---
# QA: v052, E900.1444, PR 2045

- ci: 7d54081c9fcb55aa36a284aef8883c9f75ae6e36 verde
<!-- gh pr checks 2045: concluídos e verdes; pendentes só `pareceres` (falta o de QA), `bateria (espera parecer)` e `catraca (espera rótulo)` -->

afrouxamento real: sim, só na conferência prévia do nome do teste (`--conferir`). Ela passa a aceitar nome inexistente em três casos que a develop recusava: nome que recebe outro valor depois de definido, nome atribuído em tupla e método só de um ramo que não roda. No resto fica mais estrita (definição substituída e, no YAML, troca só de comentário ou só da linha vizinha).

## Achados

## Sondas
- S1 · `Decorada = unittest.skipIf(False, "x")(Decorada)`, teste `Decorada.test_nao_existe`, `--conferir` · espera: aceito pelo critério "nome que recebe outro valor" · obtido: head aceita; develop recusa
- S2 · `A, B = P, P`, teste `A.test_nao_existe`, `--conferir` · espera: aceito (só a execução decide) · obtido: head aceita; develop recusa (`sem A`)
- S3 · `class T` com `test_a` e depois `if False:` com `class T` com `test_b`, teste `T.test_b` · espera: aceito (bloco pode não rodar) · obtido: head aceita; develop recusa (`T sem test_b`)
- S4 · `class Velha` definida duas vezes, teste só da substituída · espera: recusado · obtido: head recusa; develop aceita
- S5 · rodada real do caso S3, um mutante · espera: barrado com rc 2 · obtido: não executada; a carga recusou (`CPU estrangulada no cgroup`, rc 2, nada rodou)

## Rodada real do nome inexistente: não provada
Uma tentativa, recusada pela carga; não repeti, como o brief manda. Pela leitura de `recusa_do_controle` e `veredito` (não executado), o nome que não carrega sai como `controle vermelho`, rc 2, e não com a palavra `inválido`. A rodada real do CI só cobre as specs do diff; o nome velho numa spec fora do diff passa pela conferência nesses três casos até a rodada dela.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| tupla, lista e `*` aceitos | `test_nome_atribuido_em_tupla_lista_ou_estrela_resolve`, `test_metodo_atribuido_em_tupla_resolve` | nome ausente do alvo | passou |
| última definição da classe; só da substituída recusado | `test_classe_redefinida_vale_a_ultima`, S4 | definição substituída | passou |
| definição em `if` e `try` | `test_redefinida_dentro_de_bloco_vale_qualquer_uma` (só `if`; `try` lido no código) | nome que nenhum ramo tem | passou; `try` sem teste próprio |
| nome que recebe outro valor | `test_redefinida_por_atribuicao_ou_funcao`, S1 | n/a | passou |
| `T: tipo` sem valor | `test_anotacao_sem_valor_nao_redefine_nem_define` | anotação | passou |
| só comentário ou só linha vizinha no YAML | `test_troca_so_no_comentario_do_if_nao_cobre`, `test_troca_na_linha_vizinha_nao_cobre_a_guarda_que_o_trecho_traz` | comentário e vizinha | passou |
| troca no `if:` ou `run:` cobre | `test_troca_na_condicao_com_comentario_segue_cobrindo`, `test_bloco_do_run` | `#` entre aspas | passou |
| cada teste novo vermelho na develop | saída abaixo | n/a | parcial: 14 de 21 |

Os 7 que passam na base guardam comportamento que não podia mudar; cada um é o matador de ao menos um mutante da spec (LT3, LT11, LT12, LT23, LT26, LT31, LT36), então não são testes mortos.

## Vermelho antes do verde
`bin/forge-testes --vermelho ae85059e5d84c669901dd5d1289de9eda6cbe410 --modulos test_mutante_leitura_de_teste`, rc 0 (rodada como root):

```
vermelho: base=ae85059e5d84 head=7d54081c9fcb módulos=test_mutante_leitura_de_teste (restrito por --modulos)
revertidos à base: bin/forge-mutante, changelog.d/v052-mutante-leitura-de-teste.md
GuardaDoYaml.test_bloco_do_run · H=ok · B=falha · prova (asserção)
GuardaDoYaml.test_de_duas_guardas_iguais_so_a_do_trecho_fica_coberta · H=ok · B=ok · não prova (passa na base)
GuardaDoYaml.test_guarda_tirada_ou_posta_pelo_mutante · H=ok · B=falha · prova (asserção)
GuardaDoYaml.test_mutado_que_nao_se_le_segue_cobrindo · H=ok · B=ok · não prova (passa na base)
GuardaDoYaml.test_shell_segue_coberto_pela_linha · H=ok · B=ok · não prova (passa na base)
GuardaDoYaml.test_troca_na_condicao_com_comentario_segue_cobrindo · H=ok · B=ok · não prova (passa na base)
GuardaDoYaml.test_troca_na_linha_vizinha_nao_cobre_a_guarda_que_o_trecho_traz · H=ok · B=falha · prova (asserção)
GuardaDoYaml.test_troca_nas_duas_pontas_nao_cobre_a_do_meio · H=ok · B=falha · prova (asserção)
GuardaDoYaml.test_troca_so_no_comentario_do_if_nao_cobre · H=ok · B=falha · prova (asserção)
NomeDoTeste.test_anotacao_sem_valor_nao_redefine_nem_define · H=ok · B=falha · prova (asserção)
NomeDoTeste.test_base_e_a_definida_acima_da_classe · H=ok · B=falha · prova (asserção)
NomeDoTeste.test_base_que_nao_e_nome_do_modulo_segue_contando · H=ok · B=ok · não prova (passa na base)
NomeDoTeste.test_base_so_abaixo_da_classe_segue_lida · H=ok · B=ok · não prova (passa na base)
NomeDoTeste.test_classe_redefinida_vale_a_ultima · H=ok · B=falha · prova (asserção)
NomeDoTeste.test_metodo_atribuido_em_tupla_resolve · H=ok · B=falha · prova (asserção)
NomeDoTeste.test_metodo_e_classe_de_dentro_redefinidos · H=ok · B=falha · prova (asserção)
NomeDoTeste.test_nome_atribuido_em_tupla_lista_ou_estrela_resolve · H=ok · B=falha · prova (asserção)
NomeDoTeste.test_nome_ora_classe_ora_atribuido_so_a_execucao_decide · H=ok · B=falha · prova (asserção)
NomeDoTeste.test_nome_so_lido_no_alvo_da_atribuicao_nao_conta · H=ok · B=ok · não prova (passa na base)
NomeDoTeste.test_redefinida_dentro_de_bloco_vale_qualquer_uma · H=ok · B=falha · prova (asserção)
NomeDoTeste.test_redefinida_por_atribuicao_ou_funcao · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=7; prova (asserção)=14
```

`tests.test_testes_tocados.MapaCobreOQueOsTestesLeem`: 6 testes, OK.

## Mutação
`bin/forge-mutante tests/mutantes/v052-mutante-leitura-de-teste.json tests/mutantes/v052-mutante-leitura-de-teste-2.json`, rc 0, rev 7d54081c9fcb: LT1 a LT14 e LT21 a LT36 (30 mutantes), todos `morreu`; nenhum sobrevivente. Duas tentativas anteriores recusadas pela carga.

As specs `v049-mutante-teste-declarado-2.json` e `-3.json` (trechos atualizados): a rodada local foi recusada pela carga; valem os check-runs `mutação (specs do diff)` delas, verdes no mesmo head.

`bin/forge-mutante --cobertura --base ae85059e5d84c669901dd5d1289de9eda6cbe410`, rc 0: toda linha de guarda mudada tem mutante declarado; os operandos de `and`/`or` novos foram conferidos contra o diff.
