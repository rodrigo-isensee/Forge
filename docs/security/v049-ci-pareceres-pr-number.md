---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-ci-pareceres-pr-number
commit: 9657a5966f1817dde927919a8532a393f63efc67
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049 (E1.1760, PR 1431: PR_NUMBER no passo pareceres do CI)

## Gatilhos
Gatilhos: workflow de CI (passo do job `pareceres` do `.github/workflows/ci.yml`), controle do Forge (entrada da catraca).

## Escopo e verificação
- ci: 9657a5966f1817dde927919a8532a393f63efc67 verde
- Diff `45d1c8ef..9657a596` lido inteiro (4 arquivos, 26 linhas); `gh pr view 1431 --json headRefOid` = `efefb9b3`, e depois de `9657a596` só os pareceres de review e QA (`docs/reviews/`, `docs/qa/`).
- Run 49076863856 do head `9657a596`: `completed/success`, suíte 10/10, instalação, verificações longas e teto de pulados verdes.
- Teste novo: `python3 -m unittest tests.test_ci_workflow.PareceresEnvTest` OK.

## Leitura
1. `.github/workflows/ci.yml:729`: `PR_NUMBER` vem de `github.event.pull_request.number`, inteiro do evento, definido pela plataforma e não pelo autor do PR; entra só por `env:` e não é interpolado no `run:` (sem injeção de expressão no shell). Igual ao passo Publicações (`ci.yml:680`).
2. O gatilho do workflow é `pull_request` (`ci.yml:24`), não `pull_request_target`; o job `pareceres` (`ci.yml:641`) mantém as permissões mínimas, e o passo roda o script da base com `env -u TOKEN_DE_LEITURA` (`ci.yml:741`): o número do PR não amplia o que o script alcança nem expõe segredo.
3. A catraca já lê `PR_NUMBER` no `--pr` (`tests/catraca.py:2659`); a variável passa a chegar ao modo pareceres sem mudar a decisão de nenhum portão neste PR (o uso é do PR-4). Afrouxamento nulo: nenhuma linha de controle saiu.
4. `PareceresEnvTest` recorta o `env:` do passo pelo `id` e exige `HEAD_REPO`, `BASE_REPO`, `PR_NUMBER` e `HEAD_REF`; o M1 (`tests/mutantes/v049-ci-pareceres-pr-number.json`) remove a linha e o teste cai (conferido no review).

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas de varredura de workflow, de segredos e de SAST ausentes no PATH desta estação (lacuna registrada; leitura manual do diff, que não tem segredo nem dependência nova).
