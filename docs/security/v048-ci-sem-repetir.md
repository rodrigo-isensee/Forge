---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-ci-sem-repetir
commit: 6d3fdc2a07b4e528970586a62b48ef06ac3a5325
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 E14.406 (CI-SEM-REPETIR, E14.373), PR #1015, 1ª rodada no 6d3fdc2a

## Gatilhos
Gatilhos: workflow de CI (o passo que decide pular a suíte exigida), dados lidos da API do GitHub como prova, controle do Forge (check exigido `bateria`)

- ci: 6d3fdc2a07b4e528970586a62b48ef06ac3a5325 pendente (run 46271401940: as 5 partes da suíte ainda em espera na revisão; baterias, árvore e instalação passam)

## Achados
- A1 (bloqueante) .github/workflows/ci.yml:278 · o filtro de "mesma base" lê `.pull_requests[].base.sha` do run anterior, mas a API devolve o estado atual do PR, não a base do run: com a develop avançada (merge sem exigir branch atualizada), um envio só de docs reaproveita o verde de outra base (S1).
- A2 (bloqueante) .github/workflows/ci.yml:277 · a exclusão pega docs/security e docs/devops inteiros, inclusive arquivos que a suíte lê (`_modelo.md`, `pp1-pre-push.patch`, pareceres citados em teste); a mudança neles pula a suíte e o teste que quebraria não roda, fora das 4 classes do passo novo (S2, S3).

## Sondas
- S1 · `gh api repos/<repo>/actions/runs/46264002128 --jq '{head_sha,prs:[.pull_requests[]|{base:.base.sha,head:.head.sha}]}'` · espera: head e base do PR no momento do run (head 4be9d81f) · obtido: head_sha 4be9d81f, mas pull_requests.head f9c2ad77 e base e4e7db5b, o head e a base atuais do PR #1013
- S2 · cópia do 6d3fdc2a, `echo x >> docs/security/_modelo.md`, commit, `git diff --quiet HEAD~1 HEAD -- . <as 5 exclusões da linha 277>` · espera: rc 1 (a suíte roda) · obtido: rc 0 (a suíte seria pulada)
- S3 · na mesma cópia, `python3 -m unittest tests.test_modelos_citados` e as 4 classes do passo da linha 409 · espera: o passo novo pega a quebra · obtido: as 4 classes OK; test_modelos_citados FAILED (failures=1)

## Detalhe dos achados
Li o diff inteiro (`git diff 6cf0da50..6d3fdc2a`: `ci.yml` +21/-1, `tests/test_ci_workflow.py`, mutantes, `docs/devops/ci-tempos.md` e o fragmento do changelog). O que está certo: a falha é fechada. Sem `ANTES` local, com erro de API ou com resposta fora de `^[0-9]+$`, o resultado é `provada=false`. Fork fica de fora pelo `HEAD_REPO = REPO` e pelo `head_repository.full_name`. O workflow é conferido pelo `path`, o evento só pode ser `synchronize` e a base, só `develop`. O jq lê `env.REPO` e `env.BASE_SHA` sem interpolar nada, e as variáveis do shell estão entre aspas. Nenhuma permissão nova (`actions: read` já existia no job `arvore`) e nenhum custo novo (R-CUSTO).

**A1 · base de outro momento (média).** Evidência: `ci.yml:278` (o `index(env.BASE_SHA)` sobre `.pull_requests[].base.sha`) e a S1. O campo `pull_requests` do run é calculado na hora da consulta: um run antigo mostra o head e a base atuais do PR. Então o filtro sempre casa com a `base.sha` do evento novo. O run do `pull_request` testa o merge `refs/pull/N/merge` (head + base daquele momento), e o `git diff ANTES HEAD_SHA` compara só os heads. O ruleset da develop tem `strict_required_status_checks_policy: false`, ou seja, não exige a branch atualizada. Caminho: o PR fica verde sobre a develop em B1. Outro PR entra e a develop vai a B2. O autor (ou um revisor) envia só um parecer. O `synchronize` traz `base.sha = B2`, o filtro passa, a suíte não roda sobre merge(head, B2), e a `bateria` fica verde. Depois do merge, o `arvore-envio` do push na develop (`arvore-testada.py --do-pr`) aceita o run do PR com a `bateria` verde e a mesma árvore e também pula a suíte. A combinação nunca testada vira a prova da develop para a homolog e a main. Quem: qualquer envio do mesmo repositório, sem má-fé. Ganho: código quebrado na branch de integração com todos os checks verdes. É o "de outra base" que o brief proíbe. Correção mínima: o run grava a base que testou num registro que não muda depois, por exemplo um artefato de 1 byte com o nome `base-<BASE_SHA>`, enviado pelo job `arvore` de todo run de PR. O reaproveitamento então exige o artefato `base-$BASE_SHA` em `GET /actions/runs/$run/artifacts` (o `actions: read` já basta). Sem o registro, `provada=false`. Um teste de mesa precisa de um run cujo `pull_requests` traga a base atual e um artefato de outra base, e esperar `provada=false`. Esforço P. Dono: devops-engineer (workflow protegido; quem envia é o dono).

**A2 · arquivo lido pela suíte tratado como não-código (média).** Evidência: `ci.yml:277` e as S2/S3. A suíte lê, da raiz, estes arquivos dentro das pastas excluídas (lista completa achada pelo grep em `tests/`):
- `docs/security/_modelo.md` (`tests/test_modelos_citados.py:47`, `tests/test_volta_por_delta.py:1271`);
- `docs/security/release-0.47.15.md` e `docs/security/heredoc-donos.md` (`tests/test_decisor.py:207-208`);
- `docs/devops/pp1-pre-push.patch` (`tests/test_pre_push_patch.py:24`).

Nenhum deles está nas 4 classes do passo novo (`ci.yml:409`). A regra de envio só de docs que já existe exclui os modelos `_*` e `docs/security/{ameacas,aceites}/` (`ci.yml:17`). A exclusão nova não exclui. Caminho: um envio que altera ou apaga um desses arquivos, como o papel de segurança, que escreve em `docs/security/`, pula a suíte. O teste quebrado não roda no PR nem, pelo `--do-pr`, no push da develop. Ganho: a suíte fica vermelha na develop com o check verde. Isso fere "nenhum teste sai". Correção mínima: só reaproveitar quando todo caminho de `git diff --name-only "$ANTES" "$HEAD_SHA"` casar com `^docs/(reviews|qa|security|devops|pedidos)/[^_/][^/]*\.md$`, ficar fora de `docs/security/ameacas/` e `docs/security/aceites/` e não ter o nome citado em `tests/` (`grep -rqF -- "<nome>" tests/` dá a suíte inteira). Isso cobre os 4 arquivos acima e os que forem citados no futuro. Esforço P. Dono: devops-engineer.

**Fora do delta, sem achado novo:** o passo `arvore` roda `scripts/arvore-testada.py` da branch com o token (`actions: read`). Isso já existia e é limitado pelo mesmo repositório e pela revisão protegida do `ci.yml`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei git, a biblioteca padrão e o `gh`, só em leitura de runs, jobs, PR e ruleset. As sondas rodaram numa cópia descartável no scratchpad. O linter e o auditor de workflows não estão no PATH (lacuna registrada). Não rodei o detector de segredos, porque o diff não traz credencial.
