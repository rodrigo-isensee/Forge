---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: promocao/0.49.5
commit: ac420853bacc1a6b709e7330b20e1247725251fc
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: promoção da 0.49.5 para a homolog (PR 1372, E1.1239)

Escopo: a promoção `promocao/0.49.5` -> `homolog` (PR 1372), código no head `ac420853` (a develop). Não é review novo do código de cada item: confere que o conteúdo promovido é a leva já aprovada item a item, sem acréscimo.

Gatilhos: os da leva (workflow de CI, `bin/forge-check`, `bin/forge-testes`, `bin/forge-mutante`, `bin/forge-fechar`, `bin/forge-abrir-pr`, `hooks/parecer.py`, `hooks/_comum.py`, `hooks/agentes.py`), já cobertos no parecer de segurança de cada item; a promoção não traz mudança fora deles.

## Conferência
- Head: `origin/develop` = `ac420853`; o PR 1372 está no `5dac4ef1`, que sobre `ac420853` só soma os pareceres de QA e review da promoção (`docs/qa/promocao-0.49.5.md`, `docs/reviews/promocao-0.49.5.md`).
- A árvore de `origin/homolog` (`6a8c5b73`) é a mesma de `9fb03eb3` (head da promoção 0.49.4, tree `c3811256`), e `9fb03eb3` é o ponto de partida da primeira linha até `ac420853`.
- `git log --first-parent origin/homolog..ac420853`: 21 commits, todos merge de PR (`Merge pull request #N`): os 20 itens do corpo do PR 1370 (#1340, #1345, #1348 a #1358, #1360 a #1364, #1368, #1369) e a marca #1370. Nenhum commit solto; `git diff-tree --cc` dos 21 merges sem resolução própria (merge sem conteúdo extra).
- Cada um dos 21 tem `docs/security/<branch>.md` em `ac420853` com `parecer: aprovado`; o `commit:` de cada parecer é ancestral do head do merge, e entre ele e o head só mudam os pareceres (`docs/qa`, `docs/reviews`, `docs/security`, e `docs/devops` no #1340). Exceção conferida no #1355: o resto vem do merge da develop com o #1354 já mesclado (`0a2e55de`, sem resolução própria), coberto pelo parecer do #1354. No #1364 o commit revisado é o próprio merge da develop `4ad5d75f`, cuja resolução em `bin/forge-testes` só une as duas listas de testes.
- Afrouxamento: o #1363 afrouxa `R-TETO` por decisão do dono de 09/12 08:08 (corpo do PR 1370); os outros 8 rótulos `afrouxa-regra` foram revisados no portão de cada item.
- A falta do registro do dono para as junções #1352, #1353, #1356 e #1357 já está nos pareceres de QA e review desta promoção e foi perguntada ao dono; não se repete aqui (não é achado de segurança).
- CI de `ac420853` (`gh api .../commits/ac420853/check-runs`): todos `completed`, só `success` ou `skipped`, nenhum `failure`; `catraca (conferência verde, falta rótulo)` espera o rótulo do dono.

## Riscos aceitos e ferramentas
Sem risco aceito. Ferramentas: git e gh (leitura). `gitleaks` não está no PATH (lacuna; a varredura de segredos de cada item ficou no portão dele e no CI).

## Parecer
Aprovado: o conteúdo promovido é a leva de 20 itens e a marca, cada um com parecer de segurança aprovado, sem commit fora deles.
- ci: ac420853bacc1a6b709e7330b20e1247725251fc verde
