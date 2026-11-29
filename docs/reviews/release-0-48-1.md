---
tipo: review
contrato: 1
pedido: release-0.48.1
branch: melhoria/marca-0.48.1
commit: 78bc920077189e83976029d726aa328073855636
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: release-0.48.1

Review da leva da 0.48.1 contra a main (`origin/main..78bc9200`, E2.1), no domínio do tech-lead: composição da leva, marca da versão, CHANGELOG, caminho da promoção e custo (`R-REVIEW`, `R-FLUXO`, `R-CUSTO`). O código de cada item já passou pelos portões do próprio PR (pedido v048); este parecer não os refaz.

## O que foi conferido
- ci: 78bc920077189e83976029d726aa328073855636 verde
- Composição: a main (74eed9a7, v0.48.0) é ancestral do Revisar-sha; o first-parent de `origin/main..9aace7c8` (ponta da develop) é só merge de PR. São 30 PRs, todos `MERGED` na develop: #940, #944, #947, #952, #956, #957, #958, #959, #960, #962, #963, #964, #965, #967, #968, #969, #970, #971, #973, #974, #975, #977, #979, #980, #981, #982, #983, #984, #985, #986.
- Nada fora dos PRs aprovados: `git diff 9aace7c8 78bc9200` toca só `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` (0.48.0 → 0.48.1), `CHANGELOG.md` (+36), os 30 fragmentos apagados de `changelog.d/` (fica o README) e os três pareceres da marca em `docs/reviews/`, `docs/qa/` e `docs/security/`. O merge 51850bed só trouxe a develop.
- CHANGELOG fiel: a seção `[0.48.1] - 2026-11-29` tem 31 linhas, e cada linha de cada um dos 30 fragmentos aparece nela, igual (o `v048-afetados-catraca-custo.md` tem 2 linhas, do #960). A data vem do relógio em UTC (já era 29/11 em UTC quando o commit foi feito); `[Não publicado]` ficou vazio. As duas versões do manifesto batem com o CHANGELOG.
- Regras afrouxadas (para o PR da main): dez PRs têm o rótulo `afrouxa-regra`: #940, #944, #947, #952, #964, #969, #971, #977, #982, #984. O afrouxamento real está só no #984 (o conferente lê `git branch -a` e `--show-current`), pela decisão do dono de 14/11 (Q1); nos outros o rótulo é cautela de arquivo protegido.
- Caminho da promoção: os rulesets exigem `bateria`, `catraca` e `bateria (python 3.14)` na homolog e na main. Os três estão verdes no Revisar-sha e no head 0aa5d7f9 do #989, com `instalação (python 3.14)` (ponta a ponta) e as 5 partes da suíte também verdes. Na leva, os gatilhos de `ci.yml` e `catraca.yml` não mudam; a única mudança em `.github/` é `permissions: {}` no job agregador da catraca (#977), que só reduz privilégio.
- `R-CUSTO`: o diff da leva fora de `docs/`, `tests/` e `changelog.d/` não chama API paga nem serviço cobrado. As mudanças em `.devcontainer/devcontainer.json` e `scripts/preparar-estacao.sh` (#965) só mexem em PATH, mensagens e no `&&` do `mktemp`; o clone continua sendo da main pública, sem credencial.

## Parecer
Aprovado. A leva tem exatamente os 30 PRs aprovados da develop mais a marca. O CHANGELOG reproduz os 30 fragmentos sem perder nem acrescentar nada, a versão é a mesma nos dois manifestos, os checks que os rulesets da homolog e da main exigem estão verdes, e nada consome dinheiro.
