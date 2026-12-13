---
tipo: revisao-devops
contrato: 1
pedido: release-0.49.5
branch: melhoria/release-0.49.5
commit: ac420853bacc1a6b709e7330b20e1247725251fc
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-09
---
# Review de devops: leva da 0.49.5 contra a main (E2.3)

Escopo: `origin/main..ac420853` (a `develop` até a marca #1370), a visão da leva inteira; o código de cada item já tem seus pareceres. O topo 74b27f6d (#1374) só traz pareceres, sem `.github/`, container ou IaC.

- ci: ac420853bacc1a6b709e7330b20e1247725251fc verde

## Conferência
- Superfície de devops: `git diff origin/main ac420853 --name-only` toca em `.github/` só `.github/workflows/ci.yml` (+52 -1, commits 952ba7d3, 6223dcae e 43fb2a0f, do #1340). Nenhum `Dockerfile*`, `compose*`, `dependabot.yml`, `.devcontainer*` ou IaC. `.github/` não mudou desde o commit 0b708abf, que o parecer `docs/devops/v049-catraca-publicacoes-ci.md` aprovou.
- Checklist do workflow no diff: o job `pareceres` ganha `statuses`, `issues` e `pull-requests` em `read` (só leitura, no job, `contents: read` mantido); `timeout-minutes: 5` já no job; passo novo sem segredo (usa `github.token` por `env`; PR, repositório e sha vão por variável de ambiente, nada de entrada não confiável em `run:`); falha fechada em leitura que falha, em mais de 3 páginas e em 250 commits ou mais; sem `continue-on-error`, `[skip ci]`, `pull_request_target`, ação nova (a `setup-python` segue por SHA) nem escrita na `main` (`R-MAIN`, `R-VERIFY`). O `--publicacoes` só vai ao script se o `--help` o declara. O YAML carrega sem erro.
- Custo (`R-CUSTO`): nenhum runner, serviço ou cache novo; o passo faz uma leitura de statuses por commit (no máximo 300) dentro do job de menos de um minuto que já existia.
- `scripts/abrir-pedido-release.py` e os `bin/` alterados são código da fábrica, fora do pipeline; não há mudança de deploy, ambiente, release automatizada ou rollback na leva.
- CI no ac420853: push na `develop` (run 48393218516) `success`; PR #1370 com Catraca, Obsoletas e CI `success`. A suíte é do CI, não foi rodada aqui.
- Versão e CHANGELOG: conferidos no parecer de review da leva (E2.1), sem repetir.

## Resumo
Aprovado. A leva muda um único workflow, já revisado e com permissões mínimas; sem container, IaC nem custo novo.

## Achados
- A1 (recomendado) .github/workflows/ci.yml:667 · `actionlint` e `zizmor` ausentes na estação (só o `shellcheck` está instalado), então o workflow não passou pelo lint de Actions aqui; quem instala é `scripts/preparar-estacao.sh`. Já era recomendado do #1340.
