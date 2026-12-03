---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-g2-c2-catraca
commit: cf9d92f79fc2a8c9deba7036a253126b151f00fb
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-03
---
# Review de devops: v049-g2-c2-catraca (PR 1160)

## Detalhes
Aprovado. O diff em `.github/` é uma palavra: `ready_for_review` entra em `on.pull_request.types` de `catraca.yml` (linha 8). Nenhuma permissão, ação, segredo ou entrada não confiável muda; as `permissions:` por job, o `concurrency` em série (`cancel-in-progress: false`) e o `timeout-minutes: 10` seguem como estavam. O `ci.yml` não ganha o gatilho, e o teste novo `CatracaNoReadyForReview` (tests/test_ci_workflow.py) protege os dois lados. O gatilho serve ao fluxo em que o PR fica em rascunho até os pareceres aprovarem: sem ele, a catraca não reavalia quando o PR sai do rascunho.

Ferramentas: `actionlint` e `zizmor` ausentes na estação (nenhuma checagem estática de workflow rodou aqui; quem instala é `scripts/preparar-estacao.sh`). A leitura do diff e o CI do head cobrem a mudança.

- ci: cf9d92f79fc2a8c9deba7036a253126b151f00fb verde

`gh pr checks 1160` no head: tudo verde, incluso a suíte 1/10 a 10/10 e `catraca (conferência)`. Ficam pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam este parecer e o rótulo do dono.

## Custo e rollback
Custo (`R-CUSTO`): uma rodada extra da catraca por transição de rascunho para pronto (job de cerca de 32 s mais o agregador de 3 s), em repositório público, sem dinheiro real. Nenhuma rodada do `ci.yml` pesado é acrescentada. Rollback: reverter a linha 8 de `catraca.yml`; a mudança em workflow protegido pede o rótulo `afrouxa-regra` do dono se a catraca o exigir.
