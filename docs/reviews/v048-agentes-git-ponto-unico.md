---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-agentes-git-ponto-unico
commit: bbae65a7bd1d9822381f549a1e5efe39bdc884c6
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.496, PR 1025, volta 1)

Escopo: só o delta da volta 1, `b4af760c..bbae65a7`. A 1ª rodada (E14.472, head `b4af760c`) aprovou o resto da branch.

- ci: bbae65a7bd1d9822381f549a1e5efe39bdc884c6 verde
- `forge-check parecer delta docs/reviews/v048-agentes-git-ponto-unico.md`: intervalo `b4af760c..bbae65a7`. No domínio do review entra só `tests/mutantes/v048-agentes-git-ponto-unico.json:14-25` (o M2 novo). O delta lido é esse. O resto do intervalo são os pareceres de review, QA e segurança da 1ª rodada, sem mudança em `hooks/` nem nos testes.
- A1 da 1ª rodada (recomendado: uma função do forge-check que devolva o ambiente do ponto único) vira cartão depois do merge (`R-REVIEW`). Não é achado desta volta.

## Parecer
Aprovado.

- O M2 declara equivalente a troca que tira `*self.fc.GIT_NEUTRO` do Popen do `cat-file` em lote (hooks/agentes.py:1126). O texto `de` aparece uma vez só no arquivo, então o mutante é inequívoco.
- A justificativa se sustenta. `GIT_NEUTRO` tem três opções: `core.fsmonitor=false`, `core.hooksPath=/dev/null` e `log.showSignature=false`.
  - O `cat-file --batch-check` não atualiza o índice, então o fsmonitor não roda.
  - Ele não dispara hook.
  - Ele não passa pelo caminho do `log`/`show` que lê `showSignature`.
  - A entrada passa por `SHA_COMPLETO` antes do `write`, então a forma `:<caminho>`, que leria o índice, não chega ao lote.
  - A opção fica no código pela receita única (GIT-FORA-DO-PONTO-UNICO), não por um efeito que um teste consiga observar.
- Rodei `bin/forge-mutante --processos 1 --ids M2 tests/mutantes/v048-agentes-git-ponto-unico.json` no `bbae65a7` e obtive `M2 · equivalente · hooks/agentes.py:1126` (rc=0).
- O código não mudou no delta, e H1 segue como na 1ª rodada.
- O commit é limpo, com Conventional Commits em português e a etapa citada.
