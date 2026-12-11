---
tipo: revisao-devops
contrato: 1
pedido: release-0.49.6
branch: melhoria/v049-release-0496
commit: 197317d1802e725bc3c20e3dc21ee8e32d803c65
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-10
---
# Review de devops: release-0.49.6

Leva inteira contra a main (`origin/main..b0f4d678`): os 20 itens da 0.49.6 e a marca (PR 1395). Aprovado, sem achado.

## Detalhes
- Superfície de devops: o diff contra a main não toca `.github/`, `Dockerfile*`, `compose*` nem IaC (`git diff --name-only origin/main..HEAD` filtrado por esses nomes dá vazio). Os seis workflows (`catraca`, `ci`, `diario`, `espera`, `obsoletas`, `release`) ficam como na main; portanto não há mudança de `permissions`, de SHA de ação, de `concurrency` nem de gatilho a avaliar.
- O que muda fora da pasta de docs e testes: `bin/` (`forge-abrir-pr`, `forge-check`, `forge-copia`, `forge-mutante`, `forge-testes`, `forge-vigiar-ci`), `hooks/` (`_comum.py`, `pesado.py`, `salvar.py`), `scripts/abrir-pedido-release.py`, duas skills e os manifestos. Varri as linhas adicionadas por `continue-on-error`, `[skip ci]`, `--no-verify`, `--force`, `pull_request_target`, `curl`/`wget`, `rerun` e escrita por `gh api` (`-X`, `--method`): nenhuma ocorrência de código; a única menção a `gh api` é texto de documentação, "só leitura". `R-VERIFY`, `R-MAIN` e `R-CONFORMIDADE` conformes (nada altera proteção, ruleset ou segredo).
- Mecânica de release: `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` em 0.49.6 (a main está em 0.49.5); o `CHANGELOG.md` abre `[0.49.6] - 2026-12-10` sob `[Não publicado]` vazio e `changelog.d/` só traz o `README.md` (fragmentos juntados e apagados). Versão e CHANGELOG batem. A tag `v0.49.6` ainda não existe, local nem remota: correto, só depois do merge do dono (`R-MAIN`).
- Ferramentas: `actionlint` e `zizmor` não se aplicam (nenhum workflow no diff). Não rodei suíte nem mutação (ordem do brief).
- ci: 197317d1802e725bc3c20e3dc21ee8e32d803c65 verde via b0f4d6788bb029ca854ded07a7502ba127269d91
- Leitura do CI: `gh pr checks 1395` no head `b0f4d678` (run 48673220056, conclusão success): `bateria (pareceres)`, `bateria (passos)`, `bateria (python 3.14)`, `bateria (verificações longas)`, `instalação (python 3.14)`, as 10 partes da suíte (python 3.12), `teto de pulados`, `árvore já provada na develop` e `cancela runs obsoletos do PR` em pass; `bateria` e `catraca (conferência)`/`catraca` também em pass no momento da leitura. O diff de `197317d1` até `b0f4d678` é só `docs/qa/`, `docs/reviews/` e `docs/security/` (G3.7). Os jobs `skipping` são os de push na develop, esperados em PR.

## Custo e rollback
- `R-CUSTO`: nenhum recurso novo, nenhum serviço pago, nenhum `rerun` pedido por mim. Minutos de CI: suíte em partes de 3 a 6 min em paralelo, no padrão das versões anteriores; não medi a variação desta release (sem alteração de job, nada a atribuir a ela).
- Rollback: reverter o PR de promoção `homolog` -> `main` por PR de reversão (modelo em `templates/projeto/docs/devops/rollback.md`) ou reimplantar a `v0.49.5`; nenhuma migração de dados na leva, então a volta é só de código.
