---
tipo: revisao-devops
contrato: 1
pedido: release-0.50.0
branch: melhoria/v049-release-0500b
commit: f3bb4bd07093c49b56df4ca0d215586025facabb
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-15
---
# Review de devops: release-0.50.0

Leva `origin/main..e20d66f6`: workflow, scripts de CI e de instalação. Nos arquivos de devops só mudaram `.github/workflows/pareceres.yml` (novo), `scripts/jarvis`, `scripts/jarvis-forge` e `scripts/placar-mutacao.py`. Não há `Dockerfile*`, `compose*` nem IaC na leva.

## Achados
- A1 (recomendado) .github/workflows/pareceres.yml:1 · `actionlint` e `zizmor` não estão instalados nesta estação: o workflow novo não passou por eles (só leitura manual e jq). Rode `scripts/preparar-estacao.sh` e repita antes do merge.
- A2 (recomendado) .github/workflows/pareceres.yml:68 · o rerun automático também dispara com o job `bateria (pareceres)` em `failure`, por qualquer causa, e cada um gasta um run (R-CUSTO, rerun só com falha de infraestrutura no log). O custo é pequeno; considere limitar ao caso "falta parecer".

## Detalhes
Aprovado. `pareceres.yml`, item a item da checklist de workflow:
- Permissões: `contents: read` no topo e `actions: write` só no job, para o único POST de rerun.
- Terceiros: nenhuma ação, sem checkout e sem código do PR; não há o que fixar por SHA.
- Entrada não confiável: `github.event.context` e `github.event.sha` entram por `env:` e nunca em `run:`; o contexto passa por `case` com lista fechada e o id do job é validado como numérico antes do POST. Sem `pull_request_target`.
- Fork: as guardas de `head.repo` e `base.repo` no PR e de `head_repository` no run barram PR de fork. Só quem escreve no repositório cria status de commit.
- `concurrency` por sha do status e `timeout-minutes: 3` presentes. O filtro jq foi testado com amostra e devolveu o id esperado.
- R-MAIN e R-VERIFY: o workflow não escreve na `main`, não mescla, não publica release, não usa `continue-on-error` nem `[skip ci]`.
- Custo: repositório público, runner `ubuntu-26.04` igual ao do `ci.yml` (R-CUSTO). O evento `status` só roda o arquivo da branch padrão: até a release chegar à `main` o rerun segue à mão, como o cabeçalho do arquivo já diz.
- Proteção de branch e checks exigidos ficam com o dono; não foram tocados (R-CONFORMIDADE).
- Arquivo protegido de `.github/` novo ou alterado: avise o `tech-lead` do rótulo `afrouxa-regra`, se a catraca o exigir. O envio do workflow é do dono (o bot não tem o escopo `workflow`).

`scripts/jarvis` e `scripts/jarvis-forge`: a limpeza ao fechar ganhou `varrer --apagar --enviadas` com o resto do teto de `FORGE_LIMPEZA_TETO`. Aritmética em base 10 (`10#`), `resto <= 0` devolve 124, a falha nunca vira o código da sessão e a vigente sem o modo cai para o `--apagar` com aviso. Nada apaga por conta própria; a recusa de cópia suja continua na `forge-copia`. `shellcheck` limpo nos dois.

`scripts/placar-mutacao.py`: só a medição de duração em stderr, com stdout intacto e relógio monotônico; compila (`py_compile`). É placar, não portão.

Ferramentas: `shellcheck` e `py_compile` rodaram; `actionlint` e `zizmor` ausentes (A1).

CI do PR 1549 em f3bb4bd (run 49701478634): todos os jobs passaram, menos `bateria (pareceres)`, que falha só porque este parecer ainda não estava publicado (a republicação resolve); por isso a linha de CI não pode ser gravada como verde.
- ci: f3bb4bd07093c49b56df4ca0d215586025facabb pendente (só falta este parecer)

## Custo e rollback
Custo: o `pareceres.yml` roda por evento `status` com `parecer-*` verde, até 3 minutos por execução e 1 rerun de job. Dentro da franquia gratuita.
Rollback: reverter o commit do workflow (ele não tem estado nem migração) e o rerun volta a ser manual; os scripts voltam com o revert dos três arquivos.
