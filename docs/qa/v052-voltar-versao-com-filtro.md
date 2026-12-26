---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-voltar-versao-com-filtro
commit: 8211c1ef62b1c9c022bc02288b92f116617df896
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-26
---
# QA: v052, `forge voltar-versao` confere o projeto sem rodar o filtro dele (PR 1808, E900.441)

**Aprovado.** Projeto limpo volta com e sem filtro, com e sem cópia esparsa. Os quatro casos que o corpo do PR lista acontecem como descritos. Um recomendado de severidade baixa, para cartão. Parecer de quem não escreveu a entrega. **Afrouxamento real: não.** Há dois casos em que a conferência aceita o que a develop recusava; neles o arquivo ficou como estava e fora do registro. Há dois em que recusa o que a develop aceitava. Nenhuma regra, invariante ou asserção saiu.

- ci: 8211c1ef62b1c9c022bc02288b92f116617df896 verde

Lido pelos check-runs do head de código: suíte (10 partes), instalação, catraca, teto de pulados e a mutação das duas specs do diff, todos com sucesso. Os pareceres enviados depois só mudam `docs/reviews/` e `docs/security/`.

## Achados
- A1 (recomendado) bin/forge-voltar-versao:151 · complemento ao A2 do review: com submódulo em outro commit e só a data mudada, seguir o "forge salvar" da mensagem grava o ponteiro do submódulo na branch da atualização, que o upgrade deixa de fora. O aviso deve mandar rodar `git status` antes.

## Perguntas do brief
| Pergunta | Resposta |
|---|---|
| Projeto limpo volta, com e sem filtro e com cópia esparsa? | Sim: atualização mesclada e não mesclada, com e sem submódulo pendente, filtro que não muda o conteúdo, que muda e não idempotente, índice com data velha e arquivo regravado pela troca de branch. |
| Só a data mudada: diz o que fazer, sem mandar descartar trabalho? | Em parte. Manda salvar ou desfazer e não cita o `git status` (já é o A2 do review). Nada se perde sem confirmação: ver abaixo. |
| Há afrouxamento real? | Não. |

O que acontece a quem segue a mensagem no caso de só a data mudada (os dois comandos rodam `git status`, que atualiza o índice):

| Submódulo pendente | Comando | Resultado | Volta em seguida |
|---|---|---|---|
| não | `forge salvar` | "Não há nada novo para salvar." | conclui |
| não | `forge desfazer` | oferece desfazer o último registro da atualização e pede confirmação (padrão: não) | conclui, respondendo não |
| sim | `forge salvar` | registra o ponteiro do submódulo na branch da atualização (A1) | conclui |
| sim | `forge desfazer` | oferece guardar de lado e pede confirmação (padrão: não) | conclui, respondendo não |

## Os quatro casos que mudam
Mesma sonda no head e na develop `c61f6ee2f`, em repositório de brinquedo; só a troca do plugin é de mentira.

| Caso | Develop | Head |
|---|---|---|
| Arquivo novo que a config esconde | volta conclui | recusa |
| Arquivo com filtro, texto na pasta igual ao objeto guardado | recusa (filtro não idempotente) | conclui; arquivo intacto |
| Arquivo não tocado, filtro configurado ou trocado depois do commit | recusa | conclui |
| Arquivo com filtro e só a data mudada | conclui | recusa; `git status` libera |

Precisões para o corpo do PR, sem exigir mudança: no segundo caso, com filtro idempotente (só maiúsculas) a develop já aceitava. No quarto, `chmod` que não muda o modo (só o horário de alteração do arquivo) também recusa. Sem filtro, só a data mudada segue concluindo.

Seguem recusados nas duas: troca do mesmo tamanho, troca de tamanho diferente e arquivo novo à vista.

## Critério, teste e resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E900.290: a conferência não roda o filtro do projeto | `test_projeto_limpo_volta_sem_a_conferencia_rodar_o_filtro` | filtro que deixa marca | passou; vermelho na base |
| Mudança real e arquivo novo recusados | `test_mudanca_real_e_arquivo_novo_seguem_recusados_sem_o_filtro` | mesmo tamanho, não versionado | passou; vermelho na base |
| Arquivo escondido pela config recusado | `test_arquivo_novo_segue_recusado_com_a_config_que_o_esconde` | projeto e submódulo | passou; vermelho na base |
| Só a data mudada recusada, com saída | `test_so_a_data_mudada_no_arquivo_do_filtro_e_recusada_com_o_que_fazer` | índice sem atualizar | passou; vermelho na base |
| Arquivo não tocado não é mudança | `test_arquivo_guardado_pelo_filtro_do_projeto_nao_e_mudanca` | índice com data velha | passou |
| Submódulo só em outro commit aceito; demais pendências recusadas | `test_qualquer_outra_pendencia_segue_recusada` e o da volta com submódulo | índice, pasta do submódulo | passou |
| Falha de leitura não vira árvore limpa | `test_status_que_falha_nao_vira_arvore_limpa` | git que falha | passou |
| Projeto limpo com cópia esparsa | sonda (sem teste novo neste PR) | fora do cone, com e sem filtro | passou |

## Execução
`test_voltar_versao` e `test_atualizar_grava_git_neutro`: 32 testes verdes aqui; os novos e o ajustado, repetidos 10 vezes (50 execuções), verdes.

Vermelho antes do verde (o head `15d8df409` só soma pareceres ao de código; linhas "não prova" omitidas):

```
vermelho: base=c61f6ee2f599 head=15d8df409bbc módulos=test_voltar_versao,test_atualizar_grava_git_neutro (restrito por --modulos)
tests.test_atualizar_grava_git_neutro.Voltar.test_arquivo_guardado_pelo_filtro_do_projeto_nao_e_mudanca · H=ok · B=falha · prova (asserção)
tests.test_atualizar_grava_git_neutro.Voltar.test_so_a_data_mudada_no_arquivo_do_filtro_e_recusada_com_o_que_fazer · H=ok · B=falha · prova (asserção)
tests.test_voltar_versao.FiltroDoProjeto.test_arquivo_novo_segue_recusado_com_a_config_que_o_esconde · H=ok · B=falha · prova (asserção)
tests.test_voltar_versao.FiltroDoProjeto.test_mudanca_real_e_arquivo_novo_seguem_recusados_sem_o_filtro · H=ok · B=falha · prova (asserção)
tests.test_voltar_versao.FiltroDoProjeto.test_projeto_limpo_volta_sem_a_conferencia_rodar_o_filtro · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=27; prova (asserção)=5
```

O `test_arquivo_guardado_pelo_filtro_...` passou na base numa primeira rodada e falhou na segunda: na base o resultado depende do segundo em que o índice é regravado. No head, 10 de 10 verdes.

Mutação: `bin/forge-mutante --cobertura --base c61f6ee2f...` dá a linha de guarda mudada como coberta, e uma isenção (a falha do `git status`, provada pela spec da v049). O `bin/forge-mutante` local não rodou, em uma tentativa ("CPU estrangulada no cgroup. Nada foi executado"); a prova é a do CI, acima.

Acessibilidade e E2E de tela: n/a (comando de terminal). Medido só em Linux, com git 2.53.0.
