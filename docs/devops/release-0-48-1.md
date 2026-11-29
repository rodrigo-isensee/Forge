---
tipo: revisao-devops
contrato: 1
pedido: release-0.48.1
branch: melhoria/marca-0.48.1
commit: 78bc920077189e83976029d726aa328073855636
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-11-28
---
# Review de devops: release-0.48.1

- ci: 78bc920077189e83976029d726aa328073855636 verde via 0aa5d7f9ddf53063714a9ec1a4f449981f642f2d

## Achados
- A1 (recomendado) scripts/preparar-estacao.sh:1 · actionlint e zizmor ausentes na estação deste review: o workflow da leva (catraca.yml) não passou por eles aqui; conferir que o CI ou a estação os rodam.

## Detalhes
Aprovado. A leva toca `.github/` só em `.github/workflows/catraca.yml` (#977): `permissions: {}` no job agregador, que só lê `needs` (menor privilégio, melhora). Nenhum Dockerfile, compose ou IaC na leva. `runs-on` segue `ubuntu-26.04` (runner gratuito), sem serviço, cache ou artefato novo: sem custo (`R-CUSTO`). Nomes de jobs não mudaram; os checks exigidos pelo ruleset (homolog: bateria, catraca, bateria (python 3.14); main: os mesmos) existem e passam no PR 989. Delta entre o Revisar-sha e o head 0aa5d7f9 só em docs/reviews, docs/qa e docs/security. shellcheck em scripts/preparar-estacao.sh: rc 0. actionlint e zizmor não estão instalados aqui (A1).

## Custo e rollback
Sem minutos novos além da bateria existente; sem recurso pago. Volta: reverter o commit da marca (a mudança de workflow é uma linha de permissões).
