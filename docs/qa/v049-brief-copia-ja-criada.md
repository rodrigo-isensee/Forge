---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-brief-copia-ja-criada
commit: 17142de1ceafecdcf2ff3d296a829a9853a66366
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-06
---
# QA: v049 BRIEF-COPIA-JA-CRIADA, revalidação da volta 2 (PR 1272, head 17142de1, E1.713)

- ci: 17142de1ceafecdcf2ff3d296a829a9853a66366 verde

Revalidação só do delta `bcde4d64..17142de1` (`forge-check parecer delta`: `bin/forge-check`, `tests/test_forge_copia.py`, as duas specs de mutante). Parecer novo no head 17142de1; o parecer do 0e6da613 (reprovado, A1) julgou outro commit e não é reaberto. Sem especificação de UX.

## Critério → teste → resultado (só o delta)
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 do QA / S3 da segurança: pasta com gitfile para o `.git` do clone de outro agente não é a cópia do papel | `test_gitfile_para_o_git_de_outro_agente_nao_conta` | git-common-dir de outro repositório | passou; vermelho na base 0e6da613 |
| A1 do QA / S4: worktree do clone de outro agente não conta | `test_worktree_do_clone_de_outro_agente_nao_conta` | repositório dono da worktree | passou; vermelho na base |
| gitfile para a worktree de outro agente no repositório do pedido não conta | `test_gitfile_para_a_worktree_de_outro_agente_no_pedido_nao_conta` | worktree não registrada no topo | passou; vermelho na base |
| a pasta comum dentro de outro repositório segue recusada (M1 antigo, agora coberto por M15) | `test_pasta_comum_dentro_de_repositorio_na_branch_nao_conta` | topo da árvore | passou (controle) |

## Provas
- Vermelho antes do verde: `FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho 0e6da61307e2b41b9ebed6c9b16dc64fda11d62a --modulos test_forge_copia` · `vermelho: base=0e6da61307e2 head=17142de1ceaf módulos=test_forge_copia (restrito por --modulos)`; os três testes novos `H=ok · B=falha · prova (asserção)`; `contagem: não prova (passa na base)=135; prova (asserção)=3`, rc=0.
- Mutantes: `FORGE_SUITE_PROCS=1 bin/forge-mutante --processos 1 tests/mutantes/v049-brief-copia-ja-criada-2.json` · `rev=17142de1ceaf`; M9 `morreu` (`bin/forge-check:11202`), M10 e M11 `morreu` (`:11205`), M12 `morreu` (`:11182`), M13 `morreu` (`:11192`), M14 `morreu` (`:11196`), M15 `morreu` (`:11207`), rc=0, nenhum sobrevivente.
- Cobertura: `bin/forge-mutante --cobertura --base 0e6da61307e2b41b9ebed6c9b16dc64fda11d62a` · as linhas mudadas 11192, 11196 e 11207 têm mutante declarado (M13, M14, M15); nenhuma sem. O M1 da spec 1 foi retirado porque a linha dele (o `topo`) saiu do código, e o caso é guardado pelo M15.
- CI do head: `gh pr checks 1272` (run 47603274968, head 17142de1): suíte 10/10, instalação, teto de pulados, verificações longas e `catraca (conferência)` verdes; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendem, que esperam o parecer e o rótulo. Suíte inteira não rodada aqui (vale o CI).
