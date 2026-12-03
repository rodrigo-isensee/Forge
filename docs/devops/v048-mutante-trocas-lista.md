---
tipo: revisao-devops
contrato: 1
pedido: v048
branch: melhoria/v048-mutante-trocas-lista
commit: 3809089f73d147b33321584ad098a1a1ab40c702
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-03
---
# Parecer de devops: v048 (E14.1520, PR 1154, forge-mutante com trocas em lista)

## Gatilho
Classe C: `bin/forge-mutante` (controle da fábrica, usado pela catraca e pela cobertura de guardas). O diff não toca `.github/`, `Dockerfile*`, `compose*` nem IaC.

## Escopo lido
Diff `8adc3059..3809089f` de `bin/forge-mutante` (`por_que_nao_cobre`, `por_que_a_troca_nao_cobre`, `casa`), o fragmento `changelog.d/` e os ajustes de specs em `tests/mutantes/`.

## Análise
- Pipeline: nenhuma mudança em workflow, permissões, ações, cache ou custo; `R-CUSTO` e `R-MAIN` não são tocadas.
- Entrega: a correção tira o `AttributeError` que derrubava a catraca com mutante de `de`/`para` em lista; `trocas()` devolve `[]` na forma inválida e a cobertura falha fechada (não cobre).
- Rollback: reverter o commit basta; o script não tem estado nem migração.
- Mutante da spec do item e suíte local: não rodados, por ordem do dono (trabalho leve); vale o CI do head.

## CI
- ci: 3809089f73d147b33321584ad098a1a1ab40c702 verde via f0b86b1d2824885a2fd28a53ee6916432cdebfd7

O run do `3809089f` foi cancelado pelos envios dos pareceres seguintes; o descendente `f0b86b1d` difere dele só em `docs/reviews/`, `docs/qa/` e `docs/security/`, e tem todos os checks concluídos e verdes (suíte 1 a 10, instalação, catraca, bateria).
