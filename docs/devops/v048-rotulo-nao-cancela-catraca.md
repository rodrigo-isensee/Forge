---
tipo: revisao-devops
contrato: 1
pedido: v048
branch: melhoria/v048-rotulo-nao-cancela-catraca
commit: 55b771862a8be9c6a29df0af358dd49f3e1f6de6
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-02
---
# Review de devops: v048 rótulo não cancela a catraca

- ci: 55b771862a8be9c6a29df0af358dd49f3e1f6de6 verde

## Detalhes
Aprovado. Diff de `.github/workflows/catraca.yml` (código em b098de10; os commits depois só tocam `docs/`).

- Grupo `catraca-${{ github.ref }}`: em `pull_request` o ref é `refs/pull/<n>/merge`, então o grupo é um só por PR, sem colisão entre PRs.
- `cancel-in-progress: ${{ github.event.action != 'labeled' }}`: expressão booleana válida; só `labeled` espera na fila atrás da rodada em andamento. `unlabeled`, `edited`, push e demais eventos cancelam a rodada em andamento e a pendente, então a revogação do rótulo vence. O Actions mantém uma só rodada pendente por grupo, e a mais nova substitui a velha, o que preserva "decide o evento mais novo".
- Sem mudança de `permissions:` (`contents: read`), de gatilho, de segredo, de ação de terceiros nem de `timeout-minutes`. Nada escreve na `main` (`R-MAIN`); sem `continue-on-error` nem check desligado (`R-VERIFY`).
- Linha ci: todos os checks do PR 1133 no head 55b77186 estão `pass` (bateria em partes, suíte 1 a 10, instalação, teto de pulados, `catraca` e `catraca (conferência)`); `bateria (espera parecer)` e `bateria (pareceres)` também `pass`. Os `skipping` são jobs de push na `develop`, esperados em PR.
- Ferramentas: `actionlint` e `zizmor` ausentes nesta estação (não rodaram; quem instala é `scripts/preparar-estacao.sh`). A leitura manual do diff não achou o que elas costumam pegar neste trecho.

## Custo e rollback
Sem minutos novos além de uma rodada pendente de `labeled` na fila (R-CUSTO). Rollback: reverter o commit do workflow, voltando ao grupo antigo com `cancel-in-progress: true`; o catraca-por-rótulo volta a poder cancelar a rodada em andamento.
