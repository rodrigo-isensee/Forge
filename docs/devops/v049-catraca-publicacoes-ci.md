---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-publicacoes-ci
commit: 0b708abf400586bea4dca055823570f944315918
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-08
---
# Review de devops: v049-catraca-publicacoes-ci

## Achados
- A1 (recomendado) .github/workflows/ci.yml:667 · `actionlint` e `zizmor` ausentes na estação; o workflow foi conferido por shellcheck do passo novo e pelos testes, não pelos dois portões. Instalação: `scripts/preparar-estacao.sh`.
- A2 (recomendado) .github/workflows/ci.yml:711 · O passo faz uma chamada de statuses por commit (até 249). Medir no log `publicações: N commits, Ns` e abrir cartão se passar de 20% do tempo do job; já previsto como A6 para o PR-4.

## Detalhes
Aprovado no head de código 0b708abf (PR 1340 inteiro; `ci.yml` é arquivo protegido, o rótulo `afrouxa-regra` é do dono). Os commits acima do 0b708abf só acrescentam pareceres.

Checklist de workflow (`ci-cd`):
- Permissões: o job `pareceres` ganha `statuses`, `issues` e `pull-requests`, todos `read`, ao lado de `contents` e `checks`; nenhum de escrita. O token é o `github.token`, somente leitura em PR de fork.
- Entrada não confiável: número do PR, repositório e sha do head entram por `env`, nunca interpolados em `run:`. Os commits passam por `^[0-9a-f]{40}$` antes de virar parte do caminho da API.
- Falha fechada (`R-VERIFY`): `set -eo pipefail`, a leitura exige array, no máximo 3 páginas e a lista abaixo de 250 commits (a API corta em 250, A1 da volta 3), com o head dentro dela; o JSON só é movido ao destino depois de montado, e o antigo é removido antes. Sem `continue-on-error`, sem `[skip ci]`.
- JSON grande por arquivo e stdin, não por argv do jq (limite de 128 KB).
- Compatibilidade: o `--publicacoes` só é passado se o script da base o declara no `--help`; até o PR-4 o JSON só é gravado, então o veredito do portão não muda (`R-CONFORMIDADE` preservada).
- Custo (`R-CUSTO`): sem job novo, sem artefato, sem cache; só chamadas de leitura à API dentro do job existente. Sem escrita na `main` (`R-MAIN`).
- Ferramentas: `shellcheck -s bash` limpo no passo extraído; `actionlint` e `zizmor` ausentes (A1).

Provas executadas (um por vez, `FORGE_SUITE_PROCS=1`, no 0b708abf): `tests.test_ci_workflow.PublicacoesDoPr` 14 testes OK (inclui os 3 da volta 3); `tests.test_ci_local` 78 testes OK. A suíte inteira fica no CI.

CI: no momento da escrita, a bateria do PR estava em andamento no head atual (só pareceres sobre o 0b708abf); o check `catraca` espera o rótulo do dono, como previsto. A aprovação do merge vale o CI verde do head.

## Custo e rollback
Zero minutos novos de CI além do passo no job `pareceres` (algumas dezenas de segundos de leitura de API). Rollback: reverter o commit do PR; o JSON some e o script da base já ignora a ausência do `--publicacoes`.
