---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-versao-escritor-unico
commit: c36abd19e7a3e45fd38957f4a6094301bd0cc920
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-21
---
# Review: v049 (PR 1646, PR-1c1: escritor único da marca `Guarda: não` no `bin/forge-changelog`)

Etapa E1.3249. Diff `477548e..c36abd1`: 3 commits, `bin/forge-changelog` +63/-5, `bin/forge-testes` +1/-1 (64 linhas de código, dentro do teto H1), um comportamento: a marca só sai de `release --sem-guarda`.

## Achados
- A1 (recomendado) bin/forge-changelog:226 · `conferir_sem_guarda` mede só `tag..HEAD`: com `hooks/h.py` alterado e não commitado, `release 0.2.0 ... --sem-guarda` deu rc=0 e gravou a marca. A publicação re-checa no `GITHUB_SHA` (desenho §2 item 4, PR-1c2); recusar árvore suja em caminho de guarda fecha o furo local.

## Parecer
Aprovado.

- Pedido (desenho-versao-patch-2112 §2, itens 1 a 3): escritor único logo depois do cabeçalho; recusa de `Guarda:` em fragmento (inclusive continuação), em `[Não publicado]` na `release` e no `conferir`, e no `--anexar` (pela leitura do fragmento e pela flag); `CAMINHOS_DE_GUARDA` constante única exposta por `sem-guarda-cabe`. Nada além disso; `release.yml` e `forge-check` ficam para PR-1c2 e PR-1e2.
- Correção: `tag_anterior` filtra só `vX.Y.Z` estrito e a maior menor que a versão nova; sem tag, falha fechada. `--no-renames` conta os dois nomes do rename; `--end-of-options` protege o argumento. Erro do `git` sai com rc 2, distinto do rc 1 de "toca guarda". A validação do fragmento no `conferir` subiu para antes dos atalhos (fecha o PR só com `changelog.d/`).
- `MARCA_DE_GUARDA` (`Guarda\s*:`) é mais larga que a comparação byte a byte da publicação, então variante de espaço ou NBSP é recusada aqui e não casa lá.
- Testes: `tests/test_changelog_guarda.py` (17) em repositório git temporário com ambiente limpo e `-I`, cobrindo ramo de falha de cada guarda; rodei o módulo: 17 OK. Mutantes: `tests/mutantes/v049-versao-escritor-unico.json`, `-2.json` e `-3.json` (um por nó de condição), e as specs `tests/mutantes/lote-s1-scripts.json` (guarda do `changelog.d` como link) e `tests/mutantes/v047-changelog-anexar.json` (guarda do `--anexar` com posicional) realinhadas às linhas mudadas (AR-12); o CI do head mostra os cinco jobs de mutação e a lista das specs verdes, sem refazer.
- MAPA do `forge-testes` e `test_testes_tocados` atualizados juntos. Fragmento em `changelog.d/` presente; `CHANGELOG.md` e versão intocados.
- Commits: Conventional Commits em português, um por mudança coerente.
- Critério de reversão no PR e no desenho; "Por que o existente não basta" no desenho §2 com a evidência de execução trazida por este PR.
- Segurança: parecer próprio do `security-engineer`; não refeito aqui.
- A1 não devolve (`R-REVIEW`): o gatilho só existe na máquina de quem roda a release, e a publicação re-checa o SHA.

- ci: c36abd19e7a3e45fd38957f4a6094301bd0cc920 verde
`gh pr checks 1646` no head: suíte 10/10, instalação, mutação, catraca (conferência), passos e verificações longas verdes; pendente só `bateria (espera parecer)`.
