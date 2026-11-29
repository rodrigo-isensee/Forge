---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/marca-0.48.1
commit: 9b01504431b77e51c41224f561aa26bbaaa61635
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: marca da 0.48.1 (#989) e da versão inteira desde a v0.48.0

- ci: 9b01504431b77e51c41224f561aa26bbaaa61635 verde

## Achados

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CHANGELOG cobre os itens até c6edfe25 | 27 fragmentos apagados no diff, 28 entradas novas em `## [0.48.1]` (um fragmento com 2 entradas); conferi os 63 commits de v0.48.0..c6edfe25: cada PR de item tem entrada | nenhum fragmento sobrando | passou |
| Nenhum fragmento para trás | `git ls-files changelog.d` só `README.md`; `forge-changelog conferir-release`: "changelog.d/ sem fragmentos pendentes" | pasta sem fragmentos | passou |
| Versão bate | `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` em 0.48.1; `forge-changelog conferir --base origin/develop`: base 0.48.0, PR 0.48.1 | dois manifestos iguais | passou |
| Testes de changelog | `python3 -I -m unittest discover -s tests -p 'test_*changelog*.py'`: 100 testes OK | n/a | passou |
| #985, #986, #983 ficam para a 0.48.2 | sem entrada deles no CHANGELOG | corte em c6edfe25 | passou |

## Cenários e resultado real
Marca de release, sem código novo: só CHANGELOG, dois plugin.json e a remoção dos fragmentos. Vermelho antes do verde e mutação não se aplicam (sem teste novo nem regra de código no diff).

CI do head (`gh pr checks`, PARECER-LE-O-CI): verdes no head `bateria (pareceres)`, `bateria (passos)`, `bateria (python 3.14)`, `bateria (verificações longas)`, as 5 partes `suíte (python 3.12, parte n/5)`, `instalação (python 3.14)` e `árvore já provada na develop`. Fora da conta (brief): `catraca` e `catraca (conferência)` em falha por texto do PR sem as seções "Projeto de origem" e "Como medir" (R-CONTRIB); é o corpo do PR, não o código. Os `skipping` são jobs de push na develop.
