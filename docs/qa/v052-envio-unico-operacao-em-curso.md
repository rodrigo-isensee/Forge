---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-envio-unico-operacao-em-curso
commit: 3ef351a17f3917335544063c127f7f340c3bb66d
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-25
---
# QA: v052, PR 1758 (parecer da E900.186)

afrouxamento real: não. Contra a develop, o `bin/forge-enviar-pareceres` só ganha recusas. As demais conferências e o envio seguem iguais; a raiz sem operação envia como antes.

- ci: 3ef351a17f3917335544063c127f7f340c3bb66d verde
<!-- run 51799725037: bateria, suíte, mutação (specs do diff) e catraca concluídas com sucesso -->

## Achados
- A1 (recomendado) bin/forge-enviar-pareceres:79 · a recusa nomeia a operação pela marca interna do git (`CHERRY_PICK_HEAD`, `sequencer`, `rebase-apply`), sem dizer em palavras nem dar o comando de terminar ou abortar. Quem não programa não sabe o que fazer.
- A2 (recomendado) bin/forge-enviar-pareceres:80 · com a pasta `sequencer` vazia, o comando recusa e manda ver o `git status`, que responde que não há nada em andamento. Sonda reproduzida. Saída: a mensagem dizer como limpar a marca que sobrou.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Recusa, diz qual é e a operação segue intacta | sondas CT-01; testes de cherry-pick, sequência, rebase e de cada marca | seis marcas, uma e duas juntas | passou |
| Igual numa cópia ligada (worktree) | sondas CT-02 | marca própria da worktree | passou |
| Terminada ou abortada, o envio volta | sondas CT-03; fim do teste de cada marca | `--abort` e `--continue` | passou |
| Raiz sem operação envia como antes | sondas CT-04; 30 testes do módulo | arquivo mudado fora do índice; restos `REBASE_HEAD`, `ORIG_HEAD`, `AUTO_MERGE` | passou |
| Mensagem clara para quem não programa | leitura das saídas das sondas | `n/a` | parcial (A1, A2) |

## Cenários e resultado real
Sondas em repositórios de brinquedo, com `gh` falso e origem local, git 2.53.0, 21 casos. Operações criadas pelo próprio git, com conflito onde cabe.

- CT-01, na cópia principal: cherry-pick, revert, merge com conflito, merge sem commit, rebase (dos dois tipos), rebase interativo parado e sequência de dois commits. Todos saíram com 1, sem envio, com o nome da marca; `git status`, índice, arquivo, marcas e head iguais antes e depois.
- CT-02, os mesmos oito casos numa cópia ligada: mesmo resultado. Operação parada em outra worktree não impede o envio da raiz.
- CT-03, depois de `--abort` (ou `--continue` no rebase interativo), nas duas formas: saída 0, um envio, três pareceres.
- CT-04, sem operação: saída 0, um envio; o arquivo mudado fora do índice ficou como estava.
- CT-05, conflito resolvido e ainda sem commit: recusa. `--raiz` numa subpasta: recusa.
- Comparação com a develop: no merge sem commit, o comando antigo enviou e a operação da pessoa não ficou como estava; o novo recusa.

## Provas
Módulo do diff: `python3 -B -m unittest tests.test_pareceres_envio_unico`, 30 testes, OK.

Vermelho (`bin/forge-testes --vermelho 47f44b173584100a0bc85d95b5a20c3dcc5e7b7f --modulos test_pareceres_envio_unico`), linhas que provam e contagem:

```
test_operacao_comecada_durante_a_conferencia_nao_e_abortada · H=ok · B=falha · prova (asserção)
test_rebase_parado_com_o_head_solto_diz_qual · H=ok · B=falha · prova (asserção)
test_recusa_a_raiz_em_que_as_operacoes_nao_se_leem · H=ok · B=falha · prova (asserção)
test_recusa_cada_marca_de_operacao · H=ok · B=falha · prova (asserção)
test_sequencia_parada_entre_dois_commits_segue_la · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=23; prova (asserção)=7
base=47f44b173584100a0bc85d95b5a20c3dcc5e7b7f mb=47f44b173584100a0bc85d95b5a20c3dcc5e7b7f rev=eb6c8c4a6527cdb17feb5d750d4f170c3ca7a63e
```

As outras duas provas são o teste do cherry-pick parado e o da raiz dada de outra pasta: rodados à parte contra o comando da base, os dois falham porque ele sai com 0 onde devia recusar.

Mutação: não rodou aqui, por ordem; vale o job `mutação (specs do diff)` do run 51799725037, com sucesso. Li a lista contra o diff: as guardas novas têm mutante, e `forge-mutante --cobertura` dá as três condições como cobertas.

Não verificado: uso num PR real; suíte inteira só no CI.
