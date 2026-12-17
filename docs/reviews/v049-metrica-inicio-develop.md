---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-metrica-inicio-develop
commit: ad78116cd13ceedf9e5d03f29d9149977e0526ff
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049, E1.2607 (PR 1564, revalidação da volta 2)

## Sondas
- S2 · `bin/forge-contador --inicio --ref 0e6c434b` (merge do PR 1344, branch release-0.49.4-com-1341) · espera: #1344 fora, 17 itens · obtido: `inicio: #1341 124 min` e `inicio-develop: 17 itens` (A1 da 2.ª rodada resolvido)

## Parecer
Aprovado. O A1 (âncora `$` na release) e o A2 (teste com sufixo depois da versão) da rodada anterior estão resolvidos no head.

Delta lido (H3): `forge-check parecer delta docs/reviews/v049-metrica-inicio-develop.md`, intervalo a6527606..ad78116c, no domínio `bin/forge-contador`, `tests/test_forge_contador.py` e `tests/mutantes/v049-metrica-inicio-develop-3.json`. Li também a linha 6 de `docs/kanban/metrica-inicio-develop.md`, que acompanha o código no mesmo commit.

- RAMO_FORA (bin/forge-contador:24): `[/-]release-\d`, sem o `$`, tira do conjunto de itens a release com ou sem sufixo depois da versão (release-0.49.4-com-1341, release-0-48-3) e mantém como item o `release-` seguido de palavra. Bate com a classificação dos 39 merges da rodada anterior (33 fora, 6 itens de verdade). A especificação diz o mesmo.
- Teste novo (tests/test_forge_contador.py:679): os dois nomes com sufixo ficam fora, e o item comum é medido. Trava o A1.
- Mutantes da spec `-3.json`: as duas guardas da âncora foram realinhadas ao `de` novo, e há guarda nova contra a volta do `$` (bin/forge-contador:24). Rodei os três na mão (`bin/forge-mutante --ids` com essas guardas, 1 processo): os três morreram. `--cobertura --base a6527606`: nenhuma condição sem mutante. O CI também passou o job `mutação (specs do diff)` dessa spec.
- Suíte do item: `python3 -m unittest tests.test_forge_contador`, 74 testes, OK no head.

- ci: ad78116cd13ceedf9e5d03f29d9149977e0526ff verde
Run 49948162656 no head ad78116c: todos os checks verdes, fora `bateria (espera parecer)`, que espera o parecer.
