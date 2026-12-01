---
tipo: qa
contrato: 1
pedido: release-0.48.5
branch: melhoria/v048-marca-0485
commit: c8f1c8a9142cee9106076055c75e647289397a67
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: release-0.48.5

- ci: c8f1c8a9142cee9106076055c75e647289397a67 verde

Revalidação pelo delta (E2.14) desde 8a78d8d0d45f até c8f1c8a9142c: o merge da develop (#1067, #1085, #1092, #1093, já revisados nos PRs) e os quatro fragmentos anexados à seção 0.48.5 do CHANGELOG. No domínio de QA, só o CHANGELOG.md mudou (4 linhas: anotar pergunta, fixtures libera, R-DECISAO, CI em 10 partes). forge-changelog conferir-release: ok, changelog.d/ sem fragmentos pendentes. Tabela de regras afrouxadas do corpo do PR 1091: 10 itens com afrouxa-regra (#1060, #1063, #1070, #1071, #1072, #1076, #1082, #1086, #1085, #1092), conferida. gh pr checks 1091 no head c8f1c8a9: suíte 1 a 10/10, instalação, catraca e demais checks verdes; só bateria (espera parecer) pendente, que espera os pareceres. Parecer anterior segue valendo.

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

## Revalidação (delta desde 0b152119, head 8a78d8d0)
O delta no domínio do QA é só o CHANGELOG: a marca trouxe a develop com #1087, #1088, #1089 e #1090 e anexou os quatro fragmentos à 0.48.5. `bin/forge-changelog conferir-release`: ok (changelog.d/ sem fragmentos pendentes). `python3 -m unittest tests.test_changelog tests.test_bancada_versao`: 127 testes, OK. Nenhum desses PRs traz `afrouxa-regra`; o delta não afrouxa regra nova. O CI do head 8a78d8d0 está verde (`gh pr checks 1091`, fora `bateria (espera parecer)`, que aguarda os pareceres).
