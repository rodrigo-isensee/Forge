---
tipo: qa
contrato: 1
pedido: release-0.48.5
branch: melhoria/v048-marca-0485
commit: 0b1521197f3a4ffbb50c1a161cf6a0b1cc19f516
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: release-0.48.5

- ci: 0b1521197f3a4ffbb50c1a161cf6a0b1cc19f516 verde

Marca da 0.48.5 (PR 1091) e leva inteira contra a main (`origin/main..0eca60a5`: 179 arquivos; a main está na 0.48.4). Passada única, sem rerrodar a bateria (R-QA, PARECER-LE-O-CI). Desde o `0b152119` do parecer anterior (`docs/qa/v048-marca-0485.md`) o head só ganhou pareceres em `docs/`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Versão sobe | `plugin.json` 0.48.5 (main: 0.48.4); seção `## [0.48.5] - 2026-12-01` no CHANGELOG | versão igual à da main | passou |
| Versão e CHANGELOG batem | `python3 -m unittest tests.test_changelog tests.test_bancada_versao`: 127 testes, OK | versão diferente do changelog | passou |
| Nenhum fragmento pendente | `bin/forge-changelog conferir-release`: "ok: changelog.d/ sem fragmentos pendentes"; `changelog.d` só com README.md | fragmento esquecido | passou |
| CI do head verde | `gh pr checks 1091`: run do head `0eca60a5` concluído com sucesso; bateria (pareceres, passos, python 3.14, verificações longas), suítes 1 a 5 de 5, catraca e conferência, instalação, teto de pulados, árvore já provada: pass; `skipping` são os de push na develop; nenhum pending ou fail | check pendente ou vermelho | passou |
| Controles da leva (bin/, hooks/, tests/catraca.py) | mutantes e vermelho-antes-do-verde pertencem aos pedidos de origem, com pareceres próprios; suíte inteira no CI do head verde | n/a | passou |

## Cenários e resultado real
- Não rerrodei a suíte; rodei só os testes de versão e changelog, que o diff da marca toca.
- Revisão, segurança e devops têm pareceres próprios.
