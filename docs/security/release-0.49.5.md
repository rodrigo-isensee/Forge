---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.49.5
branch: melhoria/release-0.49.5
commit: ac420853bacc1a6b709e7330b20e1247725251fc
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: release-0.49.5 (E2.4)

Escopo: a leva da 0.49.5 inteira contra a main, `origin/main` (`0cf98b97`) .. marca `ac420853` (PR 1370); de `ac420853` a `74b27f6d` (PR 1374) e no head da branch só entram pareceres (`docs/devops`, `docs/qa`, `docs/reviews`, `docs/security`), sem código. Não é review novo de cada item: confere a leva como um todo e o que nenhum portão de item vê sozinho.

Gatilhos: workflow de CI, bin/forge-check, bin/forge-testes, bin/forge-mutante, bin/forge-fechar, bin/forge-abrir-pr, bin/forge-changelog, bin/forge_erros.py, hooks/parecer.py, hooks/_comum.py, hooks/agentes.py, scripts/abrir-pedido-release.py

## Conferência da leva
- Diff `origin/main..ac420853`: 136 arquivos; fora de `docs/`, `tests/` e `changelog.d/`, só os 12 do gatilho acima, `plugin.json` (dois) e `CHANGELOG.md` (426 inserções e 51 remoções em `bin/`, `hooks/`, `scripts/` e `.github/`). Na primeira linha da leva, todos os commits são merge de PR; nenhum commit solto.
- Pareceres de segurança dos itens: 21 em `docs/security/v049-*.md` no diff (os 20 itens e a marca), todos `parecer: aprovado`. As 4 linhas `(bloqueante)` que há neles (`v049-catraca-publicacoes-ci` A1, `v049-mutante-ancora-trecho-do-dono` A1 e A2, `v049-teto-maquina-memoria` A1) estão fechadas na própria linha, com teste ou sonda refeita. Nenhum aceite em `docs/security/aceites/` nem risco aceito na leva.
- Workflow (`.github/workflows/ci.yml:654-660`): o único ganho de permissão é `statuses: read`, `issues: read` e `pull-requests: read` no job que já tinha `contents: read` e `checks: read`; só leitura, sem escrita, sem `pull_request_target`, sem ação nova (`uses:`) e sem segredo novo.
- Segredos: as linhas adicionadas do diff passaram por busca de formatos de token e chave privada (token do GitHub, chave de nuvem, chave de API, chave privada PEM, token de chat): 0 ocorrências.
- Interação entre itens: os módulos tocados por mais de um item (`bin/forge-check`, `bin/forge-fechar`, `bin/forge-testes`, `hooks/_comum.py`) estão no commit da marca, cujo CI rodou a bateria inteira sobre a soma; nenhum parecer de item ficou em head anterior a um merge que mudou o mesmo arquivo sem revalidação (conferido no parecer da promoção, `docs/security/promocao-0.49.5.md`, no mesmo `ac420853`).
- CI de `ac420853` (`gh api .../commits/ac420853.../check-runs`): 23 `success` e 17 `skipped`, nenhum `failure`.

## Riscos aceitos e ferramentas
Sem risco aceito. Ferramentas: git, gh (leitura) e busca de padrões nas linhas adicionadas. `gitleaks`, `zizmor` e `actionlint` não estão no PATH (lacuna; a varredura de cada item ficou no portão dele e no CI).

## Parecer
Aprovado: a leva de 20 itens e a marca chega à main com parecer de segurança aprovado em cada item, sem bloqueante aberto, sem permissão de escrita nova no CI e sem segredo nas linhas adicionadas.
- ci: ac420853bacc1a6b709e7330b20e1247725251fc verde
