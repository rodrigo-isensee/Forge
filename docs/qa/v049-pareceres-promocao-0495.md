---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-pareceres-promocao-0495
commit: cfb42335a01f7768d9b3014b7351e25a873109e9
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-09
---
# QA: PR 1374, os 4 pareceres da promoção da 0.49.5 (E1.1246)

- ci: cfb42335a01f7768d9b3014b7351e25a873109e9 verde

PR só de documentos (classe C, sem código, `R-QA`): sem critério de aceite de produto e sem teste novo; o QA confere o diff e os vereditos.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Diff contra a develop é só os 4 pareceres | CT-01: `git diff --name-status origin/develop HEAD` | arquivo de código ou quinto arquivo | passou: 4 `A` (docs/reviews, docs/qa, docs/devops, docs/security `promocao-0.49.5.md`), 130 linhas, zero código |
| Nenhum veredito mudou | CT-02: frontmatter dos 4 no head | veredito alterado | passou: os 4 com `parecer: aprovado`, `commit: ac420853`, `pedido: v049` (review e QA já são a revalidação, A1 resolvido) |
| CI do head | CT-03: `gh pr checks 1374` | check vermelho ou pendente | passou: run do cfb42335 `success`; `bateria` (run 48440668397) falha por esperar parecer, exceção prevista |

Descendente: o head atual da branch só soma docs/reviews/v049-pareceres-promocao-0495.md (parecer paralelo), sem tocar os 4 arquivos.
