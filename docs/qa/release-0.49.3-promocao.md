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
- S1 · git rev-parse origin/homolog^{tree} e origin/main^{tree} · espera: árvores iguais · obtido: iguais (7ab0c5f4); a homolog tem a árvore da main
- S2 · git diff --raw origin/homolog cb5bf17b e git diff --raw origin/main 29746b45 (a leva aprovada) · espera: mesmos blobs, exceto os pareceres da release · obtido: 167 arquivos, mesmos blobs, exceto os 4 pareceres da release (54 linhas de texto); código, testes e docs idênticos ao aprovado
- S3 · git log --first-parent origin/homolog..cb5bf17b · espera: só merges · obtido: 23 commits, todos merges (22 itens e a marca #1322)
- S4 · gh pr checks do PR 1326 no head cb5bf17b (run 48096042786) · espera: tudo verde fora o que espera o rótulo · obtido: todos passam (bateria, suíte partes 1 a 10, instalação, teto de pulados e demais); pendente só catraca (espera rótulo)
- S5 · suíte e mutação locais · espera: não rodadas (PARECER-LE-O-CI) · obtido: não rodadas; o diff é a leva já aprovada
- S6 · bin/forge-check docs na cópia, a partir de 14c06fd5, com os dois pareceres de QA reformatados · espera: saída 0 · obtido: docs: ok (em 14c06fd5 as sondas antigas eram recusadas)

## Parecer
Aprovado. O conteúdo promovido é a leva já aprovada pelo parecer da release, a homolog tem a árvore da main, os 23 merges conferem e o CI do head está verde fora o que espera o rótulo.

- ci: cb5bf17b8709fd6fa288628e0e19d76984146de2 verde
