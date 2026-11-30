---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-mutante-spec-dividida
commit: a681fdc08f119ec50cc493b2a625cc0bd1e6eae1
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 (E14.87, PR MUTANTE-SPEC-DIVIDIDA-PEDIDO, #981)

1.ª rodada completa no head `a681fdc0` (Base-sha `8c29c299`). Diff: `bin/forge-mutante` (+13/-2), um teste em `tests/test_forge_mutante.py`, 4 mutantes em `tests/mutantes/v048-mutante-spec-dividida.json` e o fragmento `changelog.d/v048-mutante-spec-dividida.md`.

## Verificação
- ci: a681fdc08f119ec50cc493b2a625cc0bd1e6eae1 verde
- CI run 46188161306 (CI, `pull_request`) do Revisar-sha: `success` em todos os jobs do PR (bateria, suíte 1/5 a 5/5, instalação, teto de pulados, árvore já provada); os jobs `push na develop` saem pulados, como devem.
- Teste do item: `python3 -m unittest tests.test_forge_mutante` → `Ran 160 tests ... OK`.
- Mutantes declarados: `bin/forge-mutante tests/mutantes/v048-mutante-spec-dividida.json` → M1 (471), M2 (471), M3 (487) e M4 (464) `morreu`; rc=0.
- Cobertura do diff: `bin/forge-mutante --cobertura --base 8c29c29930bd5f33f9d9435793366de8cfdac058` → `coberta · bin/forge-mutante:471 · ...:M1`; rc=0. A única guarda mudada (o `if m and pedido == ...` do `pedido_da_spec`) tem mutante e teste do ramo de falha.
- Tamanho (H1): 13 linhas de código, um comportamento.

## Leitura
- Faz o pedido, nem mais nem menos: `pedido_da_spec` só tira o sufixo quando o nome do arquivo é `<base>-<n>.json` (n só dígitos, `fullmatch` no basename) **e** o pedido declarado é exatamente `<base>-<n>`; nos demais casos devolve o pedido como veio. O agrupamento em `validar_specs` é o único uso; o resto do script (linha `pedido=` do cabeçalho, `dirigir`, cópias por id) não muda, e a unicidade de id no conjunto continua valendo entre as specs divididas.
- Pedidos de fato diferentes seguem recusados, provado no teste: sufixo só no pedido (`x.json`), sufixo diferente do nome (`x-3.json` com `x-2`), base diferente (`y-2.json`, e `x-2.json` com pedido `y-2`), extensão diferente (`x-2.txt`) e sufixo não numérico (`x-a`).
- O texto de ajuda do script foi atualizado na mesma entrega; o fragmento do changelog descreve a correção sem citar projeto (`R-NEUTRO`).
- Os 4 mutantes são de comportamento (chamam `validar_specs`), não leem o texto da fonte; cada um mata pelo caso que ele quebraria.
- Commit único, Conventional Commits em português, com a etapa citada.

## Parecer
Aprovado. Sem achados: a correção é mínima, a guarda nova tem mutante e teste dos dois ramos, e o CI do Revisar-sha está verde.
