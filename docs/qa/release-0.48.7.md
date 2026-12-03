---
tipo: qa
contrato: 1
pedido: release-0.48.7
branch: melhoria/v048-marca-0487
commit: e12b14d321a65373bee9eb2cd2afe2487a5c7087
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: release-0.48.7

Marca da 0.48.7 (PR 1144, E2.2) e a leva inteira `origin/main..head` (23 PRs), num parecer só. Sem teste novo: a marca não tem código. Não rodei a suíte; li o CI do head.

- ci: e12b14d321a65373bee9eb2cd2afe2487a5c7087 verde via 2d5c783e358401acd7c723d0947b4d91b034de33

O head 2d5c783e só acrescenta os pareceres da marca (`git diff --name-only e12b14d3 2d5c783e`: `docs/qa/v048-marca-0487.md`, `docs/reviews/v048-marca-0487.md`, `docs/security/v048-marca-0487.md`). O run 46968283199 é do head (`headSha` 2d5c783e, conclusão success).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Versão 0.48.7 nos dois manifestos | `grep '"version"'` em `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json`: 0.48.7 nos dois; `origin/main` está em 0.48.6 | n/a | passou |
| CHANGELOG: seção 0.48.7 com os 23 itens | seção `[0.48.7]` com 27 linhas `- ` (alguns fragmentos têm mais de um item, conferido no parecer da marca); 23 PRs mesclados em `git log --merges --first-parent origin/main..HEAD` | nenhum fragmento perdido | passou |
| `bin/forge-changelog conferir-release` | `ok: changelog.d/ sem fragmentos pendentes`; `ls changelog.d`: só `README.md` | changelog.d vazio | passou |
| Diff da marca só marca | `git diff --name-only origin/develop HEAD`: manifestos, `CHANGELOG.md`, fragmentos apagados, os pareceres | sem código | passou |
| Testes da leva verdes no CI do head | `gh pr checks 1144`: bateria, pareceres, passos, python 3.14, verificações longas, suíte 1/10 a 10/10, teto de pulados, instalação, catraca e catraca (conferência) em pass; os `skipping` são só de push na develop | n/a | passou |
| Pareceres de QA de cada item da leva | `grep '^parecer:' docs/qa/v048-*.md`: 159 linhas, todas `aprovado`, nenhum arquivo sem a linha | n/a | passou |

## Regras afrouxadas (tabela do corpo do PR 1144 contra `gh pr view`)
Os 23 PRs estão MERGED. Os 20 com rótulo `afrouxa-regra` são exatamente os 20 da tabela do corpo (#1099, #1117, #1122 a #1131, #1133 a #1139, #1141); os 3 sem rótulo (#1121, #1132, #1140) não aparecem nela. Tabela confere.

## Cenários e resultado real
- CT-01 versões: 0.48.7 e 0.48.7.
- CT-02 `bin/forge-changelog conferir-release`: ok.
- CT-03 contagem: 23 PRs na leva, 23 itens no corpo, fragmentos apagados.
- CT-04 CI do head: tudo pass, `bateria`, `bateria (pareceres)` e `catraca` inclusos no momento da leitura.
- Sem vermelho antes do verde nem mutantes: o diff da marca não tem regra de código nem teste novo (os testes e mutantes da leva são dos pareceres de cada item).

## Provas
- PQ-1: `gh pr view 1144 --json isDraft` -> `{"isDraft":false}`. Não cumprido: a espera era `"isDraft":true`; o PR já saiu de rascunho (estado OPEN, head 2d5c783e). Não bloqueia o QA: os três pareceres da marca já estão na branch.
- PQ-2: `gh pr checks 1144` no head 2d5c783e: rc=0, tudo `pass`, sem pendente nem vermelho (não há check e2e neste repositório).
- PQ-3: `forge-check docs --base develop`: ver o relatório do envio.
- PQ-4: `forge-check pr release-0.48.7 --previo --base develop`: ver o relatório do envio.
