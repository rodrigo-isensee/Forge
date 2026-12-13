---
tipo: revisao-devops
contrato: 1
pedido: release-0.49.7
branch: melhoria/v049-release-0497b
commit: 9b6240bee3c8fde651a97ab312e9874dd2ce6391
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-13
---
# Review de devops: leva da 0.49.7 contra a main

## Parecer
Aprovado. Sem achado.

- ci: 9b6240bee3c8fde651a97ab312e9874dd2ce6391 verde
- Leva `origin/main..9b6240be`: nenhuma mudança em `.github/`, `Dockerfile*`, `compose*`, `.devcontainer*` ou IaC. Sem catraca `afrouxa-regra` por workflow e sem envio de workflow pelo dono.
- Arquivos de entrega tocados: `scripts/jarvis` (laço supervisor no tmux: reabre só por sinal, teto de 3 em 30 min, log local sem saída do claude; `shellcheck` limpo) e `scripts/pesos-do-ci.py` (o módulo de pacote vale pelo último nome, só se único no plano; o filtro de fonte e de alfabeto segue igual).
- `hooks/segundo_plano.py` e fixtures: hook de conformidade, fora do meu escopo; sem efeito no pipeline.
- R-CUSTO: nenhum minuto, serviço ou recurso novo. R-MAIN, R-VERIFY: nada escreve na main nem pula check.
- Ferramentas: `actionlint` e `zizmor` ausentes no PATH, mas nenhum workflow mudou, então sem efeito nesta leva.

## Custo e rollback
Sem custo novo. Rollback: reverter os commits da leva ou reimplantar a release anterior.
