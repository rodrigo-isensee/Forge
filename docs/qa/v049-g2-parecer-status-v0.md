---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-g2-parecer-status-v0
commit: 1fb7724f99398e00153aaf0f9d2b657dfd5c2b79
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-18
---
# QA: v049-g2-parecer-status-v0 (E1.2810, PR 1582)

- ci: 1fb7724f99398e00153aaf0f9d2b657dfd5c2b79 verde

afrouxamento real: não. A regra nova (cada comentário vale para um status só) torna mais estrita a `conferir_publicacao` (tests/catraca.py) e o `vigentes` (bin/forge_pareceres.py); nenhum controle sai nem teto sobe. A única mudança em `bin/forge-testes` inclui o módulo novo no MAPA.

Escopo: diff inteiro contra a develop (base-sha 1e30b979): 2 arquivos de código, MAPA do forge-testes, 1 módulo de teste, 1 spec de mutantes, modelo de ameaças, fragmento de changelog.

## Achados

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1/S1 (CI): success regravado após failure não vale | NoCi.test_r12_status_regravado_apos_reprovado_nao_vale | status duplicado no mesmo comentário | passou (cai na base) |
| A1/S1 (local) | NaLeituraLocal.test_c0_status_regravado_apos_reprovado_nao_vale | idem, no `vigentes` | passou (cai na base) |
| Regravado noutro commit do PR | NaLeituraLocal.test_regravado_noutro_commit_do_pr_nao_vale; NoCi.test_regravado_noutro_commit_do_pr_nao_vale | outro commit | passou (o local cai na base; o do CI já era barrado pela origem, fixa que a regra nova não solta) |
| Publicação única vale | test_legitimo_publicacao_unica_vale (CI e local) | mínimo: 1 status | passou |
| Reprovado em X e aprovado no head vale | test_legitimo_reprovado_em_*_e_aprovado_no_head_vale | commits diferentes | passou |
| Mesmo texto republicado (comentário novo) vale | test_r12_mesmo_sha256_*, test_mesmo_texto_republicado_* | C12 | passou |
| Commit repetido em `commits` não duplica | NoCi.test_commit_repetido_na_lista_nao_duplica_o_status | contagem por id | passou |
| Status sem target_url / de outro contexto não conta | 3 testes (CI e local) | entrada fora da forma | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho origin/develop --modulos test_pareceres_status_replay`: `vermelho: base=1e30b979d42c head=1fb7724f9939`; revertidos à base: bin/forge_pareceres.py, tests/catraca.py e outros; `contagem: não prova (passa na base)=14; prova (asserção)=3`. O S1 falha na base e passa no head (NoCi.test_r12_status_regravado_apos_reprovado_nao_vale, NaLeituraLocal.test_c0_status_regravado_apos_reprovado_nao_vale, NaLeituraLocal.test_regravado_noutro_commit_do_pr_nao_vale). Os 14 restantes são de fluxo legítimo e controle (devem passar na base).

## Mutantes
`bin/forge-mutante tests/mutantes/v049-g2-parecer-status-replay.json` (spec 491767bb4ac1, rev=1fb7724f9939): M1..M7 todos `morreu` (M5, M6 e M7 por erro do teste declarado sob o mutante, com controle verde). Sobrevivente: 0. Cobertura (`--cobertura --base 1e30b979`): as 5 linhas de guarda mudadas (forge_pareceres.py:322, 336, 337; catraca.py:2482, 2483) têm mutante declarado.

## Cenários e resultado real
CI do PR no head: `gh pr checks 1582` com todos os checks verdes (suíte 10/10, instalação, mutação das specs do diff, teto de pulados, catraca (conferência)); pendente só `bateria (espera parecer)`, que espera este parecer. Janela de carga: load1/nproc 0.00 na segunda tentativa dos mutantes (a primeira recusou por carga 1.00, nada executou). Sem E2E de navegador nem acessibilidade: a mudança é de leitor de parecer, sem UI.
