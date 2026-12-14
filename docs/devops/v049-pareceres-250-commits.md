---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-pareceres-250-commits
commit: a4d79f8976d4226bc0e60ccab84d5a544dd1d20f
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-14
---
# Review de devops: v049 (PR 1454, volta 1, só o delta; E1.2132)

## Achados
- A1 (recomendado) .github/workflows/ci.yml:658 · O job tem `timeout-minutes: 5` e o passo Publicações faz 1 chamada de statuses por commit, até 1000 em série; perto do teto pode estourar o prazo (cai fechado, sem furo). Medir no 1º PR grande.

## Detalhes
Aprovado. O delta desde o parecer anterior (50744dd6 a a4d79f89) toca `ci.yml` (só um comentário do A6, linha 722), o teste e o mutante; o resto do passo (ci.yml:703-710) já fora lido na volta 0.
- Com 250 commits ou mais, a lista passa a vir de `git rev-list --reverse HEAD^1..HEAD^2` (checkout com `fetch-depth: 0`, ci.yml:670). Falha fechada: o segundo pai tem de ser o head do PR, a lista tem de ter a forma de SHA e de 250 a 1000, e o head tem de estar nela. `set -eo pipefail` (ci.yml:685) faz o `rev-list` falho cair na mensagem da lista.
- Sem entrada não confiável em `run:`, sem permissão nova (`contents`, `checks`, `statuses`, `issues`, `pull-requests`: read), sem segredo novo, sem escrita na `main` (`R-MAIN`), sem `continue-on-error` nem teste pulado (`R-VERIFY`).
- Custo (`R-CUSTO`): zero. Nenhum job, matriz, cache ou artefato novo. Só o PR com 250 commits ou mais faz mais chamadas à API, e o limite de 1000 por hora do token é descrito no comentário e cai fechado.
- Teste: `tests.test_ci_workflow` 47 testes OK no worktree (inclui os ataques do git com menos commits que a API, segundo pai errado e `rev-list` falho; ambiente de git isolado).
- Ferramentas: `shellcheck` presente; `actionlint` ausente na estação (achado do parecer; instala `scripts/preparar-estacao.sh`), então a sintaxe do workflow ficou coberta só pelos testes que leem o YAML. `zizmor` não rodado.
- Arquivo protegido de `.github/`: avisar o `tech-lead` do rótulo `afrouxa-regra` se a catraca o pedir; o delta endurece, não afrouxa.

## Custo e rollback
Zero minuto novo de CI. Rollback: reverter o commit do `ci.yml` (volta à falha fechada em 250 ou mais commits); sem migração nem estado.
