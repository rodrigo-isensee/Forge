---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-solta-run
commit: 389e4629c66be680300a9c82d55cd2dd21756cea
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-26
---
# QA: v049, os registros de `.forge/run/` não seguram a cópia terminada (PR 1824, E1.4049)

Aprovado. O clone com worktree ligada de `gitdir` vazio ou ausente fica no head, e era apagado em `8451a40f`. Delta lido: `8451a40f..389e4629`.

- ci: 389e4629c66be680300a9c82d55cd2dd21756cea verde

Todos os checks do PR passaram, fora os de push na develop e a cobertura informativa, que são pulados.

## Achados
- A2 (recomendado) bin/forge-copia:1228 · Quem fica por arquivo novo ou ignorado recebe só a categoria "mudança ou arquivo novo (ou ignorado)", sem o nome do arquivo: não dá para saber se é autoria.jsonl, parecer ou trabalho. Já era assim na base.
- A4 (recomendado) bin/forge-copia:1287 · A recusa diz "confira os commits dessa worktree, tire o registro", sem mandar enviá-los. Tirado o registro sem salvar (gitdir vazio e ausente), o limpar apaga o clone com o commit dentro. Falta dizer: salve num ramo e envie antes de tirar.

## Worktree ligada com `gitdir` vazio ou ausente (`limpar`)
| Versão | vazio | ausente |
|---|---|---|
| base `fdbe6ab3` | fica (pelos registros em `.forge/run/`) | fica (idem) |
| `8451a40f` | apagado | apagado |
| head `389e4629` | fica, "registro de worktree ligada" | fica, idem |

Sondas extras no head:
- pasta da ligada apagada à mão: fica por "tem worktree ligada", como em `8451a40f`; depois de `git worktree prune`, sai;
- administração de worktree sem leitura: fica; com a permissão devolvida, sai.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Registro que o git não lista segura o clone | `test_s7_...`, `test_s8_...` e sonda | gitdir vazio, ausente, disco cheio | passou |
| `worktrees` link ou arquivo segura; vazia não | `test_worktrees_que_e_link_ou_arquivo_...` | link, arquivo, vazia | passou |
| Ligada removida sai | `test_clone_com_a_ligada_removida_sai` | não segurar demais | passou |
| Administração da worktree sem leitura segura | `test_s9_...` e sonda | permissão em `logs` e `logs/HEAD` | passou |
| `.git` que é link também é conferido | `test_git_que_e_link_...` | pasta do git fora da cópia | passou |
| Link sem alvo tem mensagem própria | `test_a5_...` e sonda | link quebrado | passou |

## Medida no brinquedo (`varrer --seco`)
Conjunto de 12: 2 limpas, 5 só com os seis registros, 3 também com parecer, 1 também com `autoria.jsonl`, 1 com mudança.

| Versão | Sairiam | Ficam |
|---|---|---|
| base `fdbe6ab3` | 2 | 10 |
| `8451a40f` | 7 | 5 |
| head `389e4629` | 7 | 5 |

## As mensagens novas ensinam o que fazer?
| Caso | Mensagem pede | Seguindo a instrução |
|---|---|---|
| registro de worktree ligada | conferir os commits, tirar o registro, repetir | com o commit salvo num ramo, fica por "commit fora da origem"; depois do push, sai. Sem salvar, ver A4 |
| link sem alvo no `.git` | apagar o link ou refazer o alvo | apagado o link, a cópia saiu |
| pasta que não abre na administração da worktree | devolver a permissão de leitura | saiu |

## Testes, vermelho e mutação
- Local, só o delta: `tests.test_forge_copia_gerados`, `Ran 23 tests`, `OK`.
- Vermelho antes do verde (rodado pelo QA):
```
vermelho: base=8451a40f4e02 head=389e4629c66b módulos=test_forge_copia_gerados (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v049-copia-solta-run.md, docs/qa/v049-copia-solta-run.md, docs/reviews/v049-copia-solta-run.md, docs/security/v049-copia-solta-run.md
mantidos no HEAD: tests/mutantes/v049-copia-solta-run-2.json, tests/mutantes/v049-copia-solta-run-3.json, tests/mutantes/v049-copia-solta-run-4.json, tests/test_forge_copia_gerados.py
WorktreeLigadaCalada.test_a5_link_sem_alvo_no_git_diz_que_e_link · H=ok · B=falha · prova (asserção)
WorktreeLigadaCalada.test_git_que_e_link_para_pasta_de_fora_tambem_e_conferido · H=ok · B=falha · prova (asserção)
WorktreeLigadaCalada.test_s7_move_sem_espaco_deixa_gitdir_vazio_e_o_clone_fica · H=ok · B=falha · prova (asserção)
WorktreeLigadaCalada.test_s8_gitdir_vazio_ou_ausente_segura_o_clone · H=ok · B=falha · prova (asserção)
WorktreeLigadaCalada.test_s9_administracao_da_worktree_sem_leitura_segura · H=ok · B=falha · prova (asserção)
WorktreeLigadaCalada.test_worktrees_que_e_link_ou_arquivo_segura_e_a_pasta_vazia_nao · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=17; prova (asserção)=6
```
- Os 17 que passam na base são os das voltas anteriores e o da ligada removida, guarda contra segurar demais.
- Mutação no CI do head, jobs `mutação (specs do diff)` das quatro specs de `tests/mutantes/v049-copia-solta-run*.json`: os 28 mutantes saíram `morreu`.
- `forge-mutante --cobertura --base 8451a40f`: as linhas 1198, 1210, 1276, 1280 e 1285 saem cobertas.

## Não verificado
- `varrer --entregues` não rodou; passa pela mesma `sujeira()`.
- Nenhuma cópia real foi limpa nem medida.
