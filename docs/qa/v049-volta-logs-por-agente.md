---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-volta-logs-por-agente
commit: 117e075ab0d2d0599e78c3145e932e362840ce35
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: v049 (BRIEF-VOLTA-LOGS-DE-NOME-COMUM, PR 1345)

Etapa E1.1093, brief v049-qa-engineer-254, head 117e075a, base 272ca1f1. Primeira rodada. Cópia própria `/root/.forge-contrib/wt/v049-volta-logs-por-agente-qa-engineer` (o head da branch, 8ab88dff, difere de 117e075a só em `docs/reviews/`). Todos os testes com `FORGE_SUITE_PROCS=1`, um por vez.

- ci: 117e075ab0d2d0599e78c3145e932e362840ce35 verde

`gh pr checks 1345`: tudo verde fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam este parecer e o rótulo do dono. Os runs `CI` do 117e075a e do 8ab88dff terminaram em sucesso.

## Afrouxa regra? Não
O diff toca `bin/forge-check`, `tests/`, `changelog.d/` e `tests/mutantes/`. `git diff 272ca1f1 HEAD -- hooks .githooks tests/config.json docs/regras tests/catraca.py` vem vazio. As checagens EJ 88, EJ 96 e `TMP_PROPRIO` (bin/forge-check:10542 e 10553-10594) ficam como estavam; o gerador é que passa a escrever caminho que elas aceitam, e os testes de conferência exigem rc=0 nelas sem exceção nova. O rótulo do dono é pedido só por tocar `bin/forge-check`.

## Critério → teste → resultado
| Critério (E1.1090) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A volta usa `provas_do_pq(pedido, branch, papel)`, sem `${` | `test_tmpdir_seguro_da_logs_por_pedido_branch_e_papel`; `test_gera_blocos_copiados_decisoes_achados_e_prova` (ajustado) | `${` ausente; pasta idêntica nos dois logs | passou |
| Papéis diferentes, logs diferentes | `test_papeis_diferentes_tem_logs_diferentes` | 4 caminhos distintos | passou |
| Papel fora da forma vira `autor` | `test_papel_fora_da_forma_vira_autor` | papel inválido | passou |
| TMPDIR fora da forma (vazio, relativo, `$(id)`) cai em /tmp | `test_tmpdir_fora_da_forma_cai_no_tmp` | vazio, relativo, injeção | passou |
| Entregar nomeia os logs e a conferência aceita (EJ 96) | `test_entregar_cria_os_logs_e_a_conferencia_aceita` | subpasta da sessão (`claude-`) | passou |
| Subpasta comum de /tmp sem pedido vai a /tmp; com o pedido no nome, fica | `test_subpasta_comum_de_tmp_cai_no_tmp_e_a_conferencia_aceita` | `/tmp/comum-teste/p1` e `/tmp/pedido-sintetico-x` | passou |
| EJ 88 e EJ 96 intactas | diff vazio em hooks/config/regras + conferência rc=0 | n/a | passou |

## Provas rodadas
- `python3 -m unittest tests.test_rascunho_por_agente`: 10 testes, OK em 6,9 s.
- `python3 -m unittest tests.test_volta_por_delta`: 117 testes, OK em 88,2 s.
- Vermelho: `bin/forge-testes --vermelho 272ca1f1 --modulos test_rascunho_por_agente,test_volta_por_delta` saiu 0; abre com `vermelho: base=272ca1f19993 head=8ab88dff4ef6 módulos=test_rascunho_por_agente,test_volta_por_delta` e reverteu à base `bin/forge-check`, o fragmento e o review. Os 6 testes de `VoltaPorAgente` dão `H=ok · B=falha · prova (asserção)`; nenhum cai no HEAD. O módulo `test_volta_por_delta` traz o teste ajustado; os demais testes preexistentes são "não prova (passa na base)", esperado.
- Mutantes: `bin/forge-mutante tests/mutantes/v049-volta-logs-por-agente.json --processos 1`, rc=0:
  ```
  forge-mutante: pedido=v049-volta-logs-por-agente rev=8ab88dff4ef6 spec=eed4061bcaaa11637f9b26888ef1e1c6f3e09ecf2fafe17c138839e7c76cde13
  M1 · morreu · bin/forge-check:5685
  M2 · morreu · bin/forge-check:5685
  M3 · morreu · bin/forge-check:5686
  M4 · morreu · bin/forge-check:10983
  ```
- Cobertura: `bin/forge-mutante --cobertura --base 272ca1f1` lista só `bin/forge-check:5686` (M3) e `:10983` (M4), ambas declaradas; nenhuma condição do diff sem mutante.

## Cenários e resultado real
Sem defeito provado. Sem bug aberto, sem skip. A suíte inteira roda só no CI do PR.
