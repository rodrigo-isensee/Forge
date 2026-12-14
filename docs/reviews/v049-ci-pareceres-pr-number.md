---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-ci-pareceres-pr-number
commit: 9657a5966f1817dde927919a8532a393f63efc67
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (E1.1758, PR 1431: PR_NUMBER no passo pareceres do CI)

## Escopo lido
Diff `45d1c8ef..9657a596` (4 arquivos, 26 linhas): `.github/workflows/ci.yml:729` (1 linha de env), `tests/test_ci_workflow.py` (`PareceresEnvTest`), `tests/mutantes/v049-ci-pareceres-pr-number.json` (M1) e `changelog.d/v049-ci-pareceres-pr-number.md`. `gh pr view 1431 --json headRefOid` = `9657a596…`; sem commit novo depois do head revisado.

## Verificação
- ci: 9657a5966f1817dde927919a8532a393f63efc67 verde
- `gh pr checks 1431`: run 49076863856, headSha 9657a596, conclusão success; suíte 10/10, instalação, verificações longas, teto de pulados e catraca (conferência) verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam este parecer e o rótulo do dono.
- Teste novo: `python3 -m unittest tests.test_ci_workflow.PareceresEnvTest` OK.
- Mutante declarado: `bin/forge-mutante tests/mutantes/v049-ci-pareceres-pr-number.json` → `M1 · morreu · .github/workflows/ci.yml:729`; `--cobertura --base 45d1c8ef` → `coberta · .github/workflows/ci.yml:729`.

## Leitura
1. Faz o que o item pede: o passo `pareceres` ganha `PR_NUMBER: ${{ github.event.pull_request.number }}`, igual ao passo Publicações do PR (`ci.yml:680`); a catraca já lê `PR_NUMBER` no `--pr` (`tests/catraca.py:2659`) e `HEAD_REPO`/`BASE_REPO`/`HEAD_REF` no modo pareceres, então o teste exige exatamente o que o script consome.
2. Sem expansão em shell: o valor vem por env, não interpolado no `run:`; número do PR é inteiro do evento, sem superfície de injeção.
3. Teste de comportamento sobre o env do passo (não lê texto solto da fonte: recorta o bloco `env:` do passo pelo `id`), e o M1 prova que ele cai sem a linha.
4. Arquivo protegido: a catraca pede o rótulo do dono; não há afrouxamento (só acréscimo de variável), conforme o item. Pipeline tem parecer do `devops-engineer` à parte (R-REVIEW), citado, não refeito.
5. Tamanho (H1): 1 linha de código, um comportamento.
6. Commits em Conventional Commits em português, um por mudança coerente; fragmento de changelog presente, sem editar o `CHANGELOG.md`.

## Parecer
Aprovado. Mudança mínima, coberta por teste e mutante morto, com o CI do head verde.
