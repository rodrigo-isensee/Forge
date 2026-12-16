---
tipo: revisao-devops
contrato: 1
pedido: release-0.50.1
branch: melhoria/v049-release-0.50.1b
commit: bf60c81c902c694ce732865b1177c99c3a973f0c
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-16
---
# Parecer de devops: leva da 0.50.1 contra a main

Gatilho: controle do Forge e scripts de operação (`scripts/jarvis`, `scripts/promover-homolog.py`, `scripts/varredura-divida.py`, `bin/forge-check`, `bin/forge-testes`). Escopo: `origin/main..bf60c81c` (junção do PR 1565 na `develop`, 114 arquivos). Nenhum arquivo de `.github/`, `Dockerfile*`, `compose*`, `.githooks/` ou IaC mudou; nenhum workflow escreve na `main` nem publica release (R-MAIN).

- ci: bf60c81c902c694ce732865b1177c99c3a973f0c verde

## O que foi lido
- `scripts/jarvis`: a base de objetos na abertura roda uma vez, fora de sessão tmux já aberta, com `timeout 120`, `python3 -I`, `umask 077` no registro, `FORGE_BASE=0|1` validado, falha só avisa; sem `curl`, `eval`, `sudo` ou `--force`. `shellcheck scripts/jarvis` sem achado.
- `scripts/promover-homolog.py`: `frontmatter_limpo` só endurece (contrato 0 sai da conta apenas com frontmatter limpo); a leitura crua do `git show` não afrouxa a conferência.
- `scripts/varredura-divida.py`: só texto do cartão (corrigir o teste declarado); sem efeito no pipeline.
- `bin/forge-testes`: só acrescenta testes ao mapa (`test_promover_homolog`, `test_brief_scratchpad_proprio`, `test_repo_codigo_brief`, `test_selo_repositorio`, `test_jarvis_base_abertura`); nada removido.
- `bin/forge-check`, `bin/forge-copia`, `bin/forge-atualizar`: a `forge-copia` passa a esconder credencial da URL do origin na recusa (melhora); sem `--no-verify`, `--force` nem `continue-on-error` introduzidos.

## Regras afrouxadas do corpo do PR 1565
| PR | Arquivo de controle | Leitura do devops |
|---|---|---|
| #1558 | `bin/forge-check`, `bin/forge-testes` | sem afrouxamento: o selo passa a calcular os shas no repositório do brief e o teste entra no mapa |
| #1550 | `bin/forge-check`, `bin/forge-testes` | sem afrouxamento: o gerar lê a linha do repositório de código; teste novo no mapa |
| #1547 | `bin/forge-check`, `bin/forge-testes` | sem afrouxamento: pasta própria do scratchpad no `## Ler`; teste novo no mapa |
| #1552 | `tests/` | fora do meu escopo de conteúdo de teste; no pipeline, só saem tetos de relógio e a contagem de chamadas segue (QA confere o mérito) |
| #1561 | `docs/avaliacoes/` | documento; nenhum teste removido, nenhuma regra mudada |

O rótulo `afrouxa-regra` desses PRs vale como a catraca pede; esta leva não toca arquivo de `.github/`.

## CI
Run `CI` do push em `bf60c81c` concluído com sucesso (`gh run list --commit`); no PR 1565 (head `2b8111fa`) os checks `bateria`, `bateria (pareceres)`, `catraca` e a suíte 1/10 a 10/10 passaram. A branch `melhoria/v049-release-0.50.1b` não tem PR próprio; vale o run do push na `develop` e o do PR 1565, já mesclado.

## Achados
- A1 (recomendado) docs/devops/release-0.50.1.md:1 · `actionlint` e `zizmor` ausentes na estação; sem workflow no diff não bloqueia, mas `scripts/preparar-estacao.sh` deve instalá-los antes do próximo parecer que toque `.github/`.
