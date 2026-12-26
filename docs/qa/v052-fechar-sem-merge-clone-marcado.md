---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-sem-merge-clone-marcado
commit: 885df3ce69a42b0df6284059644f20a7d0bace75
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-26
---
# QA: v052 (PR 1819, limpeza sem merge de clone marcado)

Aprovado. A1, A2 e A3 fecharam no delta de `4a8124e89` a `885df3ce6`. Fica um achado baixo, anterior ao PR.

- ci: 885df3ce69a42b0df6284059644f20a7d0bace75 verde

Lido por `gh pr checks 1819`: verdes fora `catraca`, `catraca (conferência)` e `bateria (espera parecer)`. A catraca acusa só o valor esperado trocado em `test_o_status_sai_protegido_e_o_paginador_e_o_fsmonitor_nao_rodam`: a troca acrescenta `--ignored` à linha esperada, não afrouxa, e pede o rótulo `afrouxa-regra` do dono.

## Achados

- A4 (recomendado) bin/forge-fechar:962 · (negocio) Anterior ao PR: com `status.showUntrackedFiles=no` na config do clone, o status sugerido sai limpo e esconde o arquivo novo que segura a cópia (igual na base). Fixar `--untracked-files=normal` na linha sugerida.

## Achados anteriores
| Achado | Estado | Prova |
|---|---|---|
| A1, caso misto | fechado | sonda com marca, arquivo novo e no stage: saem o status (`?? novo`, `A  no-stage`) e o `ls-files -v` (`S a` ou `h a`) |
| A2, `continue` sem mutante | fechado | guarda em `bin/forge-fechar:1362` declarada na spec; morreu no CI |
| A3, só ignorado | fechado | sonda: saem `!! segredo.local` e `!! ig/`; na base o status saía limpo |

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Marca com arquivo novo ou no stage (A1) | `test_marca_com_arquivo_novo_e_no_stage_sai_com_as_duas` e sonda | marca e mudança visível | passou |
| Cópia apagada fora da pendência (A2) | `test_clone_apagado_nao_entra_na_pendencia` | clone limpo | passou |
| Só ignorado (A3) | `test_clone_preso_so_por_ignorado_recebe_a_que_o_mostra` | ignorado | passou |
| Os dois bits de marca | testes de `skip-worktree` e `assume-unchanged` | pasta com espaço | passou |
| Índice ilegível | sonda com o índice truncado | erro de leitura | passou: as duas linhas falham com `index file smaller than expected` |
| Sem marca | sonda limpo e modificado | sem marca | passou: o limpo é apagado; o modificado sai só com o status |

Sondas em cópias de brinquedo, com HOME temporário e `gh` falso; a limpeza não rodou sobre cópia real.

Caso do A4, no head e na base `001483881`: a cópia fica (rc=3), e o status sugerido imprime só `## melhoria/x...origin/melhoria/x`, com o arquivo `novo` no disco.

## Testes e vermelho antes do verde
`test_fechar_sem_merge_marcado` e `ComandoSugeridoSemMergeProtegido`: `Ran 9 tests`, `OK`.

```
vermelho: base=4a8124e89c9f head=885df3ce69a4 módulos=test_fechar_sem_merge_marcado (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v052-fechar-sem-merge-clone-marcado.md, docs/qa/, docs/reviews/, docs/security/ (os três pareceres)
test_assume_unchanged_em_pasta_com_espaco_sai_com_o_ls_files · H=ok · B=falha · prova (asserção)
test_cada_clone_e_julgado_pelo_indice_dele · H=ok · B=falha · prova (asserção)
test_clone_apagado_nao_entra_na_pendencia · H=ok · B=ok · não prova (passa na base)
test_clone_preso_so_por_ignorado_recebe_a_que_o_mostra · H=ok · B=falha · prova (asserção)
test_clone_sujo_comum_segue_com_o_status · H=ok · B=falha · prova (asserção)
test_marca_com_arquivo_novo_e_no_stage_sai_com_as_duas · H=ok · B=erro · prova (exceção)
test_skip_worktree_sai_com_o_ls_files · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=1; prova (asserção)=5; prova (exceção)=1
```

O que passa na base guarda o `continue`, que já existia; quem o prova é o mutante.

## Mutação
A do CI no head, nos dois check-runs `mutação (specs do diff)`: todos os mutantes morreram, 10 em `tests/mutantes/v052-fechar-comando-sugerido-protegido.json` e 7 em `tests/mutantes/v052-fechar-sem-merge-clone-marcado.json` (o da guarda do status com marca morreu por erro do teste, com o controle verde). `forge-mutante --cobertura` com base `001483881` e com base `4a8124e89`: rc=0. A suíte não rodou localmente.

## Fora do veredito
O corpo do PR 1819 ficou para trás: ainda diz que o clone marcado sai só com o `ls-files -v` e não cita o `--ignored` (dono: autor do PR).
