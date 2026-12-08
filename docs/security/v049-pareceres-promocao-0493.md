---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.49.3
branch: melhoria/v049-pareceres-promocao-0493
commit: 14c06fd506d6b0dfc86f3faa592195bc3492b2dc
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: pareceres da promoção da 0.49.3 para a develop (PR 1328, E3.9)

Escopo: o PR 1328 (`melhoria/v049-pareceres-promocao-0493` -> `develop`, head `14c06fd5`), que só leva à `develop` os três pareceres da promoção da 0.49.3 (PR 1326). Sem código, workflow nem regra no diff.

Gatilhos: nenhum (só texto de parecer em `docs/`).

## Conferência
- `git diff --name-status origin/develop 14c06fd5`: só `A docs/reviews/release-0.49.3-promocao.md`, `A docs/qa/release-0.49.3-promocao.md`, `A docs/security/release-0.49.3-promocao.md` (91 inserções); `origin/develop` (`cb5bf17b`) é ancestral do head; 3 commits, um por parecer.
- Os três trazem `pedido: release-0.49.3`, `branch: promocao/0.49.3`, `commit: cb5bf17b8709fd6fa288628e0e19d76984146de2` e `parecer: aprovado`.
- Nenhum segredo nem credencial no texto (busca por padrões de token e senha sem ocorrência).
- CI do head `14c06fd5` (run 48101460850): todos os jobs `success` (suíte 1 a 10, baterias, instalação, teto de pulados, árvore já provada, `bateria (suíte verde, falta parecer)`); os `skipped` são os do push na develop. Catraca (run 48101460969) `success`.

## Achados

## Sondas

## Detalhe dos achados
Fora do domínio de segurança (vai ao `tech-lead`, dono do formato o `qa-engineer`): o `forge-check docs` da própria branch acusa o bloco `## Sondas` de `docs/qa/release-0.49.3-promocao.md:22-26` fora do formato (linhas sem ` · espera: ` / ` · obtido: `). O CI do head saiu verde mesmo assim; não há caminho de ataque.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: git, `gh`, `forge-check docs`. `gitleaks` ausente no PATH (lacuna; o diff é texto de parecer, conferido por leitura e busca).

## Parecer
Aprovado: o diff só traz os três pareceres aprovados da promoção, sem código nem regra, e o CI do head está verde.
- ci: 14c06fd506d6b0dfc86f3faa592195bc3492b2dc verde
