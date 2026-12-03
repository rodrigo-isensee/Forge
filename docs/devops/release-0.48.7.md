---
tipo: revisao-devops
contrato: 1
pedido: release-0.48.7
branch: melhoria/v048-marca-0487
commit: e12b14d321a65373bee9eb2cd2afe2487a5c7087
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-02
---
# Review de devops: release-0.48.7

- ci: e12b14d321a65373bee9eb2cd2afe2487a5c7087 verde via 2d5c783e358401acd7c723d0947b4d91b034de33

## Achados
- A1 (recomendado) .github/workflows/espera.yml:1 · `actionlint` e `zizmor` ausentes na estação (só `shellcheck` presente); os dois workflows alterados na leva não foram lintados por eles. Instalar por `scripts/preparar-estacao.sh`.
- A2 (recomendado) .github/workflows/espera.yml:16 · `workflow_run` só roda o arquivo da `main`: o amarelo da Espera só aparece depois desta release na `main`. Conferir o primeiro PR após o merge (workflow dispara, grava o status, termina em segundos).
- A3 (recomendado) .github/workflows/ci.yml:1 · a parte 7 da suíte levou 7m34s (na 0.48.6 o teto era 4m55s), mais de 20%: abrir cartão de melhoria para rebalancear as partes.

## Detalhes
Aprovado. Escopo: a marca da 0.48.7 (PR 1144) e a leva `origin/main..head` (23 PRs desde a 0.48.6, 205 arquivos). O CI rodou no head 2d5c783e, descendente do Revisar-sha e12b14d3 cujo diff está só em `docs/reviews/`, `docs/qa/` e `docs/security/` (G3.7).

**CI (`gh pr checks 1144`):** todos os checks do head concluídos e verdes (suíte em 10 partes, bateria passos, pareceres e verificações longas, py 3.14, instalação, teto de pulados, árvore já provada, catraca e catraca conferência). Os "skipping" são os jobs de push na `develop`. Não rodei a suíte (G3).

**Workflows do Forge alterados (`.github/`, `git diff origin/main..HEAD`):**
- `catraca.yml` (#1133, #1141): grupo único por PR com `cancel-in-progress: false`, para nenhuma rodada da catraca ser cancelada. Passo novo: a rodada mais nova no mesmo head decide. Entradas não confiáveis (ramo, repositório) entram por `env` e o jq as lê por `env`, nunca interpoladas no shell; só conta run `pull_request` do mesmo ramo e repositório; falha da API sai vermelha (falha fechada). `permissions: contents: read` no topo, sem escrita. Sem `continue-on-error`, sem `[skip ci]`, sem check desligado.
- `espera.yml` (#1117): troca o laço de espera por `workflow_run` (`completed`) de CI ou Catraca; o job termina em segundos (`timeout-minutes: 5`, antes 45, liberando 4 das 20 máquinas). Sem checkout nem código do PR; `actions: read` e `statuses: write` só no job; o `if` exige `event == pull_request`, repositório de origem igual ao deste e ator diferente do Dependabot; dados do evento passam por `env`; grava só `espera`, nunca `bateria` nem `catraca` (check exigido segue de quem decide). A supressão de `dangerous-triggers` é por linha e justificada. Custo: menos minutos (R-CUSTO). Não escreve na `main` (R-MAIN).
- Nenhuma ação de terceiros nova, nenhum `pull_request_target`.

**Hooks, scripts e ferramentas da leva:** `.githooks/pre-push` ganha o semáforo da rodada pesada (#1138): em segundo plano, teto de 300 s (`FORGE_SEMAFORO_ESPERA_S`), encerrado por `parar` em TERM, INT e HUP, falha aberta só para o semáforo (a fila `flock` já serializa); `-s -E` e não `-I`, de propósito. Não afrouxa `R-VERIFY`: nenhum `--no-verify` nem `--force` novo. `scripts/preparar-estacao.sh` ganha `--prova-isolamento` e a criação dos caminhos do isolamento (#1140): só caminhos sob o home, pasta 0700 e arquivo 0600, atalho que sai do home não é seguido, dono conferido, nada sai da lista de leitura negada. `hooks/conformidade.py` (#1124, #1128, #1129): mais recusas (origem em `.git/objects`, linhas de selo, conferência e decisão do pedido) e só a leitura de `core.hooksPath` liberada, com a escrita recusada (casos de `-f`, `--` e opção abreviada cobertos). Passa por parecer de segurança, que é do `security-engineer`. Os demais itens (`bin/forge-*`, pronto das stacks, `skills/`) não tocam o pipeline de produto.

**Regras afrouxadas (tabela do corpo do PR 1144).** Vinte PRs com `afrouxa-regra`, cada um com motivo e decisão do dono declarados. Do ângulo de devops, o que toca `.github/` e check exigido é #1117, #1133 e #1141 (a rodada da catraca segue decidindo, sem cancelar); o #1138 mexe no pre-push por decisão do dono declarada. Coerente com o diff.

**Versão e release.** `plugin.json` e `dev/.claude-plugin/plugin.json` em 0.48.7 e `CHANGELOG` com a seção 0.48.7; o CI de versão passou. O corpo do PR para a `main` com a catraca em modo `rotulados` é do `tech-lead`.

**Tempo e minutos do CI.** A suíte em 10 partes ficou de 2m49s a 7m34s (parte 7 a mais lenta; na 0.48.6 o teto era 4m55s). Subiu mais de 20% no pior caso (A3). A matriz não aumentou e a Espera passou a custar menos.

**Ferramentas.** `shellcheck` presente; `actionlint` e `zizmor` ausentes (A1).
