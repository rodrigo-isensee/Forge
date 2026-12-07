---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-rodada-dirigida
commit: 7ab81379a307493720befb967e9889c86f5aca38
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (E1.793, PR 1288, E1.781, volta 1)

- ci: 7ab81379a307493720befb967e9889c86f5aca38 verde

CI lido: run 47827837869 no head 7ab81379; `gh pr checks 1288` todo pass (suíte 10/10, instalação, catraca (conferência), teto de pulados) fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo.

## Achados
- A1 (recomendado) agents/tech-lead.md:26 · O V2 e a skill de QA (skills/qa-testing/SKILL.md:75) mandam `--base <head aprovado>` na volta, mas não dizem que esse log (com `--log`, sobrescreve o da branch) não serve ao `forge-check entrega --mutantes`; a volta da entrega pede a spec inteira. Uma frase nos dois evita a recusa surpresa.

## Parecer
Aprovado no head 7ab81379 (revalidação, volta 1).

Parecer anterior: aprovado sobre `32f94b83` (commit do parecer `2c5eb08d`). `forge-check parecer delta docs/reviews/v049-entrega-rodada-dirigida.md` (intervalo `32f94b83..7ab81379`; o código muda só em `e5599ba7..7ab81379`, commit `7ab81379`) listou o delta lido: `bin/forge-check`:4290 e 4356-4364, `changelog.d/v049-entrega-rodada-dirigida.md`:2, `tests/mutantes/v049-entrega-rodada-dirigida.json`:7-13, `tests/test_forge_mutante_log_branch.py`:189 e 193-239. O resto da branch fica como lido na rodada anterior. Critério: o mesmo, sem `critério mudou:`.

- Correção: `RODADA_DIRIGIDA = (?m)^base=\S+ mb=` casa a linha que o `dirigir` imprime em toda rodada com `--base` (bin/forge-mutante:1308), antes de qualquer `fora do diff:`; fecha a S3 do parecer de segurança (rodada sem `fora do diff:` mas com `testes fora dos módulos do diff:`). A outra fonte da linha (`base_do_diff`, bin/forge-mutante:818) é da `--cobertura`, que não roda spec: o log já cai antes em "sem a linha `forge-mutante: pedido= rev=`". A rodada da spec inteira, sem `--base`, não imprime `base=`: a prova normal segue aceita.
- Efeito: agora também o `--base <Base-sha>` legítimo é recusado na entrega. É do lado seguro e coerente com E14.773 (a prova é a spec inteira); o QA continua usando `--base` no parecer, fora da entrega. O A1 fica mais relevante e segue recomendado.
- Testes: o teste novo reproduz a S3 de ponta a ponta (`--base` no commit da spec, arquivo do mutante retocado: rc=0, a linha `testes fora dos módulos do diff:` com o teste que mata o equivalente, sem `fora do diff:`, `motivo_da_prova` recusa; a spec inteira dá rc=2, o equivalente invalidado). O teste da S2 teve a mensagem esperada ajustada. Rodei `python3 -m unittest tests.test_forge_mutante_log_branch`: `Ran 12 tests in 11.826s`, `OK`.
- Mutante: `bin/forge-mutante tests/mutantes/v049-entrega-rodada-dirigida.json` → `forge-mutante: pedido=v049 rev=7ab81379a307 spec=2f3899ec…` · o mutante da guarda bin/forge-check:4363 (a rodada dirigida pelo `--base` não prova a spec) morreu. Uma guarda mudada, um mutante, agora com os dois testes de comportamento (S2 e S3).
- Tamanho e commits: 4 linhas de código no delta, dentro do H1; um commit `fix(entrega)` em Conventional Commits em português; fragmento do `changelog.d/` atualizado, sem `CHANGELOG.md` nem versão. Neutro (`R-NEUTRO`), sem custo (`R-CUSTO`), só aperta.
- Achado novo no delta: sem bloqueante e sem recomendado novo.
