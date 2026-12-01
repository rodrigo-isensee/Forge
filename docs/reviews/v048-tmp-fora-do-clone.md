---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-tmp-fora-do-clone
commit: d93915ff49eb2dcbf5bae89dfdfb9881ae9ac6fe
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (pastas temporárias dos testes do forge-check fora do clone, PR 1104, 1ª rodada, E14.1090)

- ci: d93915ff49eb2dcbf5bae89dfdfb9881ae9ac6fe verde

## Achados
- A1 (recomendado) tests/test_forge.py:761 · Fora do escopo do cartão: as outras classes ainda criam pastas com `mkdtemp` ou `TemporaryDirectory` sem `dir=`, por exemplo `forge-init-` aqui e `forge-init-home-` em :772. Sem TMPDIR gravável, elas também caem na raiz. Vira cartão para usar `pasta_fora_do_clone()` nelas.

## Parecer
Aprovado. O diff contra o Base-sha 37048f5a toca só `tests/test_forge.py` (31 linhas) e o fragmento do changelog. Faz o que o cartão E14.1081 pede, e nada além disso.

O `setUp` do `ForgeCheck` cria a cópia em `pasta_fora_do_clone()`, e o `-proc` e o `-casa` nascem como irmãos dela. A guarda em `:731` compara caminhos resolvidos dos dois lados (`RAIZ` já é `resolve()` em :36). Ela recusa a própria raiz e qualquer subpasta, e o erro diz o que fazer. O `-proc` ganhou o `addCleanup` que faltava (`:3671`), na mesma forma do `-casa`. Os dois testes novos verificam comportamento, não o texto da fonte. O primeiro roda `kanban` e `pr`, confere que as três pastas existem fora do clone e, depois de `doCleanups()`, que sumiram. O segundo usa `mock` em `tempfile.tempdir` para cobrir a raiz, uma subpasta e o caso válido.

Mutantes: o `forge-mutante` não muta arquivo de teste, então a prova à mão do corpo do PR é a via possível, e basta. Repeti os dois mutantes numa cópia `git archive` e acrescentei um terceiro. Os três morreram com `FAILED (failures=1)`: `if base == RAIZ:`, sem o `addCleanup` do `-proc` e `if RAIZ in base.parents:`. As linhas de guarda do diff são `:731`, `:732` e `:3671`, e todas têm ramo de falha coberto.

Tamanho (H1): é código de teste e fica bem abaixo do teto. Tem um comportamento só. O commit está em Conventional Commits, em português.

Ferramentas, só no diff: os dois testes novos deram OK nesta cópia. A suíte inteira fica a cargo do CI acima (run 46670898248, todos os checks verdes no d93915ff, fora `bateria (espera parecer)`, que espera os pareceres).
