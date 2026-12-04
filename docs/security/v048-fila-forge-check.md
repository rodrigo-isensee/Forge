---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-fila-forge-check
commit: e5433f8f5cf4731c1aa88973e57febb10498c60d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-03
---
# Review de segurança: v048-fila-forge-check (PR 1153, E14.1533)

Escopo: diff `8adc3059..e5433f8f` em `bin/forge-check` (`trabalho_da_branch`, `desde_valido`, `base_sha_como_desde`), `bin/forge-testes` (registro do módulo novo), `tests/test_forge_check_git_em_lote.py`, as specs de mutante e o fragmento do changelog. Pergunta do brief: a leitura em lote deixa passar ref ou caminho que a leitura uma a uma recusava? Resposta: não.

## Gatilhos
Gatilhos: controle da fábrica (`bin/forge-check` decide o `--desde` do delta revisado, `R-SEGURANCA`).

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que foi conferido:

- **Equivalência de conjunto.** Antes, a linha `c` do `## Histórico` era candidata se `sha_do_commit(c) == c`, `merge-base --is-ancestor c head` e não ancestral do Base-sha nem da `base_ref`. Agora é candidata se `c` está em `rev-list <head> ^<base_sha> ^<base_ref>` (`bin/forge-check:2949-2958`). As duas definições batem: `--is-ancestor` inclui o próprio commit, como o `rev-list`; o `rev-list` só imprime sha40 minúsculos de commit, e `CONFERIDA`/`BASE_DO_DONO` (`bin/forge-check:2533,2535`) só casam `[0-9a-f]{40}`, então a pertença ao conjunto substitui o `sha_do_commit(c) == c`. A exclusão `dono == head` (`bin/forge-check:2968`) continua.
- **Injeção de opção ou ref.** Mais estreita que antes. O `head`, o `base_sha` e a `base_ref` passam por `sha_do_commit` (`--end-of-options`, `^{commit}`, saída conferida por `SHA40`) antes de chegar ao `rev-list`, que só recebe sha40 e `^sha40`. Antes, o `head` e a base iam crus ao `merge-base`. Um valor como `--all` ou `--not` vira None: no head, conjunto vazio; na base, não exclui nada (como o `e_ancestral` que falhava).
- **Falha fechada.** Head que não resolve ou `rev-list` com rc diferente de 0 dão o conjunto vazio, sem aproveitar a saída parcial (`bin/forge-check:2953-2958`). Isso continua passando por `git()`, com ambiente neutro, filtros zerados e limite de tempo.
- **Base que não resolve.** Não exclui nada, como antes. O intervalo só cresce, e o conjunto maior não amplia o que o revisor deixa de ver.
- **Sonda de equivalência** (só local, no clone de revisão): 210 combinações em um grafo com merge da base na branch, tag anotada como base, base e head como opção (`--all`, `--not`), ref inexistente e sha40 ausente. Comparação entre a seleção antiga (reproduzida com `sha_do_commit`, `e_ancestral` e `ja_na_base` do próprio head) e a nova: **0 divergências**.
- **Testes.** `tests.test_forge_check_git_em_lote` e `tests.test_conferida_por_branch` passaram localmente (16 testes, OK). A suíte completa vale pelo CI do head `e5433f8f`: todos os jobs verdes, inclusive instalação e as 10 partes. O único check pendente é `bateria (espera parecer)`, que espera este parecer.
- **Mutante.** A spec `tests/mutantes/v048-fila-forge-check.json` (GL-M*) cobre head que não resolve, base que não resolve, `rev-list` que falha, pertença ao trabalho da branch e o atalho sem linha. Rodado com a carga abaixo de 8 (`forge-mutante tests/mutantes/v048-fila-forge-check.json`, rev e5433f8f): os 8 mutantes (GL-M1 a GL-M8) morreram. O GL-M1 morreu por erro, não por asserção: com `topo` None, o `rev-list` recebe None. Mesmo assim, a guarda está coberta.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei só leitura do diff, `gh pr checks`, unittest e uma sonda local em repositório temporário. Os varredores de segredo e de workflow não se aplicam: o diff não toca segredo nem workflow.
