---
tipo: revisao-devops
contrato: 1
pedido: release-0.48.9
branch: melhoria/v049-marca-0489
commit: 0c7c4366aa97a564b7722fb131fcacb2c3fdef0b
parecer: aprovado
revisor: devops-engineer
data: 2026-12-04
---
# Parecer de devops: release-0.48.9

Marca da 0.48.9 (PR 1197) e a leva `origin/main..head` (172 arquivos). Sem suíte, mutante nem teste rodados aqui (ordem do dono sobre memória); a execução vale pelo CI do PR. Desde o Revisar-sha só entraram documentos (pareceres e a correção de formato 22f07e18).

## Escopo de infraestrutura da leva
- Um único workflow mudado: `.github/workflows/espera.yml` (E1.171, espera de 404 na abertura do PR). Sem Dockerfile, compose nem IaC; sem script de instalação ou de ambiente mudado.
- `espera.yml`: `permissions` mínimas (`contents: read` no topo; `actions: read` e `statuses: write` no job), `timeout-minutes: 5`, `concurrency` por sha, entrada via `env` (nada interpolado em `run:`), sem ação de terceiros nova, sem `pull_request_target`, sem escrita na `main` (`R-MAIN`).
- Falha fechada preservada: só o `HTTP 404` tem 3 tentativas (5 s entre elas, 10 s no total, abaixo do timeout de 5 min); outro erro ou 404 persistente sai vermelho e nunca grava success nem pending sem ter lido os jobs. Sem `continue-on-error` nem check pulado (`R-VERIFY`). Custo: nenhum run novo (`R-CUSTO`).
- `bin/*` e `hooks/*` mudados (forge-abrir-pr, forge-check, forge-doutor, forge-fechar, forge-mutante, forge-testes, forge_pareceres, forge_versoes): sem `shell=True`, `os.system`, download nem URL nova no diff; os Python compilam (`ast.parse`). Mudança de comportamento é matéria dos pareceres de review e QA.
- Catraca: `espera.yml` é arquivo protegido; confirme o rótulo `afrouxa-regra` no PR se a catraca o pedir (aviso ao `tech-lead`); o check `catraca` está verde no head.

## Achados
- A1 (recomendado) .github/workflows/espera.yml:1 · `actionlint` e `zizmor` ausentes nesta estação; o workflow mudado não passou por eles aqui. Instalar por `scripts/preparar-estacao.sh` e conferir o `espera.yml` no CI.

## Pendência de evidência
O CI do head 22f07e18 estava em andamento (suítes pendentes; `bateria (pareceres)` vermelho porque ainda não havia este parecer de devops). A aprovação vale com o CI do head todo verde antes do merge do dono.
