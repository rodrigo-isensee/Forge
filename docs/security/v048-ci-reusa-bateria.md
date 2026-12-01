---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-ci-reusa-bateria
commit: 6d69ac62a7296a915057e3f46dc8cad4816caf35
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 (PR #1072, selo da árvore testada, 1ª rodada, E14.869)

Escopo: diff `7cc653a3...6d69ac62` (`.github/workflows/ci.yml`, `scripts/arvore-testada.py`, testes e spec de mutante). CI: `gh pr checks 1072` no head com as 5 partes, o teto de pulados, `bateria (passos|pareceres|verificações longas|python 3.14)` e `árvore já provada na develop` em pass; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

Gatilhos: pipeline de CI (portão que pula a suíte do push na develop), token do workflow (`actions: read`), controle que afrouxa a prova da árvore (R-FLUXO).

## Achados

## Sondas

## Detalhe
Pergunta do brief: o autor do PR consegue forjar o selo para pular a suíte da develop? Não sem editar o `ci.yml`, e editar o `ci.yml` não é ganho novo.

- Origem do valor: `ci.yml:252-255` calcula `HEAD^{tree}` logo depois do checkout, antes de qualquer código do PR rodar; o nome do passo final (`ci.yml:312-320`) lê `steps.testada.outputs`, que os passos seguintes (que rodam `scripts/` do PR com o token) não conseguem reescrever (`GITHUB_OUTPUT` é por passo; `GITHUB_ENV` não entra no nome). O passo é o último e tem `if:` sem função de estado: qualquer passo anterior vermelho o pula e o selo some (falha fechada). Sem `uses:`, sem segredo; o valor vai ao `echo` por `env`, sem interpolação no script.
- O que o selo prova: a árvore checada é a do merge de teste (`GITHUB_SHA`), a mesma que todas as pernas do run checam (nenhum checkout com `ref:` próprio no `ci.yml`). O push só aceita quando essa árvore é igual à do commit da develop (`arvore-testada.py:230`), então o conteúdo testado é byte a byte o enviado, `ci.yml` incluso. Por isso dispensar a ancestralidade (`:170`, `:220`) quando a árvore é selada não abre caminho: a igualdade de árvore é a garantia mais forte das três.
- Forja pelo `ci.yml` do PR: o run de `pull_request` executa o `ci.yml` do merge de teste; um `ci.yml` alterado que imprima árvore arbitrária só passa se essa árvore for a do commit mesclado, que então carrega o mesmo `ci.yml` alterado, visível no diff revisado e executado de novo no próprio push da develop. Mesmo limite de confiança do caminho anterior (o job `bateria` já vinha do run do PR); não é ganho novo.
- Seleção do run e do job: mantidas as guardas do A1 do #929 e do #932 (PR do mesmo repositório, base develop, `merge_commit_sha`, ramo só para develop, run mais recente do `ci.yml` de `pull_request` no head). O selo exige um único job `árvore já provada na develop` no mesmo `run_id` e tentativa, com um único passo de prefixo `árvore testada ` em success e nome exato; os 15 casos de `test_e14_839_sem_selo_ou_selo_que_nao_vale_roda_a_suite_inteira` cobrem outro run, outra tentativa, outro head, duplicados, vermelho e pulado. Re-run parcial que deixe o job do selo em tentativa anterior só desliga o reaproveitamento.
- Encadeamento com o CI-SEM-REPETIR: num envio só de parecer, o run sela a árvore nova com a suíte do run anterior de mesma base; a diferença fica restrita a parecer `.md` fora de `tests/`, a mesma equivalência já aceita no caminho de árvore igual. Sem ganho novo.

Rodados aqui: `tests.test_arvore_testada -k e14_839 -k qualquer_falta` (4 OK) e `tests.test_suite_partes -k e14_839` (1 OK); a suíte inteira é a do CI acima.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Linter de workflows e varredor de segredos ausentes no PATH desta estação (lacuna; revisão manual do diff do workflow).
