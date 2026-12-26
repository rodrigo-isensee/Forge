---
tipo: revisao-devops
contrato: 1
pedido: v052
branch: melhoria/v052-obsoletas-parecer
commit: ef4a4e88cfb50e49de2981842ec1b8c27c504bb4
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-24
---
# Review de devops: v052 E900.17 (PR 1735)

- ci: ef4a4e88cfb50e49de2981842ec1b8c27c504bb4 verde

## Achados
- A1 (recomendado) .github/workflows/ci.yml:36 · o comentário ainda diz que só docs/reviews/, docs/qa/ ou docs/security/ deixam de cancelar; falta o parecer de devops da branch. Acertar no próximo toque no arquivo.
- A2 (recomendado) .github/workflows/obsoletas.yml:42 · actionlint e zizmor não estão instalados nesta estação, então o workflow alterado não passou por eles; instalar por scripts/preparar-estacao.sh.

## Detalhes
Aprovado. O diff de `.github/` muda o comentário de cabeçalho e uma alternativa do `case` em `obsoletas.yml`.

- **Gatilho, permissões e forma:** iguais. Seguem `pull_request` (`opened`, `synchronize`, `reopened`), `permissions` do topo `contents: read`, job com `actions: write` e `contents: read`, filtro de repositório do próprio dono, `timeout-minutes: 3` e entrada só por `env`. Nenhuma expressão nova no `run:`.
- **Ramo com barra:** `${HEAD_REF##*/}` deixa o último segmento (`melhoria/v052-obsoletas-parecer` vira `v052-obsoletas-parecer`). O trecho fica entre aspas no padrão do `case`, portanto vale como texto literal.
- **PR de outro ramo:** o parecer de devops com nome diferente do ramo conta como documento e cancela os runs anteriores, como antes. A listagem dos runs continua filtrada pela branch do PR, então runs de outro ramo não são tocados.
- **Nome pelo id do pedido:** um parecer gravado como `docs/devops/<id>.md`, diferente do último segmento do ramo, também cancela. É o lado seguro (comportamento anterior) e o nome pelo ramo é o usado nas entregas recentes da `develop`.
- **Se o job falhar:** ele não é check exigido nem entra em agregador, e não bloqueia o merge. Falha na comparação dos commits cai no ramo que cancela. Falha na listagem dos runs ou estouro do tempo deixa os runs anteriores em andamento: custa minutos, sem mudar o resultado dos checks do head novo. `gh run cancel` de run já terminado só imprime o aviso.
- **Afrouxamento real: não.** Nenhum check, permissão ou exigência muda; um envio só com o parecer de devops da branch deixa de interromper testes do commit anterior. O rótulo do dono é pedido porque o arquivo é protegido.
- **Modelo de projeto:** `templates/projeto/.github/workflows/` não tem `obsoletas.yml`; não há cópia a acompanhar.

Ferramentas: `tests.test_obsoletas_parecer` e `tests.test_ci_nao_cancela_parecer` (11 testes, OK); a spec `tests/mutantes/v052-obsoletas-parecer.json` passou no job de mutação do CI. `actionlint` e `zizmor` ausentes (A2).

## Custo e rollback
Sem recurso, runner, cache ou artefato novo (`R-CUSTO`). Tende a gastar menos minutos: a rodada em andamento deixa de ser cancelada e refeita por um envio só com o parecer de devops. Volta: reverter o commit `ef4a4e88c`; não há estado nem migração.
