---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-vigiar-ci-paginar
commit: 057e27a93ec8a529ec29a6441be92c18f5f9067f
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-20
---
# Parecer de devops: v049, vigia do CI lê o ruleset paginado (PR 1625)

Gatilho: classe C (controle do Forge que lê as regras da branch de destino e decide o verde do CI). Escopo: diff `095fd860..057e27a9` em `bin/forge-vigiar-ci`, `tests/test_vigiar_ci.py`, `tests/mutantes/v049-vigiar-ci-paginar.json` e `changelog.d/v049-vigiar-ci-paginar.md`. Nenhum arquivo de `.github/`, `Dockerfile*`, `compose*` ou IaC mudou.

- ci: 057e27a93ec8a529ec29a6441be92c18f5f9067f verde via 6c6a6b656562abf62f7d95107df8475afb79dc5c

## Conferência
- Afrouxamento real: nenhum. A mudança só aumenta o que o vigia lê: `gh api --paginate` do ruleset, páginas juntas numa lista só. O contexto exigido que vem na 2.ª página passa a segurar a espera (antes sumia calado, achado A1 do parecer do PR 1165, agora resolvido).
- Falha fechada preservada: fluxo vazio, quebrado no meio, lixo depois da última página ou página que não é lista dão `fim=erro` rc 2 (`juntar_paginas` levanta `ValueError` ou devolve None, e `exigidos_do_destino` devolve None). O laço de `raw_decode` sempre avança, então termina. rc do gh diferente de 0 continua não lido.
- Leitura REST grátis, só `GET` (`R-CUSTO`); nada altera proteção, ruleset ou segredo (`R-CONFORMIDADE`). O destino continua validado por `DESTINO` antes de entrar no caminho. O timeout de 120 s vale para o conjunto das páginas.
- R-VERIFY: sem `continue-on-error`, `[skip ci]`, teste pulado ou check desligado. Os testes cobrem a 2.ª página com página vazia no meio e sete formas quebradas; o gh falso casa o comando com `--paginate`, então voltar a leitura simples quebra o teste. Os mutantes das duas escolhas (paginar e juntar) passaram no CI (`mutação (specs do diff)`).
- Tempo e custo: o diff não toca job nem duração do CI; nenhum `rerun` pedido.

## Provas
- `gh pr checks 1625` no head `6c6a6b65` (descendente de `057e27a9` só com `docs/qa/`, `docs/reviews/` e `docs/security/`, conferido por `git diff --name-only`): todos concluídos e verdes, suíte em 10 partes incluída, mutação (specs do diff) e instalação verdes; pulados só os jobs de push na `develop`. Fora do critério: `bateria (espera parecer)`, que espera este parecer, e `bateria` e `catraca`, que esperam o parecer ou o rótulo.
- Não rodei suíte nem mutante: o CI do head cobre.
