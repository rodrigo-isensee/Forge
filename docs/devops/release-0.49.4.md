---
tipo: revisao-devops
contrato: 1
pedido: release-0.49.4
branch: melhoria/release-0.49.4
commit: 495f6eff38469c1c8219de6c93038a8018800c44
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-08
---
# Review de devops: release-0.49.4

Escopo: a leva inteira da 0.49.4 contra a `main` (`origin/main..495f6eff`, 105 arquivos, topo da `develop` com a marca, PR 1342), para a promoção develop para homolog e o PR homolog para main (E2.3).

- ci: 495f6eff38469c1c8219de6c93038a8018800c44 verde

## O que a leva muda no CI
- CI de push da `develop` no 495f6eff: run 48190989177 `completed success` (`gh run list --branch develop --commit 495f6eff...`). A suíte inteira rodou nos PRs da leva, não refeita aqui.
- `.github/`: um arquivo só, `pull_request_template.md` (#1331), com duas seções opcionais novas (Critério de reversão, O que não foi verificado), cada uma com comentário de uma linha. Nenhum workflow, Dependabot, permissão, ação de terceiros, segredo, cache, `concurrency` ou retenção muda; nada para `actionlint`/`zizmor` avaliar. O devops desse PR está em `docs/devops/v049-pr-reversao-modelo.md`.
- `.githooks/`, `Dockerfile*`, `compose*` e IaC: nenhum arquivo muda.
- `hooks/recibo.py` (único hook): o contador do recibo aceita `sem contagem` no lugar do N. Só relaxa o formato de uma linha informativa, sem abrir saída do bloqueio; sem rede nem escrita.
- `scripts/jarvis-forge`: ao fechar a sessão roda uma vez `forge-copia varrer --apagar` da cópia vigente (teto de 1 a 300 s, `FORGE_LIMPEZA=0` desliga, valores fora da faixa recusados antes de abrir o claude); a falha vira aviso e nunca o código da sessão, e o `exec` do claude virou chamada com `exit` do mesmo código. A varredura não apaga cópia suja, com commit fora do remoto ou com agente vigente (recusa da própria ferramenta). Sem rede nem custo.
- Ferramentas (`bin/forge-check`, `forge-copia`, `forge-mutante`, `forge-testes`, `tests/catraca.py`): varredura do diff com `-U0` sem `--no-verify`, `continue-on-error`, `[skip ci]`, `--force`, `urllib`, `curl` nem `wget` adicionados. `R-CUSTO`, `R-VERIFY` e `R-MAIN` preservadas.

## Checks exigidos e promoção
- Versão: `plugin.json` e `dev/.claude-plugin/plugin.json` em 0.49.4 (a `main` está em 0.49.3, patch); `CHANGELOG.md` com `[0.49.4] - 2026-12-08` e 15 itens (Adicionado 5, Alterado 2, Corrigido 8); `[Não publicado]` vazio; `changelog.d/` só com o `README.md`.
- Regras afrouxadas do período: conferi os rótulos `afrouxa-regra` nos PRs #1327, #1324, #1320, #1332, #1336 e #1338, todos mesclados na `develop`. Cada um toca um arquivo de controle (`bin/forge-copia`, `bin/forge-testes`, `skills/qa-testing`, `bin/forge-check`, `tests/catraca.py`) e o motivo está na tabela do parecer de review. Do lado do devops, nenhum toca workflow, proteção, ruleset, segredo ou `environment`, e nenhum afrouxa gate de CI.
- Promoção: valem o portão verde no sha do candidato, "Nada pula degrau" e o check de versão nova com `CHANGELOG` fechado; o merge em `main` é do dono (`R-MAIN`). Nada neste parecer pede alteração de proteção, ruleset, segredo ou `environment` (`R-CONFORMIDADE`).
- Rollback: reimplantar a 0.49.3; a leva não traz migração. O `jarvis-forge` volta ao comportamento anterior com `FORGE_LIMPEZA=0` sem trocar de versão.

## Ferramentas
`actionlint` e `zizmor` não foram necessários: nenhum workflow mudou.
