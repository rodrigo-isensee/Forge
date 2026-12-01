---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-agente-encerra
commit: ddc326518f78c4a6ef16e6547b540499cb7bb0f5
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 agente encerra na entrega conferida (AGENTE-ENCERRA-NA-ENTREGA, PR 1077, E14.880, 1ª rodada)

Diff contra a develop: `hooks/agentes.py` (encerrar_conferidos, historico_perdido, sessão no autor), `tests/test_agente_encerra.py` (19 testes), 4 specs de mutantes (28) e o M14 da spec v047-h2-autor-fica-2 (trecho único após o refactor do aviso).

- ci: ddc326518f78c4a6ef16e6547b540499cb7bb0f5 verde

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Conferida depois do selo passa o agente a parado (id, sessão, conferida) | `Encerra.test_conferida_depois_do_selo_passa_a_parado_com_id_sessao_e_conferida`, `test_o_disparo_encerra_antes_do_teto_e_grava_o_autor` | encerra antes do teto | passou |
| Conferida antes do selo, de commit da base, ou brief mudado depois da reserva não encerra | `test_conferida_antes_do_selo_nao_encerra`, `test_conferida_de_commit_da_base_nao_encerra`, `test_brief_mudado_depois_da_reserva_nao_encerra`, `test_selo_de_outro_brief_no_meio_nao_apaga_o_selo` | selo, base, sha256 | passou |
| Entrada fora da forma, sem id, sem escrita, sem brief ou pedido grande/não regular fica ativo sem erro | `test_campo_fora_da_forma_nao_vale`, `test_registro_sem_id_ou_sem_escrita_fica`, `test_sem_brief_sem_campo_ou_sem_branch_fica_sem_erro`, `test_pedido_fora_do_limite_ou_nao_regular_nao_le`, `test_formas_iguais_as_do_forge_check` | vazio, limite de 4 MiB | passou |
| Autor de outra sessão sai do aviso; sem sessão vale o histórico | `HistoricoPerdido.*` (3) | sessão ausente de um lado | passou |
| SubagentStop grava a sessão do autor | `SessaoDoAutor.*` (2) | sem session_id | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho origin/develop --modulos test_agente_encerra`: `vermelho: base=7cc653a3b1b7 head=ddc326518f78`, 19 testes, os 19 provam (15 API ausente, 2 asserção, 2 exceção), nenhum cai no HEAD.

## Mutantes
`bin/forge-mutante --cobertura --base 7cc653a3...`: toda condição mudada coberta por mutante declarado; só `hooks/agentes.py:738` isenta (condição inalterada, só moveu; o M9 da v047 a muta).
`bin/forge-mutante` nas 4 specs v048 (28 mutantes, `--processos 4`): M1 a M28 todos `morreu` (M16 e M19 por erro do teste sob o mutante com o controle verde, que a ferramenta conta como morte). Spec v047-h2-autor-fica-2 (M9 a M16, com o M14 editado) todos `morreu`; `tests.test_hooks_agentes_autor` 17 testes OK.
