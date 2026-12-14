---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutacao-no-ci
commit: 26ca0adba3a7a407d1e66a36b112f802e1ad1650
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (E1.2155, PR 1447, revalidação depois da volta 2, E1.1941)

Head conferido: `gh pr view 1447 --json headRefOid` = 26ca0adba3a7a407d1e66a36b112f802e1ad1650, sem commit depois do revisado.

- ci: 26ca0adba3a7a407d1e66a36b112f802e1ad1650 verde
  (run 49300221392, headSha confere, conclusion success; todos em pass, fora `bateria (espera parecer)`, pendente por desenho; a perna `mutação (specs do diff) (tests/mutantes/v046-ci-lote-e1.json)` em pass, 39 s)
- contagem: 0 bloqueante, 1 recomendado
- delta lido: `forge-check parecer delta docs/reviews/v049-mutacao-no-ci.md`, intervalo a8be3edf..26ca0adb, no domínio: `.github/workflows/ci.yml`, `tests/mutantes/v046-ci-lote-e1.json`, `tests/test_ci_mutacao_job.py`, `tests/test_suite_partes.py`

## O que a volta fechou
- A3 da segurança (spec que some da matriz): .github/workflows/ci.yml:828-832 lista todo `.json` sob `tests/mutantes/` (o `**/` do glob casa também o topo) e reprova com `exit 1` o nome fora de `[A-Za-z0-9._-]` ou em subpasta, em vez de cair na perna vazia. O `git diff` deixou de ter `|| true`: erro dele agora derruba o passo (fecha em falha). A linha vazia de `printf` fica fora do `grep -v`.
- Teste de comportamento: tests/test_ci_mutacao_job.py:52 roda o script real do passo num repositório git temporário e prova a reprovação (subpasta, espaço, `$`) com o nome na saída; o helper não quebra mais por arquivo de saída ausente, e a asserção reprova no lugar.
- A4 da segurança (forma da linha do id): `partir_o_ci` (tests/test_suite_partes.py:574) aceita aspas, espaço antes da quebra e comentário; as sondas S4 a S6 viraram subTest com `assertNotEqual` provando a troca (tests/test_suite_partes.py:809).
- Guardas do diff: os mutantes de `exit 1` → `exit 0` (.github/workflows/ci.yml:832) e do `if` do job `mutacao` (.github/workflows/ci.yml:842) declarados em `tests/mutantes/v046-ci-lote-e1.json`, mortos pelos testes de :52 e :59; o job `mutacao` rodou a spec no head e passou. As três isentas trazem motivo e a catraca (conferência) passou no head.
- Testes afetados, rodados aqui: `tests.test_ci_mutacao_job` e `tests.test_suite_partes.FiacaoDoCI`, 31 testes, OK.

## Achados
- A1 (recomendado) .github/workflows/ci.yml:808 · O `if` da lista inverteu os operandos (único dos 10 iguais no ci.yml) só para a isenta achar um trecho único; código moldado à ferramenta. Um mutante declarado nessa linha já morre no teste de tests/test_ci_mutacao_job.py:59 e dispensa a isenta e a forma diferente.

## Parecer
Aprovado. O delta fecha o A3 e o A4 da segurança com teste de comportamento do ramo de falha e mutante por guarda; o A1 acima é de legibilidade, sem defeito, e vira cartão depois do merge. O recomendado da rodada anterior (nome da perna vazia da matriz) segue para cartão, fora deste delta.
