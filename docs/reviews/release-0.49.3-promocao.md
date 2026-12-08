---
tipo: review
contrato: 1
pedido: release-0.49.3
branch: promocao/0.49.3
commit: cb5bf17b8709fd6fa288628e0e19d76984146de2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: release-0.49.3 (promoção develop -> homolog, PR #1326)

Etapa E3.3: review da branch `promocao/0.49.3` (head cb5bf17b, igual a `origin/develop`) no PR #1326 para a `homolog`. Não revisa código de novo: confere que o conteúdo promovido é a leva da 0.49.3 já aprovada nos quatro pareceres da release (`docs/reviews/release-0.49.3.md`, `docs/qa/release-0.49.3.md`, `docs/devops/release-0.49.3.md`, `docs/security/release-0.49.3.md`, todos `branch: melhoria/v049-marca-0493`, `commit: 29746b45`, `parecer: aprovado`) e que o diff `origin/homolog..head` só traz isso. Sem suíte local: o diff da promoção não tem código fora do já revisado; vale o CI do head.

- ci: cb5bf17b8709fd6fa288628e0e19d76984146de2 verde

## Conferido
- CI do head cb5bf17b (`gh pr checks 1326`): run 48096042786 com suíte 10/10, instalação, baterias (pareceres, passos, python 3.14, verificações longas), teto de pulados e árvore já provada na develop, todos `pass`; catraca (conferência) `pass`; só `catraca (espera rótulo)` pendente, à espera do rótulo do dono. O push na develop do mesmo sha (run 48095371071) também saiu verde.
- Degrau: `git merge-base --is-ancestor origin/promocao/0.49.3 origin/develop` rc=0, e `origin/promocao/0.49.3` = `origin/develop` = cb5bf17b. Nada entra na `homolog` que não esteja na `develop`.
- Base: merge-base de `origin/homolog` (15ddfd67) e do head é d46d5fb7, a mesma base de merge da leva contra a `main` no review da release; `git diff origin/main origin/homolog` vazio (a `homolog` tem a árvore da `main`).
- Primeira linha `origin/homolog..cb5bf17b`: 23 merges de PR, os 22 itens da leva (#1278, #1294, #1298 a #1303, #1307 a #1318, #1321, #1323) e o #1322 da marca; nenhum commit direto fora de PR.
- Conteúdo: `git diff origin/homolog cb5bf17b` sem os quatro pareceres da release é byte a byte igual a `git diff origin/main 29746b45` sem os mesmos quatro (`cmp`: iguais; 167 arquivos no total). O head revisado na release (29746b45) e o promovido diferem só nas revalidações E2.6 a E2.9 (`git diff --name-only 29746b45 cb5bf17b`: os quatro arquivos `docs/{reviews,qa,devops,security}/release-0.49.3.md`).
- Regras afrouxadas: a tabela dos 5 PRs com `afrouxa-regra` está no review da release; a promoção não acrescenta controle tocado.

## Achados
- A1 (recomendado) docs/reviews/release-0.49.3.md:58 · O A1 do review da release segue valendo para o PR homolog -> main: a leva mede 688 linhas de código e o corpo deve trazer `teto: excedido, 688 linhas, <motivo>`.

## Sondas

## Parecer
Aprovado no head cb5bf17b: a promoção é a leva da 0.49.3 aprovada nos quatro pareceres da release, sem acréscimo, com o degrau `develop` -> `homolog` intacto e o CI do head verde. Este parecer entra na `develop` por PR próprio, e a `promocao/0.49.3` anda por avanço rápido até o novo head da `develop`.
