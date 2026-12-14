---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-ci-pareceres-pr-number
commit: 9657a5966f1817dde927919a8532a393f63efc67
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: v049 PR_NUMBER no passo pareceres do CI (E1.1759)

- ci: 9657a5966f1817dde927919a8532a393f63efc67 verde

Escopo: diff de 4 arquivos (ci.yml +1 linha, `PareceresEnvTest`, spec do mutante M1, fragmento de changelog). Depois do `Revisar-sha` só entrou o parecer de review (`docs/reviews/`).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.1755: o env do passo `pareceres` traz HEAD_REPO, BASE_REPO, PR_NUMBER e HEAD_REF | `tests.test_ci_workflow.PareceresEnvTest.test_env_do_passo_pareceres_tem_as_variaveis_do_modo` | variável faltando no env (PR_NUMBER) | passou |
| Mutante M1 (remove PR_NUMBER) | mesmo teste | linha de guarda ci.yml:729 | morreu |

## Cenários e resultado real
- Vermelho antes do verde (`bin/forge-testes --vermelho 45d1c8ef --modulos tests.test_ci_workflow`): `vermelho: base=45d1c8efaa78 head=80a46cc200f6 módulos=test_ci_workflow` · `PareceresEnvTest.test_env_do_passo_pareceres_tem_as_variaveis_do_modo · H=ok · B=falha · prova (asserção)`; contagem: prova (asserção)=1.
- Mutação: `bin/forge-mutante tests/mutantes/v049-ci-pareceres-pr-number.json` → `M1 · morreu · .github/workflows/ci.yml:729`. Na 1ª tentativa o forge-mutante recusou por carga (load1/nproc 1.00); esperei e repeti, sem contornar.
- Cobertura de mutantes: `bin/forge-mutante --cobertura --base 45d1c8ef` → `coberta · .github/workflows/ci.yml:729 · tests/mutantes/v049-ci-pareceres-pr-number.json:M1` (uma linha de guarda mudada, um mutante).
- CI: runs CI, Catraca e Obsoletas do `9657a596` concluídos com sucesso; `gh pr checks 1431` verde fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo do dono (arquivo protegido).
- Janela de carga (cgroup, `cpu.stat`): início usage_usec 114980495954 / nr_throttled 176379; fim usage_usec 115950836509 / nr_throttled 176523; mutante e vermelho rodaram com load1/nproc 0.00.
- Sem interface: acessibilidade e E2E não se aplicam (mudança só de workflow).
