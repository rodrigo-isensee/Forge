# 0012 - A main é mesclada por merge commit

Estado: vigente. Data: 2026-10-16.
Propósito: acabar com a divergência entre a `main` e as branches de integração e com o PR de sincronização `main` → `develop`. Público: quem mantém o Forge. Revisão: 2026-10-16.

## Contexto
A ADR 0008 (decisão 2) mandou squash na `main` para ela ter só commits do usuário. O commit de squash não existe na `homolog` nem na `develop`, então toda release deixa as duas divergentes da `main` e pede um PR de sincronização. Evidência (sugestão S-15, 2026-10-16): o PR de sincronização da 0.16.0 (#160), o #169 barrado pelo gate de review, o conflito entre #173 e #169, a solução com `merge -s ours` (#174) e o #175, com 3 briefs reprovados e 2 decisões do dono; sincronização observada de 0,3 h a 4,1 h por release. O objetivo da ADR 0008 (a `main` só com commits do usuário, sem os das branches de trabalho) se mantém, porque a `develop` continua por squash: as branches de trabalho já viram um commit por PR antes de chegar à `homolog`. Leitura da autoria dos últimos 50 commits da `develop`: todos de Rodrigo Isensee, em dois e-mails (24 pelo noreply do GitHub e 26 pelo e-mail corporativo), nenhuma identidade de teste.

## Decisão
Decisão do dono (2026-10-16): S-15 -> "A": a `main` passa a ser mesclada por **merge commit**, não por squash; muda o ADR 0008 e o `R-FLUXO` "Métodos de merge"; acaba o PR de sincronização `main` → `develop`. A `develop` continua por squash e a `homolog` por merge commit. A `main` continua só do usuário (`R-MAIN`). Esta ADR substitui a parte da ADR 0008 sobre o método de merge da `main`; o resto da 0008 vale.

## Alternativas
- Manter squash e automatizar a sincronização (`forge-check sync`, exceção no gate do CI): a divergência continua, só deixa de custar decisões; fora do pedido.
- Manter como está: o custo de cada release continua.

## Consequências
- Melhora: o commit de merge da `main` tem a `homolog` como pai; a `main` só ganha os commits de merge da promoção e nenhum conteúdo próprio (ver `R-FLUXO`), então não precisa de PR de sincronização nem gera o conflito que ele causou. Os históricos da `main` e da `develop` continuam diferentes (a `develop` é por squash); o conteúdo é que não diverge.
- Piora: a `main` passa a ter os commits de promoção (um por PR da `develop`, já em squash) além do commit de merge.
- Fica a manter: o texto de `R-FLUXO` e seu invariante em `tests/config.json`; nenhum portão muda (review, QA, CI, `R-MAIN` e o merge do dono ficam).
- Os PRs de sincronização anteriores à mudança continuam no histórico.

## Por que o existente não basta
Não se aplica (nenhum mecanismo novo).

## Critério de reversão
Se a `main` ou a `develop` voltar a divergir uma da outra depois de uma release feita por merge commit, ou aparecer na `main` um commit de identidade de teste vindo das branches de trabalho.

## Leituras
| Data | Medida | Veredito (manter, ajustar, reverter) |
|---|---|---|
| 2026-10-16 | PRs de sincronização por release (antes: 1 a 2) | pendente |

Conferência do dono antes da próxima release (fora do repositório): o método de merge permitido na `main` (merge commit habilitado) e os rulesets `main-do-dono` e `portoes` são configuração do servidor, que o diff não versiona. Conferir que o merge commit é permitido para a `main`, que o ruleset `main-do-dono` e o `portoes` seguem sem ator de bypass além do aprovado, e que o `portoes` deixa desmarcada a regra "branch atualizada com a base" (passo 8 de `docs/protecao-de-branch.md`, desde a E8 da 0.45.6), de modo que o PR `homolog` → `main` não fica bloqueado por "desatualizada" por causa do último commit de merge da `main`. Registrar o resultado na primeira leitura acima.

## Atualização (2026-11-11, E8 da 0.45.6)
Nota datada; a decisão acima não muda. Desde a E8 (decisão do dono de 2026-11-10, `R-FLUXO`), a regra "branch atualizada com a base" deixa de ser a garantia dos PRs para a `develop`: a branch traz a base uma vez, no fim, antes do pedido de merge, e não a cada PR que entra antes. A garantia é o CI contra a base real: o do PR roda sobre o merge com a base, o `bin/forge-fechar` para quando o `git merge-tree` acusa conflito com a base que andou e o CI de `push` confere cada merge (`docs/protecao-de-branch.md`). A conferência do dono acima confere essa regra desmarcada no `portoes`, que vale para as três branches; o PR `homolog` → `main` segue sendo um só, conferido.

## Atualização (2026-11-29, E14.378 do v048)
Nota datada. DECISÃO DO DONO de 2026-11-29 09:05, gravada no pedido v048: "Sobre o #1009: sim, mude a regra de branches e a decisão de 16/10 para "develop e homolog só por merge commit", no mesmo PR". A `develop` deixa de ser mesclada por squash: `develop` e `homolog` passam a ser mescladas **só por merge commit** (`gh pr merge --merge --match-head-commit <sha>`), e o hook `parecer` recusa `--squash` e `--rebase` nessas bases (`R-FLUXO`). Motivo: o squash do #994 deixou pareceres e entrega apontando para commits fora da `develop` e travou a promoção. Ficam sem efeito a frase da Decisão "A `develop` continua por squash" e, no Contexto e nas Consequências, o argumento de que a `develop` por squash deixa a `main` sem os commits das branches de trabalho: com merge commit, esses commits chegam à `homolog` e à `main`. A `main` segue por merge commit, mesclada só pelo usuário (`R-MAIN`). Critério de reversão desta nota: um PR integrado por merge commit que ainda deixe parecer ou entrega fora da base, ou um commit de identidade de teste na `main` vindo das branches de trabalho.
