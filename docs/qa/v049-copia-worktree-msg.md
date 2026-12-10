---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-worktree-msg
commit: 42f26450ef8962baeec1edc1e8daf8fa0542cb52
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: v049 (PR 1327, mensagem da worktree, E1.1004)

1ª rodada, head 42f26450 (cartão FORGE-COPIA-BRANCH-JA-EXISTE-APAGA-COPIA, I-247). Li o diff contra a develop: 7 linhas em `bin/forge-copia`, uma linha no MAPA de `bin/forge-testes`, teste e spec de mutantes novos.

- ci: 42f26450ef8962baeec1edc1e8daf8fa0542cb52 verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| update-ref falha e a branch não existe: mensagem manda usar `forge-copia clone`, rc 1 | `test_update_ref_recusado_sem_a_branch_manda_usar_o_clone` | branch ausente | passou (vermelho na base) |
| branch que existe: mensagem de hoje, rc 1 | `test_branch_que_existe_de_fato_segue_com_a_mensagem_de_hoje` | branch presente | passou (guarda de regressão; verde na base por desenho, morto por M2) |
| mapa do `forge-testes` roda o teste novo ao tocar `bin/forge-copia` | linha do MAPA | `n/a` | conferida no diff |

## Cenários e resultado real
- Vermelho: `vermelho: base=cb5bf17b8709 head=42f26450ef89`; revertidos `bin/forge-copia`, `bin/forge-testes`, changelog; o teste da mensagem nova falha na base (prova, asserção); o da mensagem antiga passa na base (esperado: guarda de comportamento preservado).
- Mutantes (`bin/forge-mutante tests/mutantes/v049-copia-worktree-msg.json`): `M1 · morreu · bin/forge-copia:249`, `M2 · morreu · bin/forge-copia:249`. `--cobertura --base cb5bf17b`: `coberta · bin/forge-copia:249 · M1, M2`; única condição mudada, coberta.
- Testes afetados, um por vez, FORGE_SUITE_PROCS=1: `test_forge_copia_worktree_msg` 2 testes, OK.
- Conflito do MAPA com o PR 1325: `git merge-tree --write-tree origin/pr1325 HEAD` sem conflito (linhas diferentes do MAPA: `bin/forge-copia` aqui, `bin/forge-testes` lá).
- Ordem: o PR só entra depois da 0.49.3 na main (restrição do brief), fora do domínio do QA.
