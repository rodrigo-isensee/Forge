---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-g2-c2-catraca
commit: 47fe547daf1869bb8de6d67f17f99ee983020194
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-03
---
# Review de devops: v049-g2-c2-catraca (PR 1160)

## Detalhes
Aprovado, revalidação do delta da volta E1.52 (cf9d92f7..47fe547d), por instância diferente da autora. O delta é um commit só em `tests/test_forge_vigia.py` (+16 linhas); `.github/` não mudou desde o parecer anterior (`forge-check parecer delta`: nenhum arquivo do domínio mudou). A aprovação anterior de `catraca.yml` (`ready_for_review` em `types`) segue valendo.

Custo de CI da exceção (`R-CUSTO`): o teste novo `test_c1_excecao_ready_for_review_so_na_catraca_leve` trava a exceção do C1 ao arquivo leve: só os jobs `conferencia` e `catraca`, `timeout-minutes` somando no máximo 15 (reais: 10 + 5), sem `uses:` (nenhum workflow reutilizável), `runs-on: ubuntu-26.04` fixo nos dois (runner padrão gratuito, sem runner pago ou maior) e `needs` só `[conferencia]`. Conferi no arquivo: `catraca.yml:33-34` e `:99-100` batem. O `ci.yml` pesado continua sem o gatilho (o loop C1 vale para ele). Rodada extra por `ready_for_review`: dois jobs de segundos (`catraca (conferência)` 56 s, `catraca` 3 s no CI do PR), repositório público, sem dinheiro. Se o arquivo ganhar job pesado, o teste quebra e a exceção cai: a proteção é por teste, não por texto.

Ferramentas: `actionlint` e `zizmor` ausentes na estação (achado do parecer; quem instala é `scripts/preparar-estacao.sh`); sem mudança de workflow no delta, nada novo a varrer.

- ci: 47fe547daf1869bb8de6d67f17f99ee983020194 verde via 1308c5ecda859df50a67b204055613bd6d47715b

O run do `47fe547d` foi cancelado pelo envio de outros pareceres (suíte 7/10 ficou pendente). O descendente `1308c5ec` difere do `47fe547d` só em `docs/qa/`, `docs/reviews/` e `docs/security/`; `gh pr checks 1160` nele: suíte 1/10 a 10/10, instalação, passos, verificações longas, `catraca (conferência)` e `catraca` verdes. Falham só `bateria` e `bateria (pareceres)`, que esperam os pareceres.
