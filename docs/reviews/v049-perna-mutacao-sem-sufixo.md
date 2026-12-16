---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-perna-mutacao-sem-sufixo
commit: d3810c1a4cabe7426a68cbb52d0eae2d51a97c54
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049, perna sem sufixo da mutação conta em checks_ruins (PR #1509, E1.2313)

Primeira rodada, no head da entrega conferida `d3810c1a` (base `dd7ed1f3`). O diff tem `bin/forge-check` (+3 −1, `checks_ruins`), `tests/test_forge_pronto.py` (+16), `tests/mutantes/v049-perna-mutacao-sem-sufixo.json` (cinco mutantes) e `changelog.d/v049-perna-mutacao-sem-sufixo.md`.

- ci: d3810c1a4cabe7426a68cbb52d0eae2d51a97c54 verde

`gh pr checks 1509` no head `d3810c1a`: todos os jobs estão em pass, com `instalação (python 3.14)` (e2e), as 10 partes da suíte, `teto de pulados` e `mutação (specs do diff) (tests/mutantes/v049-perna-mutacao-sem-sufixo.json)`. Ficam fora `catraca`, `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo. Os `skipping` são os jobs de push na develop.

## O que foi conferido
1. **Faz o que o item pede.** Sem spec no diff, o `mutacao-lista` gera `{"spec":[""]}` (`.github/workflows/ci.yml:840`) e o check sai com o nome da base, sem sufixo. O `gh pr checks 1506` mostra `mutação (specs do diff)` em pass. Agora a família ` (*)` aceita o nome exatamente igual à base, com o mesmo filtro de workflow e o mesmo critério de pass das pernas com sufixo. O par sem ` (*)` não muda, porque `base is None` desliga a perna. Vermelho, pendente, nome parecido (`x`, `(x)`, ` extra`) e outro workflow continuam barrando.
2. **Testes.** `test_perna_sem_sufixo_da_matriz_vazia_conta_e_segue_o_criterio` testa o comportamento, sem ler a fonte. Com o `bin/forge-check` da base ele falha e com o do head passa: troquei o arquivo pelo da base, rodei o teste e restaurei. `python3 -m unittest tests.test_forge_pronto.ProvaDoCi`: 13 testes OK.
3. **Guardas e mutantes.** As linhas de guarda mudadas são `bin/forge-check:1813` e `:1814`, e cada operando tem um mutante na spec do pedido. Rodei o `forge-mutante` local com a spec, 1 processo: os cinco morreram, igual ao job de mutação do CI. O que remove `base is not None` morre por erro (TypeError em `None + " ("`), que é o efeito real da guarda. `forge-mutante --cobertura --base dd7ed1f3`: as linhas 1813 e 1814 estão cobertas e declaradas.
4. **Legibilidade e regras.** São 3 linhas de código, com um comportamento só, dentro do teto H1. A lambda dentro do laço lê `base` da mesma volta, sem risco de ligação tardia. O comentário cita a origem (E1.2311). `R-NEUTRO`: nada de projeto. `R-CUSTO`: nenhuma chamada nova. Os commits seguem Conventional Commits em português. O PR traz critério de reversão e o fragmento de changelog.

## Parecer
**Aprovado** no head `d3810c1a4cabe7426a68cbb52d0eae2d51a97c54`. A perna sem sufixo da matriz vazia passa a contar, com o mesmo critério das pernas com sufixo. O teste novo falha na base, os mutantes das duas linhas de guarda morrem e o CI do head está verde.
