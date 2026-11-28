---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-catraca-agregador-permissoes
commit: c58a527fb5d61553b7f65987de1304abd418da77
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: v048 catraca agregador permissões (E14.53, etapa E14.66)

- ci: c58a527fb5d61553b7f65987de1304abd418da77 verde

## Achados
- A1 (recomendado) .github/workflows/catraca.yml:76 · O PR muda workflow de controle sem `[afrouxa-regra` no título: a catraca fica vermelha em vez de amarela (R-CONFORMIDADE). O dono precisa do rótulo depois do último push antes do merge.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E14.53: job agregador catraca com `permissions: {}` próprio | tests.test_ci_local.EsperaAmarelaNosWorkflows.test_agregador_da_catraca_tem_permissions_vazio_proprio | só o cabeçalho do job catraca (antes de `steps:`); o permissions do topo e o da conferencia não valem | passou |

## Cenários e resultado real
- Diff: catraca.yml (+2), tests/test_ci_local.py (+8), fragmento de changelog. O agregador só faz echo e compara o resultado de needs.conferencia, sem usar token.
- Vermelho: `bin/forge-testes --vermelho 4222d7ee29b0ff4d043af25f2557624d33278e59 --modulos test_ci_local` → `vermelho: base=4222d7ee29b0 head=c58a527fb5d6`; teste novo `H=ok · B=falha · prova (asserção)`; contagem: não prova (passa na base)=77; prova (asserção)=1. Rc 0.
- Mutante (retirar a linha, que é a base): o teste cai.
- `python3 -m unittest tests.test_ci_local.EsperaAmarelaNosWorkflows`: 4 testes, OK.
- CI do head (gh pr checks): suíte 1 a 5 de 5, teto de pulados, bateria (passos, python 3.14, verificações longas, pareceres), instalação e árvore já provada verdes. catraca e catraca (conferência) em falha, só por falta do rótulo do dono (A1).
