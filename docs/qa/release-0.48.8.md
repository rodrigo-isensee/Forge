---
tipo: qa
contrato: 1
pedido: release-0.48.8
branch: melhoria/v049-marca-0488
commit: 8439c9a53488bdf70fb869fc240da66179146822
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: release-0.48.8

Revalidação da marca da 0.48.8 (PR 1173, E2.6) e da leva inteira `origin/main..head` (25 PRs desde a 0.48.7), num parecer só, no head 8439c9a5. O parecer anterior (head deb70e04, 21 PRs) ficou desatualizado: a develop 829e6f41 entrou na marca (merge e397f417) e trouxe os PRs 1168, 1171, 1172 e 1174; o commit 8439c9a5 anexou os fragmentos deles ao `[0.48.8]`. Sem teste novo: a marca não tem código. Não rodei a suíte; li o CI do head.

- ci: 8439c9a53488bdf70fb869fc240da66179146822 verde

Os run 47283552376 (suíte, instalação, pareceres) e 47283622557 (catraca) têm `headSha` 8439c9a5 (`gh run view --json headSha`); `gh pr view 1173`: `headRefOid` 8439c9a5, OPEN.

## O que mudou desde o parecer anterior
`git diff --stat e397f417 8439c9a5`: só `CHANGELOG.md` (+4 linhas) e a remoção dos 4 fragmentos de `changelog.d/`. O código dos 4 PRs novos entrou no merge e397f417 (`bin/forge-copia`, `hooks/conformidade.py`, `stacks/node-react/pronto.md`, `stacks/python/pronto.md`, 5 testes e 5 specs de mutante), e cada um traz o parecer de QA próprio (`docs/qa/v049-copia-caminho-real.md`, `v049-historico-brief-removido.md`, `v049-quotepath-node-react.md`, `v049-quotepath-python.md`), todos `parecer: aprovado`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Versão 0.48.8 nos dois manifestos | `grep '"version"'` em `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json`: 0.48.8 nos dois; `origin/main` está em 0.48.7 | raiz e `dev/` iguais | passou |
| CHANGELOG: seção 0.48.8 com os itens da leva | 25 linhas `- ` na seção `[0.48.8]`; 20 PRs distintos em `git log --merges --first-parent origin/main..HEAD` mais o #1170 e os 4 do merge e397f417 = 25; as 4 linhas novas (forge-copia, hook conformidade, node-react, python) estão no diff do CHANGELOG | nenhum fragmento perdido | passou |
| `bin/forge-changelog conferir-release` | `ok: changelog.d/ sem fragmentos pendentes`; `ls changelog.d`: só `README.md` | changelog.d vazio | passou |
| Todos os PRs da leva mesclados | #1168, #1171, #1172, #1174 em `gh pr list --state merged`; os 21 anteriores já conferidos MERGED | n/a | passou |
| Testes da leva verdes no CI do head | `gh pr checks 1173` no head 8439c9a5: bateria (pareceres, passos, python 3.14, verificações longas, suíte verde falta parecer), suíte 1/10 a 10/10, teto de pulados, instalação, árvore já provada, catraca e catraca (conferência) em pass; os `skipping` são só de push na develop | n/a | passou |
| Pareceres de QA da leva | `git diff --name-only --diff-filter=AM origin/main HEAD -- docs/qa`: 29 arquivos, 27 pareceres com `parecer: aprovado` (0 diferentes) e 2 relatórios de bug (`docs/qa/bugs/`), que não levam a linha | n/a | passou |
| Tabela de regras afrouxadas do corpo do PR 1173 | corpo lista #1168, #1172 e #1174 com `-` e #1171 com `afrouxa-regra`; rótulos reais: só o #1171 tem `afrouxa-regra`; a nota do #1171 diz "sem afrouxamento real (catraca)" | rótulo = tabela | passou |

## Cenários e resultado real
- CT-01 versões: 0.48.8 e 0.48.8.
- CT-02 `bin/forge-changelog conferir-release`: ok.
- CT-03 contagem: 25 PRs na leva, 25 itens na seção, fragmentos apagados.
- CT-04 CI do head: tudo pass, `bateria`, `bateria (pareceres)` e `catraca` inclusos no momento da leitura.
- Sem vermelho antes do verde nem mutantes: o diff da marca não tem regra de código nem teste novo (os testes e mutantes da leva são dos pareceres de cada item).

## Provas
- PQ-1: `gh pr checks 1173` no head 8439c9a5: tudo `pass`, sem pendente nem vermelho (não há check e2e neste repositório).
- PQ-2: `forge-check docs --base main`: ver o relatório do envio.
- PQ-3: `forge-check pr release-0.48.8 --previo --base main`: ver o relatório do envio.
