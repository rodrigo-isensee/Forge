---
tipo: review
contrato: 1
pedido: release-0.48.1
branch: melhoria/marca-0.48.1-anexo-972
commit: aa35164c7daa9e182070876acd3a98c82c07a31b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: release-0.48.1

Review da leva da 0.48.1 contra a main (`origin/main..78bc9200`, E2.1), no domínio do tech-lead: composição da leva, marca da versão, CHANGELOG, caminho da promoção e custo (`R-REVIEW`, `R-FLUXO`, `R-CUSTO`). O código de cada item já passou pelos portões do próprio PR (pedido v048); este parecer não os refaz.

## O que foi conferido
- CI da 1.ª rodada: 78bc9200 verde.
- Composição: a main (74eed9a7, v0.48.0) é ancestral do Revisar-sha; o first-parent de `origin/main..9aace7c8` (ponta da develop) é só merge de PR. São 30 PRs, todos `MERGED` na develop: #940, #944, #947, #952, #956, #957, #958, #959, #960, #962, #963, #964, #965, #967, #968, #969, #970, #971, #973, #974, #975, #977, #979, #980, #981, #982, #983, #984, #985, #986.
- Nada fora dos PRs aprovados: `git diff 9aace7c8 78bc9200` toca só `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` (0.48.0 → 0.48.1), `CHANGELOG.md` (+36), os 30 fragmentos apagados de `changelog.d/` (fica o README) e os três pareceres da marca em `docs/reviews/`, `docs/qa/` e `docs/security/`. O merge 51850bed só trouxe a develop.
- CHANGELOG fiel: a seção `[0.48.1] - 2026-11-29` tem 31 linhas, e cada linha de cada um dos 30 fragmentos aparece nela, igual (o `v048-afetados-catraca-custo.md` tem 2 linhas, do #960). A data vem do relógio em UTC (já era 29/11 em UTC quando o commit foi feito); `[Não publicado]` ficou vazio. As duas versões do manifesto batem com o CHANGELOG.
- Regras afrouxadas (para o PR da main): dez PRs têm o rótulo `afrouxa-regra`: #940, #944, #947, #952, #964, #969, #971, #977, #982, #984. O afrouxamento real está só no #984 (o conferente lê `git branch -a` e `--show-current`), pela decisão do dono de 14/11 (Q1); nos outros o rótulo é cautela de arquivo protegido.
- Caminho da promoção: os rulesets exigem `bateria`, `catraca` e `bateria (python 3.14)` na homolog e na main. Os três estão verdes no Revisar-sha e no head 0aa5d7f9 do #989, com `instalação (python 3.14)` (ponta a ponta) e as 5 partes da suíte também verdes. Na leva, os gatilhos de `ci.yml` e `catraca.yml` não mudam; a única mudança em `.github/` é `permissions: {}` no job agregador da catraca (#977), que só reduz privilégio.
- `R-CUSTO`: o diff da leva fora de `docs/`, `tests/` e `changelog.d/` não chama API paga nem serviço cobrado. As mudanças em `.devcontainer/devcontainer.json` e `scripts/preparar-estacao.sh` (#965) só mexem em PATH, mensagens e no `&&` do `mktemp`; o clone continua sendo da main pública, sem credencial.

## Revalidação no head d430ed4d (E2.5)
- Delta lido: `forge-check parecer delta docs/reviews/release-0-48-1.md`, intervalo `78bc9200..d430ed4d` sem o que veio da develop; no domínio, só `CHANGELOG.md` (+1 linha, a do #987); o aviso de desatualizado vinha do `changelog.d/v048-abrir-pr.md`, agora apagado pela marca.
- ci: d430ed4d9b2814c138d46a3f6fbfa0dbc252661b verde
- CI lido no PR #989 (`gh pr checks` rc=0): suíte 5/5, instalação, `bateria (python 3.14)`, `bateria` e `catraca` verdes.
- Composição: a develop (5e366f60) entrou pelo merge 0bd846f5; `origin/main..5e366f60` em first-parent são 31 merges de PR, os 30 acima mais o #987 (`MERGED`, merge 5e366f60, sem rótulo, logo sem `afrouxa-regra`); a main segue ancestral do head.
- Nada fora dos PRs: `git diff 5e366f60 d430ed4d` toca só os dois manifestos (0.48.1), `CHANGELOG.md`, os 31 fragmentos apagados de `changelog.d/` (fica o README) e pareceres em `docs/reviews/`, `docs/qa/`, `docs/security/` e `docs/devops/`.
- CHANGELOG fiel aos 31 itens: a seção `[0.48.1]` tem 32 linhas (o #960 tem 2), cada linha de cada um dos 31 fragmentos aparece nela igual, sem sobra; `[Não publicado]` vazio.
- `R-CUSTO`: o `bin/forge-abrir-pr` só chama `forge-mutante`, a catraca local e `gh pr create --draft`; nenhuma API paga.

## Revalidação no head aa35164c (E2.7, PR #994)
- Delta lido: `forge-check parecer delta docs/reviews/release-0-48-1.md` recusou ("commit d430ed4d... não existe": a branch melhoria/marca-0.48.1 entrou por squash no #989); li o delta à mão, `git diff 62d6f42f aa35164c` (Base-sha, develop), que toca só `CHANGELOG.md` (+5) e os cinco fragmentos apagados; o merge e4b86e05 só trouxe a develop.
- ci: aa35164c7daa9e182070876acd3a98c82c07a31b verde
- CI lido no PR #994 (`gh pr checks` rc=0, head aa35164c): suíte 5/5, instalação, `bateria (python 3.14)`, `bateria`, `bateria (pareceres)` e `catraca` verdes.
- Entradas fiéis aos PRs mesclados (`MERGED` em 29/11, fragmento criado pelo commit do próprio PR na develop): #972 `v048-jarvis-descricao-rotulo.md` (Alterado), #993 `v048-semaforo-livre.md` e #991 `v048-vigiar-ci.md` (Adicionado), #990 `v048-o1-espera-pendente.md` e #978 `v048-pr-pareceres-da-branch.md` (Corrigido); cada linha entrou igual, na seção do tipo dela.
- Nenhum fragmento sobra: `bin/forge-changelog conferir-release` imprime "ok: changelog.d/ sem fragmentos pendentes" (fica o README); a seção `[0.48.1]` tem 37 linhas, as 32 anteriores mais as 5; `[Não publicado]` vazio; os dois manifestos dizem 0.48.1.
- Composição: `origin/main..origin/develop` em first-parent são 37 merges: os 31 PRs e a marca #989 da rodada anterior mais os cinco. A main (74eed9a7) não é ancestral da develop (as promoções entram por squash), mas o `git merge-tree` dela com o head não acusa conflito.
- Regras afrouxadas (para o PR da main), conferidas com a descrição do #994: #972 (marca no título, decisão do dono 28/11 11:47 B, sem rótulo), #990 (R-CONFORMIDADE, título e rótulo) e #978 (só o rótulo `afrouxa-regra`); #993 e #991 sem marca nem rótulo. Somam-se aos dez rótulos da 1.ª rodada.
- `R-CUSTO`: o anexo só move texto de changelog.

## Parecer
Aprovado no head aa35164c. A leva soma os 31 PRs anteriores mais #972, #993, #991, #990 e #978; o CHANGELOG reproduz os 36 fragmentos sem sobra, a versão 0.48.1 é a mesma nos dois manifestos e no CHANGELOG, as regras afrouxadas estão listadas para o PR da main e o CI do head está verde.
