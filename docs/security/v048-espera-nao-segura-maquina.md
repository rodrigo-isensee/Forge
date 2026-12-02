---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-espera-nao-segura-maquina
commit: 41d4c80c10783682ba05373ab1c40914168fdab6
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048, PR 1117 (Espera não segura máquina, E14.1239)

Escopo: diff `ae642996..41d4c80c` contra a `develop` (`.github/workflows/espera.yml`, `docs/protecao-de-branch.md`, `tests/test_espera_amarela.py`, mutantes e fragmento do changelog). O commit `41d4c80c` só mexe em `tests/mutantes/`; o workflow revisado é o de `295eab59`.

- ci: 41d4c80c10783682ba05373ab1c40914168fdab6 verde via fb38ea8c45e2b1fbe8ed3cef2280c2e9c68f5263

Evidência do CI: no head `41d4c80c`, run CI 46785082536 `success` e run Catraca 46785082739 `success` (os dois com `headSha` 41d4c80c), todos os jobs da suíte, `bateria (verificações longas)` (actionlint e zizmor fixados por checksum, `.github/workflows/ci.yml:540`) e `catraca (conferência)` em `pass`; os status de espera ficaram pendentes nesse sha. No head `fb38ea8c` (diff desde `41d4c80c` só em `docs/qa/`, `docs/reviews/` e `docs/security/`), `gh pr checks 1117` todo em `pass`, inclusive `bateria (espera parecer)` e `catraca (espera rótulo)`. Rodei `tests/test_espera_amarela.py` na cópia: 17 testes, OK.

## Gatilhos
Gatilhos: CI/CD (workflow com `workflow_run` e `statuses: write`), proteção de branch (status ao lado dos checks exigidos).

## Achados

## Sondas

## Detalhe dos achados
Sem achado. As quatro perguntas do pedido, com a evidência:

1. **`workflow_run` com PR de fork.** O job não faz checkout, não baixa artefato e não usa ação (`.github/workflows/espera.yml:42-71`, preso por `tests/test_espera_amarela.py:133` e `:179`): nenhum byte do PR é executado com o token da base. Os únicos dados do run que o job consome são os nomes dos jobs verdes, comparados por igualdade exata (`grep -qxF`, `espera.yml:59,65`) com literais fixos. O `if` (`espera.yml:36`, preso por `test_7`) exige `workflow_run.event == 'pull_request'` e `head_repository.full_name == github.repository`; em fork (ou fork apagado, `null`) a condição é falsa e o job nem sobe. Isso importa porque o PR de fork roda o `ci.yml` da própria fork e poderia renomear jobs; sem o filtro, o efeito máximo seria um status cosmético, e com ele nem isso. Nenhum segredo além do `GITHUB_TOKEN` entra no job.
2. **Permissões mínimas.** Nível do workflow `contents: read` (`espera.yml:29-30`); o job troca por `actions: read` (ler os jobs do run) e `statuses: write` (gravar o sinal), `espera.yml:39-41`, presos por `test_1`. `timeout-minutes: 5`, sem `continue-on-error` (`test_8`). O `ci.yml` e o `catraca.yml`, que rodam código do PR, seguem sem escrita (`test_9`).
3. **Valor do evento em `run:`.** Nenhuma expressão `${{ }}` no bloco `run:` (`test_3`); `head_sha`, `name`, `id` e `conclusion` entram por `env:` (`espera.yml:44-50`) e são usados entre aspas; `FLUXO` passa por `case` com saída em valor desconhecido (`:53-57`); o filtro do `jq` lê `env.CONTEXTO`. O grupo de `concurrency` (`:26`) usa `head_sha` e `name`, mas não é shell; o pior efeito de um nome estranho seria só o agrupamento, com `cancel-in-progress: false`.
4. **Forjar o status para liberar o merge.** O job só grava `bateria (espera parecer)` ou `catraca (espera rótulo)` (contexto saído do `case`, `test_4`), só `pending` ou `success` (`test_5`), só no `head_sha` do run do evento (`test_6`); nunca o contexto exato `bateria` nem `catraca`. Como o status do `GITHUB_TOKEN` sai com a fonte GitHub Actions, essa trava de literal é o que impede o job de satisfazer o check exigido, cuja fonte fixada está em `docs/protecao-de-branch.md:22`; ela está presa por teste. Melhora de postura em relação à versão anterior: com `pull_request`, um PR do próprio repositório rodava o `espera.yml` da sua branch com `statuses: write` e poderia trocar o literal por `bateria`; com `workflow_run`, só roda o arquivo da branch padrão, e a mudança precisa passar por merge na `main`.

Fora de segurança (efeito só cosmético, sem caminho de ataque): run antigo de Catraca que conclui depois de um mais novo, ou re-run de run antigo, pode deixar o sinal amarelo desatualizado num head; o check exigido não muda. Fica para o `tech-lead` se quiser.

A supressão `zizmor: ignore[dangerous-triggers]` é por linha, só no gatilho, com justificativa (`espera.yml:20`, `test_7c`), e os controles que a justificam estão provados acima; aceito a supressão.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: `actionlint`, `zizmor` e `gitleaks` não estão no PATH desta estação (lacuna registrada; não instalei, `R-CUSTO`); actionlint e zizmor rodaram no CI do head, verdes. Revisão manual do workflow e `tests/test_espera_amarela.py` rodado localmente.
