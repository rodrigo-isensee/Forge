---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-release-0494
commit: 5ddafdcbba22a318906a8f92aaf7d31936f2ae40
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: v049-release-0494 (PR 1342, E1.1083)

- ci: 5ddafdcbba22a318906a8f92aaf7d31936f2ae40 verde

Marca da 0.49.4, sem código: o diff de d5922d2c a 5ddafdcb toca só `.claude-plugin/plugin.json`, `dev/.claude-plugin/plugin.json` (0.49.3 para 0.49.4), `CHANGELOG.md` e os 15 fragmentos apagados de `changelog.d/` (sobra o README.md).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Nada de código mudou | `git diff --name-only d5922d2c HEAD` lista só os 3 arquivos de versão e os fragmentos | n/a | passou |
| 15 fragmentos apagados = 15 itens da 0.49.4 (5 Adicionado, 2 Alterado, 8 Corrigido) | contagem dos fragmentos removidos e das linhas da seção | máximo (nenhum a mais ou a menos) | passou |
| CHANGELOG bate com os PRs mesclados | merges de e97f0986 (marca 0.49.3) a d5922d2c: 1319, 1320, 1324, 1325, 1327, 1329, 1331 a 1339; 1321 e 1323 já na 0.49.3; 1328 sem fragmento | borda: PR sem fragmento | passou |
| Os 6 PRs afrouxa-regra e a exclusão de 1340 e 1341 | `gh pr view`: 1327, 1324, 1320, 1332, 1336, 1338 MERGED com rótulo afrouxa-regra; 1340 e 1341 OPEN | n/a | passou |
| Versões iguais nos dois manifestos e no CHANGELOG | diff dos plugin.json e cabeçalho `## [0.49.4]` | n/a | passou |

## Cenários e resultado real
- `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_changelog`: 102 testes, OK.
- `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_forge.GuardaDeVersao`: 1 teste, OK.
- `gh pr checks 1342` no head: todos verdes, fora `bateria (espera parecer)` (pendente, espera este parecer).
- Teste novo ou regra nova: nenhum, então vermelho antes do verde e mutação não se aplicam.
