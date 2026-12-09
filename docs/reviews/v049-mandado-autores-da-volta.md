---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mandado-autores-da-volta
commit: 8814cfae8ceb08392c22dfaf15b619f63cebf913
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-09
---
# Review: v049 (E1.1108, PR 1350, cartão PARECER-MANDADO-SEM-AUTORES-DA-VOLTA)

Revisado o diff `3409eb6f..8814cfae` (base `develop`) numa cópia própria de revisão: `bin/forge-check` (+6 linhas de código), `bin/forge-testes` (1 linha), `tests/test_entrega_mandado_autores.py`, `tests/mutantes/v049-mandado-autores-da-volta.json` e o fragmento do changelog.

## O que muda
- `parecer_mandado_pelo_portao` (`bin/forge-check:3841`) recebe `autores` e `ultimos`. Quando o papel do tipo está entre os autores da volta, ou quando nenhum autor foi lido (falha fechada), o parecer só vale se o blob for o do último `parecer conferido` (`parecer_trazido`). A condição é a mesma do E50.6 (`parecer_mesclado_na_volta`, linha 4010) e do E1.568 (linha 4247), e a ordem das condições não importa.
- O único chamador (`bin/forge-check:4266`) passa `autores()`, que já está em cache, e `ultimos`, já calculado na linha 4214. Não há leitura nova do git nem do pedido.
- A guarda vem antes da leitura do frontmatter. `PAPEL_DO_BRIEF_DO_PARECER` e `PASTA_E_REGRA` têm as mesmas quatro chaves, então antecipar o índice `[tipo]` não cria `KeyError` novo.

## Afrouxa alguma regra?
Não. A mudança só aperta. O único efeito novo é um `return False` antecipado, então o conjunto de casos em que a função devolve verdadeiro só diminui. Nenhum outro ramo de `linhas_de_entrega` foi tocado. A linha de `bin/forge-testes` só acrescenta `test_entrega_mandado_autores` ao mapa `FORGE_CHECK`: a mudança em `bin/forge-check` passa a rodar também esse módulo, ou seja, roda mais testes, não menos. A linha está fora do Entregar do brief, mas sem ela o teste novo não entra no plano de afetados. O rótulo do dono que a catraca pede vem do caminho tocado (`bin/forge-check`), não de afrouxamento.

## Algum caminho legítimo passa a ser recusado?
- O parecer de portão de um papel que não é autor da volta continua anexo sem o conferido. O teste `test_a2_papel_do_tipo_fora_dos_autores_segue_anexo` cobre o caso (review com o qa-engineer como autor).
- O parecer do mesmo papel que o autor passa a exigir o `parecer conferido` do Jarvis com o mesmo blob. No Forge, esse caso é comum: dos briefs `codigo` do v049, 314 têm o `tech-lead` como destino, inclusive esta branch (brief 616 e brief 619). Nesse caso, o review mandado só vale depois da conferência do Jarvis. É a mesma regra do E50.6 e do E1.568, porque a barreira por papel não separa a instância autora da revisora. A saída continua existindo (`test_a3`), e mudar o blob depois da conferência volta a recusar (`test_a5`).
- Sem nenhum brief `codigo` deste pedido para a branch, o conjunto `autores` fica vazio e o parecer de qualquer papel precisa do conferido. A falha fechada é deliberada e coerente com o E50.6 (`test_a4`).

## Verificações
- ci: 8814cfae8ceb08392c22dfaf15b619f63cebf913 verde
- Nos check-runs desse sha estão em success as 10 partes da suíte, as baterias, os passos, a instalação (python 3.14), a catraca (conferência) e o teto de pulados. `catraca (conferência verde, falta rótulo)` espera o rótulo do dono.
- Testes do delta, um módulo por vez, com `FORGE_SUITE_PROCS=1`: `bin/forge-testes tests/test_entrega_mandado_autores.py`, 5 testes OK; `bin/forge-testes tests/test_conferencia_dois_pedidos.py`, 109 testes OK, sem regressão no mandado anterior.
- Mutação: `bin/forge-mutante tests/mutantes/v049-mandado-autores-da-volta.json`, 6 de 6 mortos (guarda em `bin/forge-check:3849`, chamada em `bin/forge-check:4267`). Cada termo da guarda (papel autor, nenhum autor, blob conferido) e cada argumento novo da chamada tem mutante próprio.
- Tamanho: cerca de 7 linhas de código, dentro do H1. Commits em Conventional Commits, em português.

## Parecer
Aprovado no head `8814cfae`. A guarda fecha o caminho do mandado com a mesma regra do E50.6 e do E1.568, sem afrouxar nada. O parecer de portão de quem não é autor da volta segue anexo. O de papel autor, ou sem autor lido, passa a depender do `parecer conferido`, como já acontece nos outros dois caminhos.
