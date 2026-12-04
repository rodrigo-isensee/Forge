---
tipo: revisao-devops
contrato: 1
pedido: release-0.48.8
branch: melhoria/v049-catraca-de-lista
commit: eedea96b4fb6edc1d09518ce7b2e7801e1697fcd
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-04
---
# Review de devops: release-0.48.8

- ci: eedea96b4fb6edc1d09518ce7b2e7801e1697fcd verde

## Achados
- A1 (recomendado) .github/workflows/espera.yml:1 · `actionlint` e `zizmor` ausentes na estação (só `shellcheck` presente); os três workflows alterados na leva não foram lintados por eles. Instalar por `scripts/preparar-estacao.sh`.
- A2 (recomendado) .github/workflows/espera.yml:16 · `workflow_run` só roda o arquivo da `main`: o nome novo do job de espera só passa a valer no status `pending` depois desta release na `main`. Conferir o primeiro PR após o merge (o status `bateria (espera parecer)` e `catraca (espera rótulo)` continua pendente com o agregador de nome novo).

## Detalhes
**Revalidação E3.9 no head `eedea96b` (PR 1181, branch `melhoria/v049-catraca-de-lista`), leva inteira contra a main.** Do head da marca já revisado (`8439c9a5`) até `eedea96b`, o diff fora de `docs/` é o PR 1181: `tests/mutantes/v048-vigia-rascunho.json` e `-3.json`, dois testes de `tests/test_forge_vigia.py` e uma linha do `CHANGELOG.md`. Nenhum arquivo em `.github/`, `bin/`, `hooks/`, `scripts/`, `Dockerfile*`, `compose*` nem IaC mudou nesse trecho; os três workflows (`catraca.yml`, `ci.yml`, `espera.yml`) e o `scripts/suite-paralela.py` contra a main são os mesmos já analisados abaixo. Sem pipeline, instalação, custo (R-CUSTO) nem `--no-verify`/`--force` novos. CI do head (`gh pr checks 1181`): todos os checks concluídos e verdes (suíte em 10 partes, passos, pareceres, verificações longas, py 3.14, instalação, teto de pulados, árvore já provada, catraca conferência); só `catraca` pendente, que espera o rótulo (G3), e os `skipping` de push na `develop`. Não rodei a suíte. A análise abaixo vale como escrita para a marca.

Aprovado. Revalidação no head `8439c9a5`: a develop `829e6f41` entrou na marca e trouxe os PRs 1168, 1171, 1172 e 1174, e os fragmentos deles foram anexados ao `[0.48.8]`. Escopo: a marca da 0.48.8 (PR 1173) e a leva `origin/main..head` (303 commits, 224 arquivos, 25 PRs mesclados desde a 0.48.7). O CI rodou neste mesmo head (Revisar-sha igual ao sha do CI).

**CI (`gh pr checks 1173`, rc 0):** todos os checks do head concluídos e verdes (suíte em 10 partes, bateria passos, pareceres e verificações longas, py 3.14, instalação, teto de pulados, árvore já provada, catraca e catraca conferência). Os `skipping` são os jobs de push na `develop`. Não rodei a suíte (G3).

**O que mudou desde o parecer anterior (`deb70e04` até `8439c9a5`, `git diff --stat` fora de `docs/`):** 19 arquivos, nenhum em `.github/`, `Dockerfile*`, `compose*` nem IaC. Tocam `bin/forge-copia`, `hooks/conformidade.py`, `stacks/node-react/pronto.md`, `stacks/python/pronto.md`, `CHANGELOG.md`, testes e mutantes. A análise dos três workflows abaixo segue valendo, pois não mudaram.

**`bin/forge-copia` (a mudança que desatualizou o parecer):**
- O `limpar` passa a apagar também o clone em `--detach` do fechamento, mas só se: for clone (não worktree), tiver o mesmo `origin` (URL normalizada) da pasta de onde roda, nenhuma branch local além da padrão, HEAD contido na base e a mesma conferência de limpeza. Falha fechada: qualquer dúvida recusa e a cópia fica (rc 2).
- A conferência de sujeira ficou mais estrita: `status --ignored` e `rev-list --all --reflog --not --remotes`, então nada que só existe na cópia se perde.
- O clone fica no caminho pedido (o `~/.forge-contrib` pode ser link) e é conferido pelo caminho real; o `limpar` resolve o caminho antes de apagar e exige que seja a raiz de uma cópia git.
- Sem `--force`, `--no-verify`, rede nova nem custo (R-VERIFY, R-CUSTO). `py_compile` e `shellcheck -S warning` limpos.

**`hooks/conformidade.py`:** `acrescenta_linha_de_portao` e `remove_linha_protegida` passam a resolver o caminho real (`realpath_pela_pasta`) antes do regex do pedido, fechando bypass por `./`, `../` e link; não afrouxa nada (R-CONFORMIDADE). Parecer de segurança do `security-engineer` no PR 1171.

**Workflows alterados na leva (`.github/`, `git diff origin/main..HEAD`, 13 linhas a mais e 11 a menos), inalterados desde o parecer anterior:**
- `catraca.yml`: o gatilho ganha `ready_for_review`; o sufixo do agregador em espera passa a "catraca (conferência verde, falta rótulo)". `permissions: contents: read` intacto, sem entrada não confiável nova, sem `continue-on-error`, sem `[skip ci]`, sem check desligado.
- `ci.yml`: só o sufixo do agregador `bateria` em espera ("bateria (suíte verde, falta parecer)") e os comentários. O nome exato `bateria` (check exigido) segue quando não há espera, e a falha fechada do passo não mudou.
- `espera.yml`: o job de espera procura o nome novo do agregador e grava o status de contexto antigo; o filtro (`event == pull_request`, mesmo repositório, ator diferente do Dependabot, dados do evento por `env`) é o da 0.48.7. Não escreve na `main` (R-MAIN), sem ação de terceiros nova, sem `pull_request_target`.
- Os checks exigidos `bateria` e `catraca` continuam pendentes em espera e barrando a junção. A lista de checks exigidos é do dono (R-CONFORMIDADE) e não muda.

**Demais scripts e ferramentas da leva** (`bin/forge-check`, `forge-fechar`, `forge-mutante`, `forge-pesado`, `forge-testes`, `forge-vigia`, `forge-vigiar-ci`, `hooks/`, `scripts/suite-paralela.py`): não tocam o pipeline de produto nem trazem custo (R-CUSTO), sem `--no-verify` nem `--force` novo (R-VERIFY).

**Versão e release.** `.claude-plugin/plugin.json` em 0.48.8 e `CHANGELOG.md` com a seção `[0.48.8] - 2026-12-04` e os fragmentos dos quatro PRs; o CI de versão passou. O nível SemVer, o texto e o corpo do PR `homolog` para `main` (catraca em modo `rotulados`) são do `tech-lead`.

**Tempo e minutos do CI.** Neste head a suíte em 10 partes ficou de 3m03s a 6m35s (a parte 8 a mais lenta; antes, a parte 7 a 7m34s na 0.48.7): sem subida acima de 20%. A matriz não aumentou. Sem cota perto de 80% a reportar nesta etapa.

**Ferramentas.** `shellcheck` presente; `actionlint` e `zizmor` ausentes (A1).
