---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-volta-entrega-circular
commit: 48c5f6e3d493aba1b5692185df0519dc56fcd00a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-03
---
# QA: v049 VOLTA-ENTREGA-CIRCULAR (PR 1164)

- ci: 48c5f6e3d493aba1b5692185df0519dc56fcd00a verde
- suíte: 48c5f6e3d493aba1b5692185df0519dc56fcd00a rc=0 módulos=test_forge_check_volta

Escopo: `brief gerar --volta` aceita a branch sem entrega conferida só com parecer reprovado da mesma branch igual ao do último `parecer conferido` do Histórico; com entrega conferida nada muda. CI do head: `gh pr checks 1164` todo verde fora `bateria (espera parecer)` e `catraca`/`catraca (espera rótulo)`, que esperam o parecer e o rótulo (o merge os exige).

## Critério → teste → resultado
| Critério (ataque do corpo do PR) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 parecer forjado sem conferência | test_sem_parecer_conferido_recusa | sem linha `parecer conferido` | passou |
| A2 parecer editado após conferir | test_parecer_editado_depois_da_conferencia_recusa | blob diferente do conferido | passou |
| A3 parecer de outra branch | test_parecer_conferido_de_outra_branch_recusa | `branch:` diferente | passou |
| A4 parecer aprovado | test_parecer_conferido_aprovado_recusa | veredito não reprovado | passou |
| A5 arquivo estranho legitimado | test_reprovado_conferido_no_head_gera_a_volta_sem_entrega_conferida | linha `PREENCHER`, sem declarar sozinho | passou |
| A6 "já conferido" sem conferência | mesmo teste e test_sem_conferida_a_prova_da_entrega_parte_do_base_sha | `--desde <Base-sha>` | passou |
| Com entrega conferida, nada muda | testes herdados de test_volta_por_delta (CI, partes da suíte) | caminho `conferida` intocado | passou no CI |

## Vermelho antes do verde (`forge-testes --vermelho`)
`vermelho: base=7d375a54ed17 head=48c5f6e3d493 módulos=test_forge_check_volta`; reverteu bin/forge-check, bin/forge-testes e o fragmento; 6 testes `H=ok · B=falha · prova (asserção)`; `contagem: prova (asserção)=6`; rc=0.

## Mutação (`forge-mutante`, 2 specs, carga abaixo de 8)
`bin/forge-mutante --cobertura --base 7d375a54...`: as 5 linhas de guarda mudadas em bin/forge-check (5200, 5208, 5395, 5420, 5423) têm mutante declarado; sem linha descoberta.
`bin/forge-mutante tests/mutantes/v049-volta-entrega-circular.json tests/mutantes/v049-volta-entrega-circular-2.json`, rc=0:
VEC-M1 a VEC-M9 · morreu (M7 por erro do teste sob o mutante, controle verde). Nenhum sobrevivente.

## Cenários e resultado real
Revisão do diff: `reprovado_conferido_no_head` exige `parecer: reprovado`, `branch` igual e o commit do P igual ao último conferido ou blob trazido; `fora_do_brief` exclui pareceres dos portões e o já declarado. A mudança do mapa em bin/forge-testes inclui o módulo novo. Sem bug aberto.
