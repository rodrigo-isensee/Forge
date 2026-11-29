---
tipo: revisao-devops
contrato: 1
pedido: v048
branch: melhoria/v048-catraca-agregador-permissoes
commit: c58a527fb5d61553b7f65987de1304abd418da77
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-11-28
---
# Parecer de devops: v048 (#977, CATRACA-AGREGADOR-PERMISSOES, E14.53)

Gatilho: `.github/workflows/catraca.yml`. Diff `4222d7ee..c58a527f`: no workflow, só 2 linhas (comentário e `permissions: {}`) no job `catraca`; mais o teste em `tests/test_ci_local.py` e o fragmento de changelog.

## Conferido
- `.github/workflows/catraca.yml:75-76`: `permissions: {}` próprio no agregador. Antes herdava o `contents: read` do topo (linha 10); agora fica sem token de escopo algum (menor privilégio).
- Pipeline igual: o único passo do agregador lê `needs.conferencia.result` por `env:` (`CONFERENCIA`) e compara com `success`; não faz checkout, não usa `GITHUB_TOKEN` nem API. Veredito, `needs`, `if: always()`, nome com sufixo, `timeout-minutes` e `runs-on` intactos. O job `conferencia` (que usa a API e o checkout) não mudou e mantém as permissões próprias.
- Teste novo (`tests/test_ci_local.py`, `test_agregador_da_catraca_tem_permissions_vazio_proprio`) trava a linha no cabeçalho do job.
- `actionlint` ausente nesta estação (`command not found`): achado de ferramenta, quem instala é `scripts/preparar-estacao.sh`; o CI e o validador de YAML da suíte cobrem a sintaxe e passaram.
- R-MAIN, R-CUSTO, R-VERIFY: nada escreve na `main`, sem custo novo, sem `continue-on-error` nem check desligado.
- CI do Revisar-sha (check-runs de c58a527f): suíte 1 a 5/5, teto de pulados, bateria (passos, pareceres, python 3.14, verificações longas, espera parecer), instalação e "árvore já provada" verdes. `catraca` e `catraca (conferência)` vermelhos por desenho: mudança em arquivo protegido de `.github/workflows/` espera o rótulo `afrouxa-regra` do dono (R-CONFORMIDADE); não é defeito do diff.
- ci: c58a527fb5d61553b7f65987de1304abd418da77 verde

## Pendência para o merge
O rótulo `afrouxa-regra` do dono, aplicado depois do último push (avise o `tech-lead`).
