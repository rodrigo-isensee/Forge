---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.49.3
branch: promocao/0.49.3
commit: cb5bf17b8709fd6fa288628e0e19d76984146de2
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: promoção da 0.49.3 para a homolog (PR 1326)

Escopo: a promoção `promocao/0.49.3` -> `homolog` (PR 1326, head `cb5bf17b`). Não é review novo do código: confere que o conteúdo promovido é a leva já aprovada no parecer da release (`docs/security/release-0.49.3.md`, `commit: 29746b45`, `parecer: aprovado`), que segue valendo.

Gatilhos: os da leva, já cobertos no parecer da release; a promoção não traz mudança fora dela.

## Conferência
- A árvore de `origin/homolog` (`15ddfd67`) é igual à de `origin/main` (`04129561`): `git diff --quiet` sem diferença.
- `git diff origin/homolog cb5bf17b` e `git diff origin/main 29746b45`, sem os 4 pareceres da release (`docs/{security,reviews,qa,devops}/release-0.49.3.md`), dão o mesmo sha256 (`453109be46bcd614...`); a lista de arquivos é a mesma (167). De `29746b45` a `cb5bf17b` só mudam esses 4 pareceres (revalidações).
- `origin/homolog` é ancestral de `cb5bf17b`; na primeira linha, 23 merges: 22 itens da leva e a marca #1322.
- Checks do PR 1326: 23 `pass`, 17 `skipping` (jobs do push na develop e informativos), 1 `pending` (`catraca (espera rótulo)`, que espera o rótulo do dono); nenhum `fail`.

## Achados

## Sondas

## Parecer
Aprovado: o conteúdo promovido é a leva aprovada no parecer de segurança da release, sem acréscimo.
- ci: cb5bf17b8709fd6fa288628e0e19d76984146de2 verde
