---
tipo: qa
contrato: 1
pedido: release-0.50.0
branch: melhoria/v049-release-0500
commit: a4b38727d7f8195f2ef0cc2f2f61aa002f69b5c4
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: release-0.50.0 (PR 1544, E1.6)

- ci: a4b38727d7f8195f2ef0cc2f2f61aa002f69b5c4 verde

CI do head lido com `gh pr checks 1544`: todos os checks concluídos e verdes (suíte 10 partes, mutação, instalação, teto de pulados, árvore já provada), fora `bateria (espera parecer)`, que espera este parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.6-a: entradas do CHANGELOG 0.50.0 = fragmentos | comparação por seção, linha a linha, dos 22 fragmentos de `changelog.d/` no Base-sha e0218fbe contra `## [0.50.0]` | fragmento omitido, duplicado ou em seção errada | passou: Adicionado 10=10, Alterado 7=7, Corrigido 6=6, texto idêntico |
| E1.6-b: fragmentos consumidos | diff Base-sha..HEAD apaga os 22 fragmentos e mantém `changelog.d/README.md` | fragmento esquecido | passou |
| E1.6-c: versão nos manifestos | diff dos manifestos | manifestos divergentes | passou: `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` em 0.50.0 (eram 0.49.9); um só `## [0.50.0]` no CHANGELOG; `[Não publicado]` vazio |
| E1.6-d: testes afetados | `bin/forge-testes` em test_changelog, test_changelog_contagens, test_conferir_release, test_forge_check_versoes_citam | n/a | passou: 142 testes, OK |
| E1.6-e: docs | `forge-check docs --base develop` | n/a | `docs: ok` |

Não é pedido de correção nem de regra nova: sem teste novo, sem vermelho antes do verde e sem mutante (o diff só toca CHANGELOG, fragmentos e versão).
