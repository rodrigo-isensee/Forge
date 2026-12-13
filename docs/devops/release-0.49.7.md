---
tipo: revisao-devops
contrato: 1
pedido: release-0.49.7
branch: melhoria/v049-release-0497b
commit: 518092b0f86d2e1a3e4f60a15d1448ab36761e3a
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-13
---
# Review de devops: leva da 0.49.7 contra a main

## Parecer
Aprovado. Sem achado.

- ci: 518092b0f86d2e1a3e4f60a15d1448ab36761e3a verde
- Revalidação (só o delta, `forge-check parecer delta`): de 9b6240be a 518092b0 mudaram só `CHANGELOG.md` (fragmento do PR 1424 juntado, 21 itens) e `changelog.d/v049-ritmo-aviso-limite.md` (apagado), ambos fora do domínio de devops; nenhum arquivo do domínio mudou, o parecer anterior segue valendo.
- Leva `origin/main..9b6240be`: nenhuma mudança em `.github/`, `Dockerfile*`, `compose*`, `.devcontainer*` ou IaC. Sem catraca `afrouxa-regra` por workflow e sem envio de workflow pelo dono.
- Arquivos de entrega tocados: `scripts/jarvis` (laço supervisor no tmux: reabre só por sinal, teto de 3 em 30 min, log local sem saída do claude; `shellcheck` limpo) e `scripts/pesos-do-ci.py` (o módulo de pacote vale pelo último nome, só se único no plano; o filtro de fonte e de alfabeto segue igual).
- `hooks/segundo_plano.py` e fixtures: hook de conformidade, fora do meu escopo; sem efeito no pipeline.
- R-CUSTO: nenhum minuto, serviço ou recurso novo. R-MAIN, R-VERIFY: nada escreve na main nem pula check.
- Ferramentas: `actionlint` e `zizmor` ausentes no PATH, mas nenhum workflow mudou, então sem efeito nesta leva.

## Custo e rollback
Sem custo novo. Rollback: reverter os commits da leva ou reimplantar a release anterior.
