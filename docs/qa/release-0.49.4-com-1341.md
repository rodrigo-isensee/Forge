---
tipo: qa
contrato: 1
pedido: release-0.49.4
branch: melhoria/release-0.49.4-com-1341
commit: 8b22f65d8245d8304e20ab737042716a98b95e14
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: release-0.49.4 com o fragmento do 1341 (E3.4, PR 1344)

Escopo: `272ca1f1..8b22f65d`, um commit (`chore(release): junta o fragmento do 1341 à 0.49.4 (16 itens)`). Sem UX nem API; a obrigação é a junção fiel do fragmento e nada mais mudar. O commit seguinte (33e31ec3) só acrescenta o parecer do review em `docs/reviews/`.

## CI
- ci: 8b22f65d8245d8304e20ab737042716a98b95e14 verde
- leitura: check-runs do sha (`gh api .../commits/8b22f65d.../check-runs`): todos `completed success` (suíte 1 a 10 de 10, instalação, catraca, bateria passos, pareceres e verificações longas); o resto `skipped`. Não rerrodei a suíte.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O item do fragmento entra no `[0.49.4]` com o texto do fragmento | diff do commit: a linha `+- Mutantes: M103, M104 e M105 ... (AR-12).` é a mesma do `-` do fragmento apagado (lida a olho, caractere a caractere) | texto idêntico | ok |
| O `[0.49.4]` fica com 16 itens | contagem de `^- ` entre `## [0.49.4]` e `## [0.49.3]` no 8b22f65d: 16 | 15 do PR 1343 mais 1 | ok |
| O fragmento sai | `changelog.d/v049-pendentes-hooks.md` apagado (`deleted file`) | sem fragmento órfão | ok |
| Versão não muda | `plugin.json` em 0.49.4, igual à seção; `git diff --stat`: só `CHANGELOG.md` (+1) e o fragmento (-2) | nada mais muda | ok |
| A junção passa a conferência do Forge | PQ-2 e PQ-3 abaixo | rc=0 | ok |

O item entra na seção `### Corrigido` (a do fragmento), ao fim dela, depois do item do `forge-testes --afetados` e antes do `## [0.49.3]`. Sem teste novo de regra nem código de produção: vermelho antes do verde e mutação não se aplicam.

## Provas
- PQ-2: `bin/forge-changelog conferir --base origin/develop` → `arquivos da fábrica alterados: 1 | versão base: 0.49.4 | versão do PR: 0.49.4` / `ok: fechamento de 1 fragmento(s), linhas no CHANGELOG`; rc=0.
- PQ-3: `forge-check docs --base develop` → `docs: ok`; rc=0.
