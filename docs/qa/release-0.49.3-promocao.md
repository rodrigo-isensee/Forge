---
tipo: qa
contrato: 1
pedido: release-0.49.3
branch: promocao/0.49.3
commit: cb5bf17b8709fd6fa288628e0e19d76984146de2
parecer: aprovado
escopo: completo
revisor: qa-engineer
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---

# QA da promoção 0.49.3 (PR 1326, promocao/0.49.3 -> homolog)

Parecer da promoção; o parecer da release é `docs/qa/release-0.49.3.md` (não tocado).

## Sondas
- Árvore: `git rev-parse origin/homolog^{tree}` e `origin/main^{tree}` são iguais (7ab0c5f4); a homolog tem a árvore da main.
- Conteúdo promovido: `git diff --raw origin/homolog cb5bf17b` e `git diff --raw origin/main 29746b45` (a leva aprovada) listam 167 arquivos, com os mesmos blobs em todos, exceto os 4 pareceres da release (devops, qa, reviews, security: só o texto dos pareceres difere, 54 linhas). Código, testes e docs da leva são idênticos ao aprovado.
- Histórico: `git log --first-parent origin/homolog..cb5bf17b` mostra 23 commits, todos merges (22 itens e a marca #1322).
- PR 1326: head `cb5bf17b`, base homolog, rascunho; os checks do run 48096042786 passam (bateria, bateria (pareceres), passos, python 3.14, verificações longas, suíte partes 1 a 10, teto de pulados, instalação, árvore já provada, catraca (conferência)). Pendente só `catraca (espera rótulo)`, que espera o rótulo do dono.
- Suíte e mutação não rodadas localmente (PARECER-LE-O-CI); o diff é a leva já aprovada.

## Parecer
Aprovado. O conteúdo promovido é a leva já aprovada pelo parecer da release, a homolog tem a árvore da main, os 23 merges conferem e o CI do head está verde fora o que espera o rótulo.

- ci: cb5bf17b8709fd6fa288628e0e19d76984146de2 verde
