---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-rodada-dirigida
commit: 32f94b835ca4a3cd4dd820f197fae8699a6b6a4d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (E1.783, PR 1288, E1.781)

- ci: 32f94b835ca4a3cd4dd820f197fae8699a6b6a4d verde

CI lido: run 47822997299 success no head; `gh pr checks 1288` todo pass fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo.

## Achados
- A1 (recomendado) agents/tech-lead.md:26 · O V2 e a skill de QA (skills/qa-testing/SKILL.md:75) mandam `--base <head aprovado>` na volta, mas não dizem que esse log (com `--log`, sobrescreve o da branch) não serve ao `forge-check entrega --mutantes`; a volta da entrega pede a spec inteira. Uma frase nos dois evita a recusa surpresa.

## Parecer
Aprovado no head 32f94b83.

- Escopo: faz o que o cartão pede (sonda S2 do parecer de segurança do PR 1277), nem mais: `RODADA_DIRIGIDA_PARCIAL` (bin/forge-check:4290) recusada em `motivo_da_mutacao` (bin/forge-check:4363), no molde da `RODADA_PARCIAL` do `--ids`; docstring atualizada. 5 linhas de código, dentro do H1.
- Correção: a âncora `(?m)^fora do diff: ` casa só a linha que o `dirigir` imprime (bin/forge-mutante:1317); `isenta fora do diff ·` e `testes fora dos módulos do diff:` não casam. Com `--base` no Base-sha, a spec da branch está no diff (`spec_mudou`), então todos os mutantes dela entram e a rodada legítima não imprime a linha: a regra não recusa a prova normal.
- Risco declarado no corpo (log de `--base <head aprovado>` recusado na volta): confirmado e aceito. A recusa é do lado seguro (a prova da entrega já era a spec inteira, E14.773) e a mensagem diz o que fazer; o que falta é aviso no texto da volta (A1, recomendado).
- Testes: o teste novo reproduz a S2 de ponta a ponta (rodada dirigida rc=0 com `fora do diff: M2 · lib2.py`, `motivo_da_prova` recusa, a spec inteira sem `--base` dá rc=1). Rodei `python3 -m unittest tests.test_forge_mutante_log_branch tests.test_meta85_entrega tests.test_forge_check_entrega`: `Ran 60 tests ... OK`.
- Mutante: `bin/forge-mutante tests/mutantes/v049-entrega-rodada-dirigida.json` → `forge-mutante: pedido=v049 rev=32f94b835ca4 spec=b55866d7…` · o mutante da guarda bin/forge-check:4363 (a rodada dirigida com `fora do diff:` não prova a spec) morreu. Uma guarda mudada, um mutante, teste de comportamento do ramo de falha.
- Commits: um commit, Conventional Commits em português; fragmento em `changelog.d/`, sem `CHANGELOG.md` nem versão. Neutro (`R-NEUTRO`), sem custo (`R-CUSTO`), só aperta (sem `afrouxa-regra`).
