---
tipo: revisao-devops
contrato: 1
pedido: release-0.49.6
branch: melhoria/v049-release-0496b
commit: 4c2d09e76024e04de58cdf29183c6113e250407b
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-11
---
# Review de devops: release-0.49.6

Refeito no topo novo `4c2d09e7` (PR 1409, com os PRs 1404 e 1405), sobre o parecer anterior (`197317d1`, leva `b0f4d678`). Aprovado, sem achado.

## Delta
- `origin/main..HEAD` e `b0f4d678..HEAD` não tocam `.github/`, `Dockerfile*`, `compose*` nem IaC. O delta fora de docs e testes: `bin/forge-check`, `bin/forge-testes`, `bin/forge_erros.py` (PRs 1404 e 1405), `CHANGELOG.md` e a remoção dos dois fragmentos de `changelog.d/`. Varredura das linhas adicionadas por `continue-on-error`, `[skip ci]`, `--no-verify`, `--force`, `pull_request_target`, `curl`/`wget`, `rerun`, `--method`: vazia. `R-VERIFY`, `R-MAIN`, `R-CONFORMIDADE`, `R-CUSTO` conformes.
- Mecânica: manifestos em 0.49.6 (a main está em 0.49.5), `CHANGELOG.md` com `[0.49.6] - 2026-12-10` incluindo as entradas v051, `changelog.d/` só com o `README.md`; versão e CHANGELOG batem. Tag `v0.49.6` inexistente (correto, `R-MAIN`).

## Base herdada

## Detalhes
- Superfície de devops: o diff contra a main não toca `.github/`, `Dockerfile*`, `compose*` nem IaC (`git diff --name-only origin/main..HEAD` filtrado por esses nomes dá vazio). Os seis workflows (`catraca`, `ci`, `diario`, `espera`, `obsoletas`, `release`) ficam como na main; portanto não há mudança de `permissions`, de SHA de ação, de `concurrency` nem de gatilho a avaliar.
- O que muda fora da pasta de docs e testes: `bin/` (`forge-abrir-pr`, `forge-check`, `forge-copia`, `forge-mutante`, `forge-testes`, `forge-vigiar-ci`), `hooks/` (`_comum.py`, `pesado.py`, `salvar.py`), `scripts/abrir-pedido-release.py`, duas skills e os manifestos. Varri as linhas adicionadas por `continue-on-error`, `[skip ci]`, `--no-verify`, `--force`, `pull_request_target`, `curl`/`wget`, `rerun` e escrita por `gh api` (`-X`, `--method`): nenhuma ocorrência de código; a única menção a `gh api` é texto de documentação, "só leitura". `R-VERIFY`, `R-MAIN` e `R-CONFORMIDADE` conformes (nada altera proteção, ruleset ou segredo).
- Mecânica de release: `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` em 0.49.6 (a main está em 0.49.5); o `CHANGELOG.md` abre `[0.49.6] - 2026-12-10` sob `[Não publicado]` vazio e `changelog.d/` só traz o `README.md` (fragmentos juntados e apagados). Versão e CHANGELOG batem. A tag `v0.49.6` ainda não existe, local nem remota: correto, só depois do merge do dono (`R-MAIN`).
- Ferramentas: `actionlint` e `zizmor` não se aplicam (nenhum workflow no diff). Não rodei suíte nem mutação (ordem do brief).
- ci: 4c2d09e76024e04de58cdf29183c6113e250407b verde
- Leitura do CI: `gh pr checks 1409` no head `4c2d09e7` (run 48846414853, success): `bateria (pareceres)`, `bateria (passos)`, `bateria (python 3.14)`, `bateria (verificações longas)`, `instalação (python 3.14)`, as 10 partes da suíte, `teto de pulados`, `árvore já provada na develop`, `catraca` e `catraca (conferência)` em pass. Só `bateria (espera parecer)` pendente, à espera deste parecer. Jobs `skipping` são os de push na develop.

## Custo e rollback
- `R-CUSTO`: nenhum recurso novo, nenhum serviço pago, nenhum `rerun` pedido por mim. Minutos de CI: suíte em partes de 3 a 6 min em paralelo, no padrão das versões anteriores; não medi a variação desta release (sem alteração de job, nada a atribuir a ela).
- Rollback: reverter o PR de promoção `homolog` -> `main` por PR de reversão (modelo em `templates/projeto/docs/devops/rollback.md`) ou reimplantar a `v0.49.5`; nenhuma migração de dados na leva, então a volta é só de código.
