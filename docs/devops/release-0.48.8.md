---
tipo: revisao-devops
contrato: 1
pedido: release-0.48.8
branch: melhoria/v049-marca-0488
commit: deb70e048192b5b83b6e2d146188b9aee2b9e3de
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-04
---
# Review de devops: release-0.48.8

- ci: deb70e048192b5b83b6e2d146188b9aee2b9e3de verde via a7f45e0e7c15144a7e3f6b335c5d0a6a9e611eaf

## Achados
- A1 (recomendado) .github/workflows/espera.yml:1 · `actionlint` e `zizmor` ausentes na estação (só `shellcheck` presente); os três workflows alterados na leva não foram lintados por eles. Instalar por `scripts/preparar-estacao.sh`.
- A2 (recomendado) .github/workflows/espera.yml:16 · `workflow_run` só roda o arquivo da `main`: o nome novo do job de espera só passa a valer no status `pending` depois desta release na `main`. Conferir o primeiro PR após o merge (o status `bateria (espera parecer)` e `catraca (espera rótulo)` continua pendente com o agregador de nome novo).

## Detalhes
Aprovado. Escopo: a marca da 0.48.8 (PR 1173) e a leva `origin/main..head` (259 commits, 191 arquivos, 21 PRs desde a 0.48.7; base `fc910564`). O CI rodou no head `a7f45e0e`, descendente do Revisar-sha `deb70e04`; o diff entre os dois está só em `docs/reviews/`, `docs/qa/` e `docs/security/` (G3.7).

**CI (`gh pr checks 1173`, rc 0):** todos os checks do head concluídos e verdes (suíte em 10 partes, bateria passos, pareceres e verificações longas, py 3.14, instalação, teto de pulados, árvore já provada, catraca e catraca conferência). Os `skipping` são os jobs de push na `develop`. Não rodei a suíte (G3).

**Workflows alterados (`.github/`, `git diff origin/main..HEAD`, 13 linhas a mais e 11 a menos):**
- `catraca.yml`: o gatilho ganha `ready_for_review`; o sufixo do agregador em espera passa a "catraca (conferência verde, falta rótulo)". `permissions: contents: read` intacto, sem entrada não confiável nova, sem `continue-on-error`, sem `[skip ci]`, sem check desligado.
- `ci.yml`: só o sufixo do agregador `bateria` em espera ("bateria (suíte verde, falta parecer)") e os comentários. O nome exato `bateria` (check exigido) segue quando não há espera, e a falha fechada do passo (`ultimo` do check-run) não mudou.
- `espera.yml`: o job de espera procura o nome novo do agregador (`job`) e grava o status de contexto antigo; o resto do filtro (`event == pull_request`, mesmo repositório, ator diferente do Dependabot, dados do evento por `env`) é o da 0.48.7. Não escreve na `main` (R-MAIN), sem ação de terceiros nova, sem `pull_request_target`.
- Dois nomes distintos (agregador e status) acabam com a duplicidade de nomes iguais, um pendente e um verde. O check exigido `bateria` e `catraca` continua pendente em espera e barrando a junção. A lista de checks exigidos é do dono (R-CONFORMIDADE) e não muda.

**Hooks, scripts e ferramentas da leva:** `bin/forge-check`, `forge-fechar`, `forge-mutante`, `forge-pesado`, `forge-testes`, `forge-vigia`, `forge-vigiar-ci`, `hooks/` (`agentes`, `conformidade`, `medir-maquina`, `pesado`, `hooks.json`) e `scripts/suite-paralela.py` não tocam o pipeline de produto nem trazem custo: sem runner pago, sem serviço novo (R-CUSTO), sem `--no-verify` nem `--force` novo (R-VERIFY). Os de segurança têm parecer do `security-engineer`.

**Versão e release.** `.claude-plugin/plugin.json` em 0.48.8 e `CHANGELOG.md` com a seção `[0.48.8] - 2026-12-04`; o CI de versão passou. O nível SemVer, o texto e o corpo do PR `homolog` para `main` (catraca em modo `rotulados`) são do `tech-lead`.

**Tempo e minutos do CI.** A suíte em 10 partes ficou de 2m48s a 8m10s (parte 7 a mais lenta; 7m34s na 0.48.7, subida de cerca de 8%, abaixo de 20%). A matriz não aumentou. Sem cota perto de 80% a reportar nesta etapa.

**Ferramentas.** `shellcheck` presente; `actionlint` e `zizmor` ausentes (A1).
