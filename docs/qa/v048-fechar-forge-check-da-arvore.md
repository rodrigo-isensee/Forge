---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-forge-check-da-arvore
commit: 64aa84357a55ec4324ef973e5d452fdaf115b1ee
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: v048 (FECHAR-USA-FORGE-CHECK-DA-ARVORE), volta 1, delta 6037cc12..64aa8435

Reprovado por um teste estrutural vermelho no CI do head. A segurança da volta 1 (A1 blob, A2 link do próprio script, A3 ao lado que é link) está provada pelos testes e mutantes.

- ci: 64aa84357a55ec4324ef973e5d452fdaf115b1ee falha: `suíte (python 3.12, parte 1/5)` vermelha (run 46196273137); partes 2 a 5, 3.14, verificações longas, instalação e catraca verdes.

## Achados
- A1 (bloqueante) tests/test_fechar_check_da_arvore.py:3 · o docstring cita `bin/forge-check` e o módulo passa a usar o forge-check, mas falta no mapa FORGE_CHECK: `test_testes_tocados.MapaDoForgeCheck.test_mapa_lista_todo_modulo_que_usa_o_forge_check` cai (reproduzido local). Listar o módulo no mapa; rodar esse teste antes do push.

## Delta lido e provas
- Código: bin/forge-fechar (ao lado sem ser link e com o mesmo blob de refs/remotes/origin/develop:bin/forge-check; link do próprio script seguido; relativo resolvido a partir da pasta do link); 13 testes; mixin `AmbienteFechar`; FCA-M1..M10.
- Local: `test_fechar` e `test_fechar_check_da_arvore`: 128 testes, OK.
- Vermelho: `vermelho: base=6037cc12839f head=64aa84357a55`; prova (asserção)=5 (blob alterado, develop sem forge-check, script por link absoluto, link relativo, ao lado que é link); 8 passam na base (já cobertos na volta 0 ou comportamento anterior).
- Mutantes: `forge-mutante` nas duas specs, `rev=64aa84357a55`: FCA-M1..M10 morreram (linhas 247, 249, 269, 478, 481, 482, 484, 486). Cada linha de guarda mudada tem mutante.
- A1 da volta 0 (testes de link): resolvido.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| ao lado alterado sem commit é recusado | test_s1_ao_lado_alterado_sem_commit_e_recusado_antes_do_passo_1 | blob diferente | passou (vermelho na base) |
| develop sem bin/forge-check recusa | test_develop_sem_forge_check_recusa_o_ao_lado | ref ausente | passou (vermelho na base) |
| script chamado por link | test_s2_chamado_por_link_usa_o_forge_check_da_arvore_do_script | link absoluto | passou (vermelho na base) |
| link relativo | test_s2_link_relativo_tambem_chega_a_arvore_do_script | dois níveis | passou (vermelho na base) |
| ao lado é link | test_s3_ao_lado_que_e_link_para_fora_e_recusado_com_o_alvo_no_log | alvo no log | passou (vermelho na base) |
| demais (executável, 0644, pasta, ausente, link quebrado, modo de teste, sem PATH) | 8 testes | n/a | passou |
