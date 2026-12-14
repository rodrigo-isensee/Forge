---
tipo: revisao-devops
contrato: 1
pedido: release-0.49.8
branch: melhoria/v049-release-0498c
commit: c5e93e88d725d684c525dd7fcc104a82a2c4f5e2
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-14
---
# Review de devops: release-0.49.8

- ci: c5e93e88d725d684c525dd7fcc104a82a2c4f5e2 verde

## Detalhes
Revalidado por delta no `c5e93e88` (anterior `cd68a8f9`). Só `.github/workflows/ci.yml` mudou no domínio (veio da `develop`, por isso `forge-check parecer delta` não o conta). Nenhum `Dockerfile*`, `compose*`, IaC nem `dependabot.yml` muda.
- `ci.yml` (job `bateria (pareceres)`, passo de publicações, E1.1965): com 250 commits ou mais a lista vem do git (`HEAD^1..HEAD^2`), pois a API corta em 250. Falha fechada: o segundo pai do checkout (`fetch-depth: 0`) tem de ser o `HEAD_SHA`, e a lista do git não pode ter menos de 250 nem mais de 1000. Só valores de `env:` e refs fixas, nenhuma entrada não confiável em `run:`; `permissions` e ações (SHA) inalteradas. Risco declarado no comentário: até 1000 leituras de statuses perto do limite horário do token; estouro derruba o passo fechado, sem verde falso (`R-VERIFY`). Custo zero (`R-CUSTO`); rollback: reverter o commit.
- `actionlint` e `zizmor` ausentes nesta estação (achado conhecido; instala `scripts/preparar-estacao.sh`); o CI verde no head exerceu o passo e a sintaxe.

Parecer anterior (cd68a8f9), mantido:
Aprovado. Leva `origin/main..cd68a8f9`: o delta de pipeline é só `.github/workflows/ci.yml` e `.github/workflows/diario.yml`; nenhum `Dockerfile*`, `compose*`, IaC nem `dependabot.yml` muda.

- `ci.yml` (2 jobs): o `apt-get update` passa a ler só `ubuntu.sources` (`Dir::Etc::sourcelist`, `sourceparts=/dev/null`), de modo que um repositório de terceiros do runner fora do ar não derruba o passo (CI-APT-MICROSOFT-403). O `set -euo pipefail`, a instalação dos pacotes e as conferências do `env -a` continuam reprovando se faltar pacote: sem `continue-on-error`, sem check desligado (`R-VERIFY`). O CI do `cd68a8f9` (run 49191669814, push na develop) passou, o que prova que o arquivo de fontes existe no runner `ubuntu-26.04`.
- `ci.yml` (job catraca): `PR_NUMBER` vem de `github.event.pull_request.number` (número, não texto livre) em `env:`, sem interpolação em `run:`; é a variável que `tests/catraca.py` já lê. Sem mudança de `permissions`.
- `diario.yml`: `mutantes` vira matriz `parte: [1,2,3]` com `fail-fast: false`; `PARTE` entra por `env:` e é validada (fora de 1 a 3 sai com 1, sem fatia vazia verde). A fatia do dia se reparte por `% 3`, cobrindo a união sem repetir. O job `cartao` depende de `mutantes`, cujo resultado agrega a matriz, então a issue abre se qualquer parte quebrar. `timeout-minutes: 60` e as `permissions` ficam como estavam; o nome do job muda (parte N/3), e nenhum check exigido o cita (o diário roda só na develop, não é check de PR).
- Ações: nenhuma nova nem alterada (continuam fixadas por SHA). Nenhum `pull_request_target`, segredo novo, escrita na `main` ou publicação (`R-MAIN`).
- Regras afrouxadas: nenhuma na parte de pipeline; o afrouxamento declarado da leva (PRs 1417 e 1444) é da tabela do review.
- Ferramentas: `actionlint` e `zizmor` ausentes nesta estação (não rodados); a leitura foi manual do diff e o CI verde cobre a sintaxe do `ci.yml`. O `diario.yml` só roda agendado: a matriz não foi exercida num run, risco baixo e o `cartao` avisa se quebrar.

## Custo e rollback
Custo: a matriz do diário triplica os jobs, mas reparte o mesmo trabalho (minutos totais próximos, mais o setup de 3 jobs por dia, uma vez por dia na develop); nada pago novo (`R-CUSTO`). Rollback: reverter o commit dos dois workflows e reenviar (volta ao `apt-get update` completo e ao job único); sem migração nem estado.
