---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-qa-janela-carga
commit: aa3e5ef954aa607ad0a229551919774853d43139
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049 (E1.994, PR 1324, cartão SUG-JANELA-DE-CARGA-QA, volta 1)

- ci: aa3e5ef954aa607ad0a229551919774853d43139 verde
- run do CI: 48085047971, headSha conferido, fora `bateria (pareceres)`, `bateria` e `catraca`, que esperam o parecer
- delta lido: `forge-check parecer delta docs/reviews/v049-qa-janela-carga.md`, 7abcb5fb..aa3e5ef9, no domínio: `changelog.d/v049-qa-janela-carga.md`, `skills/qa-testing/SKILL.md`, `tests/test_qa_janela_carga.py`
- teste do item: `python3 -m unittest tests.test_qa_janela_carga` · `Ran 13 tests ... OK` (FORGE_SUITE_PROCS=1, load1 8.37)
- mutante à mão: `cpu.stat` trocado por `cpu.xstat` na linha 47 da skill · `test_item_cumpre_tudo` reprova com `['falta cpu.stat']` (morto)
- tetos: item em 4 linhas, todas até 100 colunas (91, 97, 95, 43); linhas acima de 100 colunas no arquivo: 30 antes e 30 depois; skill com 11086 caracteres
- guardas: nenhuma linha de guarda em código (o `if` novo é do teste); sem mutante a declarar

## Parecer
Aprovado. O A1 está resolvido: o item lê `cpu.pressure` ou, sem PSI no kernel, `cpu.stat` (usage, throttled), que existe neste host sem PSI (sonda S1 da 1.ª rodada), então a regra é cumprível nele. Nada afrouxa: `cpu.pressure` segue exigido, o `/proc/loadavg` segue "não vale" e a falta da janela segue inconclusiva. O teste exige as duas fontes e `test_sem_cpu_stat_reprova` prova o ramo novo; o changelog acompanha. Commits limpos (vermelho antes do verde). O merge segue a condição do pedido: só depois da 0.49.3 na main.
