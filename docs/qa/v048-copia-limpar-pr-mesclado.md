---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-copia-limpar-pr-mesclado
commit: f31f5910ef1475df6e0798b71607867df7c0cb6f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048-copia-limpar-pr-mesclado (PR #1004, E14.319)

- ci: f31f5910ef1475df6e0798b71607867df7c0cb6f verde

## Critério → teste → resultado
Obrigação: COPIA-LIMPAR-PR-MESCLADO (docstring de `bin/forge-copia`; sem especificação de UX).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Branch remota apagada, commit contido no head de PR mesclado: limpar apaga | `Limpar.test_clone_contido_no_pr_mesclado_e_apagado` | squash/rebase deixa o commit fora das refs | passou; cai na base |
| Vários PRs mesclados: vale o que contém o HEAD | `Limpar.test_o_pr_mesclado_que_nao_contem_o_head_nao_vale` | PR que não contém o HEAD | passou; cai na base |
| Commit além do PR fica | `Limpar.test_commit_alem_do_pr_mesclado_fica` | um commit além do head do PR | passou |
| Mudança não salva fica | `Limpar.test_mudanca_nao_salva_com_pr_mesclado_fica` | arquivo novo | passou |
| PR de fork fica | `Limpar.test_pr_mesclado_de_fork_nao_vale` | isCrossRepository=true | passou |
| PR listado sem ref no origin fica, sem quebrar | `Limpar.test_pr_mesclado_sem_o_ref_no_origin_fica` | ref ausente | passou |
| Branch remota existente: regra de sempre | `Limpar.test_com_a_branch_remota_viva_vale_a_regra_de_sempre` | remota viva | passou |

## Cenários e resultado real
Vermelho antes do verde (`bin/forge-testes --vermelho origin/develop --modulos test_forge_copia`):

```
vermelho: base=1bc336800b4f head=f31f5910ef14 módulos=test_forge_copia (restrito por --modulos)
tests.test_forge_copia.Limpar.test_clone_contido_no_pr_mesclado_e_apagado · H=ok · B=falha · prova (asserção)
tests.test_forge_copia.Limpar.test_o_pr_mesclado_que_nao_contem_o_head_nao_vale · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=109; prova (asserção)=2
```
Os 5 demais testes novos passam na base por desenho: guardam as recusas que a mudança não pode afrouxar; a prova deles é o mutante (M2, M3, M4, M6, M7), não o vermelho.

Mutantes (`bin/forge-mutante tests/mutantes/v048-copia-limpar-pr-mesclado.json`, rc 0): M1 a M7 morreram (bin/forge-copia:302, 302, 277, 282, 287, 285, 304). `--cobertura --base 1bc336800b4f`: toda condição mudada (linhas 277, 282, 285, 287, 302, 304) tem mutante declarado.

CI do head: todos os checks concluídos e verdes no sha (sem pendente nem falha).
