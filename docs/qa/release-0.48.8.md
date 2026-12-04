---
tipo: qa
contrato: 1
pedido: release-0.48.8
branch: melhoria/v049-marca-0488
commit: deb70e048192b5b83b6e2d146188b9aee2b9e3de
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: release-0.48.8

Marca da 0.48.8 (PR 1173, E2.2) e a leva inteira `origin/main..head` (21 PRs: 20 merges first-parent mais o #1170, que entrou pelo merge da develop), num parecer só. Sem teste novo: a marca não tem código. Não rodei a suíte; li o CI do head.

- ci: deb70e048192b5b83b6e2d146188b9aee2b9e3de verde via a7f45e0e7c15144a7e3f6b335c5d0a6a9e611eaf

O head a7f45e0e só acrescenta os pareceres da marca (`git diff --stat deb70e04 HEAD`: `docs/qa/v049-marca-0488.md`, `docs/reviews/v049-marca-0488.md`, `docs/security/v049-marca-0488.md`). O run 47275143263 (suíte, instalação, pareceres) e o 47277684124 (catraca) são do head a7f45e0e (`gh pr view 1173`: `headRefOid` a7f45e0e, estado OPEN).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Versão 0.48.8 nos dois manifestos | `grep '"version"'` em `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json`: 0.48.8 nos dois; `origin/main` está em 0.48.7 | raiz e `dev/` iguais | passou |
| CHANGELOG: seção 0.48.8 com os itens da leva | seção `[0.48.8]` com 21 linhas `- `; 20 PRs em `git log --merges --first-parent origin/main..HEAD` mais o #1170 (merge `4193061f`, fragmento anexado em `deb70e04`) | nenhum fragmento perdido | passou |
| `bin/forge-changelog conferir-release` | `ok: changelog.d/ sem fragmentos pendentes`; `ls changelog.d`: só `README.md` | changelog.d vazio | passou |
| Todos os PRs da leva mesclados | `gh pr view` dos 21: todos `MERGED` | n/a | passou |
| Testes da leva verdes no CI do head | `gh pr checks 1173`: bateria, bateria (pareceres, passos, python 3.14, verificações longas), suíte 1/10 a 10/10, teto de pulados, instalação, árvore já provada, catraca e catraca (conferência) em pass; os `skipping` são só de push na develop | n/a | passou |
| Pareceres de QA da leva | `git diff --name-only --diff-filter=AM origin/main HEAD -- docs/qa`: 24 arquivos, 22 pareceres com `parecer: aprovado` (0 diferentes de aprovado) e 2 relatórios de bug (`docs/qa/bugs/`), que não levam a linha | n/a | passou |

## Regras afrouxadas (tabela do corpo do PR 1173 contra `gh pr view`)
Os 14 PRs com rótulo `afrouxa-regra` (#1148, #1150, #1152, #1153, #1155, #1156, #1158, #1160, #1161, #1164, #1166, #1167, #1169, #1170) são exatamente os 14 da tabela do corpo com `afrouxa-regra`; os 7 sem rótulo (#1143, #1147, #1154, #1157, #1162, #1163, #1165) aparecem na tabela com `-`. A tabela confere.

## Cenários e resultado real
- CT-01 versões: 0.48.8 e 0.48.8.
- CT-02 `bin/forge-changelog conferir-release`: ok.
- CT-03 contagem: 21 PRs na leva, 21 itens na seção, fragmentos apagados.
- CT-04 CI do head: tudo pass, `bateria`, `bateria (pareceres)` e `catraca` inclusos no momento da leitura.
- Sem vermelho antes do verde nem mutantes: o diff da marca não tem regra de código nem teste novo (os testes e mutantes da leva são dos pareceres de cada item).

## Provas
- PQ-1: `gh pr checks 1173` no head a7f45e0e: tudo `pass`, sem pendente nem vermelho (não há check e2e neste repositório).
- PQ-2: ver o relatório do envio.
- PQ-3: ver o relatório do envio.
- PQ-4: `forge-check docs --base main`: ver o relatório do envio.
- PQ-5: `forge-check pr release-0.48.8 --previo --base main`: ver o relatório do envio.
