---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-conflito
commit: 099c856076ec571eaf6a6e87f4ee52a6895e1184
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049-abrir-pr-conflito (E1.869)

- ci: 099c856076ec571eaf6a6e87f4ee52a6895e1184 verde

`gh pr checks 1301` no head: todos os checks concluídos passam (suíte 1/10 a 10/10, catraca, instalação, teto de pulados); só `bateria (espera parecer)` pendente, que espera este parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Conflito com a base não cria o PR e lista até 5 arquivos | `ConflitoComABase.test_branch_em_conflito_sai_1_com_os_arquivos_e_sem_gh` | rc 1 com árvore | passou (cai na base 399f3d81) |
| git que falha (rc 129, rc 1 sem árvore) vira "não consegui provar", sem afirmar conflito | `test_merge_tree_que_falha_nao_vira_conflito_e_nao_abre` | objeto inválido, rc 129 | passou (cai na base) |
| Nome com controle sai sem controle; mais de 5 vira "e mais N" | `test_nomes_sem_controle_e_cortados_em_5` | controle, 5 e 6 arquivos | passou (cai na base) |
| Base andada sem conflito abre o rascunho | `test_base_andada_sem_conflito_abre_o_rascunho` | rc 0 | passou |
| Base começando por traço não vira opção | `test_base_que_comeca_por_traco_nao_vira_opcao` | `--end-of-options` | passou |
| Mutante e catraca seguem na frente do conflito | `test_mutante_e_catraca_seguem_na_frente_do_conflito` | ordem | passou (erro na base) |

## Cenários e resultado real
- `python3 -m unittest tests.test_forge_abrir_pr.ConflitoComABase`: 6 testes, OK.
- Vermelho (`bin/forge-testes --vermelho 399f3d81 --modulos test_forge_abrir_pr`, rc 0): `vermelho: base=399f3d816b58 head=099c856076ec módulos=test_forge_abrir_pr`; provam 4 (3 por asserção, 1 por exceção); os 2 que passam na base (sem conflito, base com traço) guardam o caminho feliz e a borda de opção, comportamento que a base já tinha.
- Mutação (`bin/forge-mutante tests/mutantes/v049-abrir-pr-conflito.json`): M1 a M8 morreram, nenhum sobrevivente. `--cobertura --base 399f3d81`: as linhas de guarda mudadas (107, 109, 111, 112 e o main) têm mutante declarado.
