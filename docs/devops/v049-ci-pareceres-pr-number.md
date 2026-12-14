---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-ci-pareceres-pr-number
commit: 9657a5966f1817dde927919a8532a393f63efc67
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-13
---
# Review de devops: v049-ci-pareceres-pr-number

- ci: 9657a5966f1817dde927919a8532a393f63efc67 verde

## Achados
- A1 (recomendado) .github/workflows/ci.yml:729 · `actionlint` e `zizmor` ausentes no PATH desta estação; o diff (1 linha de env) foi lido à mão. Quem instala é `scripts/preparar-estacao.sh`.

## Detalhes
Aprovado. O diff do workflow é uma linha: `PR_NUMBER: ${{ github.event.pull_request.number }}` no `env:` do passo `pareceres` (ci.yml:729). O valor é um inteiro do evento, nunca interpolado em `run:`; chega por variável de ambiente, como o checklist de `ci-cd` pede. `permissions`, SHAs de ações, `timeout-minutes`, `continue-on-error` e checks intocados. O passo roda o script da base, que já lê `PR_NUMBER` em `tests/catraca.py` (linhas 1677, 1696, 1818); sem a variável, o PR-4 receberia vazio.

Teste e mutante: `PareceresEnvTest` exige `HEAD_REPO`, `BASE_REPO`, `PR_NUMBER` e `HEAD_REF` no env do passo; rodei `python3 -m unittest tests.test_ci_workflow` (40 testes, OK). O mutante em `tests/mutantes/v049-ci-pareceres-pr-number.json` remove a linha do env e é barrado por esse teste. Nada afrouxa a catraca nem `tests/config.json`.

Conferência do CI no sha 9657a596: todos os check-runs concluídos e verdes (suíte 1 a 10 de 10, passos, pareceres, instalação, teto de pulados, árvore já provada, verificações longas); `bateria (suíte verde, falta parecer)` e `catraca (conferência verde, falta rótulo)` esperam parecer e rótulo. Depois desse sha há só commits de parecer (docs/reviews e docs/qa), conferidos por `gh api compare`.

Pendência fora do código: mudança em arquivo protegido de `.github/` pede o rótulo `afrouxa-regra` do dono no PR (a catraca o exige, sem afrouxamento real), e o envio do workflow é feito pelo dono, pois o token do bot não tem o escopo `workflow`. Avisar o `tech-lead`.

Ferramentas: `python3 -m unittest tests.test_ci_workflow`; faltaram `actionlint` e `zizmor`.

## Custo e rollback
Sem minutos nem recurso novo (`R-CUSTO`). Rollback: reverter o commit; o passo volta a não receber `PR_NUMBER`.
