---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-git-neutro
commit: 2fd598fe93530e614bc960ed76282456a5f3ea9e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (E14.1025, PR 1095, revalidação da volta 2 no head 2fd598fe)

Delta lido: `forge-check parecer delta docs/reviews/v048-fechar-git-neutro.md`, intervalo `7d33d981..2fd598fe`: `tests/mutantes/v0474-mp6-disco-2.json` (M10, M12) e `tests/mutantes/v048-limpeza-mp6.json` (M4, M5). A 1ª rodada (head 7f1034d8) e a volta 1 (head 7d33d981, A1 a A3 resolvidos) ficam como base; aqui, só o delta.

## Verificação
- ci: 2fd598fe93530e614bc960ed76282456a5f3ea9e verde
- Fonte do CI: `gh pr checks 1095`, run 46627268709: as dez partes da suíte (incluída a `parte 6/10`, antes vermelha), a instalação, as baterias de passos, verificações longas e python 3.14, o teto de pulados e a catraca (conferência) verdes; `bateria` e `bateria (pareceres)` esperam os pareceres (fora da regra G3).
- O teste que falhava, à mão no head: `tests.test_forge_mutante.ConferirTodas` · 6 testes, OK.
- Mutantes das duas specs alinhadas: `bin/forge-mutante --processos 1` em `v0474-mp6-disco-2.json` (M9, M10, M12 a M16) e `v048-limpeza-mp6.json` (M1 a M8) · todos morreram.

## Leitura do delta
- A4 da volta 1, resolvido: o `de` de M10 e M4 é a linha nova de L800 (`status --porcelain --ignore-submodules=all`), e o de M12 e M5 ancora no `|| [ -e` da continuação que a volta 1 acrescentou, no lugar do `}` que deixou de seguir a linha. O `para` de cada um conserva a mesma mutação da guarda original (tirar o `status` ou o `$fora`).

## Parecer
Aprovado. O único achado da volta 1 (A4) está resolvido: as quatro specs batem com a fonte, os mutantes morrem e o CI do head está verde, com a parte 6/10 recuperada. Os achados anteriores seguem resolvidos (volta 1).
