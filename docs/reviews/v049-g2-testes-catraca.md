---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-g2-testes-catraca
commit: 36d92248d880faf63d85443a891d2d7aa6ec1be5
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-17
---
# Review: v049 (E1.2626, PR 1569)

## Sondas

## Parecer
Aprovado. Escopo (E1.2623): contra a base `f38d1d3f`, o diff tem só testes, fixtures e o fragmento: a classe nova `FiltrosSobreFixtures` e o `test_linha_teto_malformada_barra` em `tests/test_catraca.py`, 3 fixtures em `tests/fixtures/catraca-filtros/` e `changelog.d/v049-g2-testes-catraca.md`. `.github/workflows/catraca.yml`, `tests/catraca.py` e `bin/forge-check` ficam intocados, como o cartão pede. Sem código de produção (0 linhas para o H1), sem guarda mudada, sem mutante a declarar.

Os testes executam o jq tirado do `catraca.yml` sobre as fixtures, sem ler o texto do filtro. Rodados nesta revisão (`python3 -m unittest tests.test_catraca.FiltrosSobreFixtures tests.test_catraca.TamanhoNoTextoDoPr`): 14 OK no head. Mutantes aplicados à mão no `catraca.yml`, um por vez, todos mortos pela `FiltrosSobreFixtures`:
- `.id > $RUN_ID` trocado por `>=`, e a retirada de cada conjunção do `select` (`head_sha`, `event`, `head_branch`, `head_repository`);
- no jq do check `catraca`, `sort_by(.started_at)` retirado, `select(.app.slug == "github-actions")` trocado por `select(true)` e `"nenhum"` trocado por outro texto;
- no `if:` do passo do pr-texto, `github.base_ref == 'develop'` posto num `|| true` e depois retirado.

O teste do FORA_DA_ENTREGA prende de propósito o comportamento atual (filtro só pelo nome) e diz qual asserção inverte quando o filtro passar a olhar o workflow. O defeito de produção fica fora deste item, como o cartão manda, e o autor o registrou como melhoria vista para `docs/kanban/ideias.md` (Histórico do pedido, 2026-12-17 08:55).

CI do head, `gh pr checks 1569` no `36d92248`: suíte 10/10, bateria (passos, verificações longas, python 3.14, suíte verde), instalação, mutação (lista e specs do diff), teto de pulados, árvore provada, `catraca` e `catraca (conferência)` verdes; só `bateria (espera parecer)` pendente, que fica fora da prova (G3).

- ci: 36d92248d880faf63d85443a891d2d7aa6ec1be5 verde
