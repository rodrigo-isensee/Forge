---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-varrer-apagar
commit: 6ce630fda6fb5c728b2707c5437fe9585c8c7e43
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 (PR 1294, varrer --apagar, volta 1, E1.855)

Revalidação por delta (`R-REVIEW`): `forge-check parecer delta` de 0ec42a60..6ce630fd; no domínio só `bin/forge-copia` (config_da_copia, estado, sombra, principal_confiavel, conferida, remover, terminar_lixo, `rede` em sujeira e head_do_pr_mesclado, AMBIENTE). A rodada anterior fica no git (ec81c796). CI do head 6ce630fd: todos os checks da suíte verdes (`gh pr checks 1294`), só `bateria (espera parecer)` pendente. Testes do delta rodados um a um: `test_s1_j1_filtro_na_janela` OK, `test_j11_commondir_da_worktree_na_janela` OK.

## Gatilhos
Gatilhos: remoção de pasta fora do sandbox, git sobre cópia que o agente escreve (config da cópia, A7), trava e estado fora do sandbox

## Achados
- A1 (bloqueante) bin/forge-copia:590 · A7 no --apagar segue aberto: a sombra isola a config da cópia, mas o git status (348) desce num submódulo populado (gitlink no índice da cópia) e o filho lê a .git/config dele: filter.x.clean roda fora do sandbox (S2). Vale para clone e worktree.
- A2 (recomendado) bin/forge-copia:654 · aberto, sem mudança no delta: o rename sai de `real` por caminho e a conferência e a volta rodam por caminho (656); usar o fd da pasta das cópias e do .lixo.

## Sondas
- S2 · varrer --apagar com, logo antes da sombra de c2: git init c2/sub com filter.x.clean="touch <marca> && cat" na sub/.git/config, `* filter=x` em sub/.gitattributes, gitlink 160000 sub no índice de c2 e sub/f tocado (sonda_sub.py sobre Apagar) · espera: marca ausente · obtido: marca criada (c2 fica)

## Detalhe dos achados
**Estado dos achados anteriores.** A1 (filtro na janela): o vetor da S1 está fechado no head (S1 refeita pelo `test_s1_j1_filtro_na_janela`, `clean` e `process`, nas duas janelas: marca ausente; c1 fica pela releitura da lista, c2 pela sombra), e o J11 também (`test_j11_commondir_da_worktree_na_janela`: o `worktree remove` roda com `GIT_DIR`/`GIT_COMMON_DIR` do principal no ambiente, `:650`, e o commondir gravável da worktree não é lido; marca ausente). Mas o A1 continua aberto por outro vetor da mesma família (S2, abaixo). A2: aberto, código igual. A3: fechado (`:662` grava a sobra como `fica-*`; `terminar_lixo` `:577` a lista e não a apaga; `test_j9_sobra_suja_nao_some_na_varredura_seguinte`). Prefixo `fica-` criado à mão pelo agente só faz a sobra ficar (falha segura).

**A1 (alta), vetor novo: submódulo.** Evidência: a sombra (`:590-620`) troca o GIT_COMMON_DIR e zera o ambiente, mas o `status` de `sujeira` (`:348`) roda sem `--ignore-submodules`; para cada gitlink populado, o git roda `status` num processo filho dentro do submódulo, e esse filho tem o ambiente de repositório limpo (`GIT_DIR`/`GIT_COMMON_DIR` não passam) e descobre o `sub/.git` da árvore da cópia, lendo a config local dele. A releitura (`config_da_copia`, `:632`) só lê a config da cópia, não a do submódulo; o `BLINDADO` não cobre `filter.*`. Caminho de ataque: o agente com instrução injetada, no sandbox, cria `sub/` com `.git` próprio e o gitlink no índice da cópia (ambos graváveis por ele), na janela ou antes do `--apagar`; o `--apagar` roda fora do sandbox e executa o filtro no shell do dono. A S2 prova no clone; na worktree, o índice fica em `<principal>/.git/worktrees/<id>`, gravável pelo sandbox, e a sombra roda o mesmo `status` antes do `worktree remove` (que recusa submódulo, tarde demais). Correção mínima: no git da sombra, `status --ignore-submodules=all` (ou `-c diff.ignoreSubmodules=all` no prefixo) e, antes, a cópia com qualquer entrada de modo 160000 no índice (`ls-files -s`) fica, com o motivo; teste de abuso: a S2 como teste em `Apagar`, para clone e worktree. Fora do delta, como cartão ao `tech-lead`: o mesmo `status` sem a sombra roda no `avaliar` do `varrer --seco` e do `limpar` (PR-3, só o `BLINDADO`), onde o submódulo presente desde antes deve levar ao mesmo efeito (não sondado aqui). Esforço: P. Dono: `tech-lead`.

**Teto excedido (258 linhas).** O corte sugerido pelo `forge-check pr` não se sustenta e quebra o fechamento do A1: o "conferir_entrada 149" é o hunk que leva estado, terminar_lixo, sombra, principal_confiavel, conferida e remover; o PR 2 levaria `AMBIENTE` (no grupo BLINDADO), o parâmetro `rede` de `sujeira`/`head_do_pr_mesclado` e o `main`/`varrer` que chamam o `--apagar`. O PR 1 sozinho não roda (`AMBIENTE` indefinido, `sujeira` chamada com 5 argumentos na assinatura de 4); qualquer corte que deixe o caminho do `--apagar` num PR sem a sombra, a releitura e o `AMBIENTE` reabre o A1 tal como a S1 o provou. Pela segurança, o teto excedido se sustenta: a barreira do A7 e a entrada do `--apagar` precisam entrar juntas.

**Caminho para executar filtro fora do sandbox no head:** sobra o da S2 (submódulo). Os demais lidos no delta estão barrados: config e `info/attributes` da cópia (sombra), include/includeIf (releitura e sombra), `GIT_CONFIG_*` herdado (`env -i` e `AMBIENTE`), commondir da worktree (J11), rede (`ls-remote`/`fetch` no principal, `--no-write-fetch-head`), `worktreeConfig`/include no principal (`principal_confiavel`, `:623-627`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, os dois testes do delta e a sonda S2 (temporários só no scratchpad, HOME e XDG_STATE_HOME falsos do teste; nenhuma cópia real tocada). Faltam no PATH: gitleaks, zizmor, semgrep, osv-scanner (lacuna; o delta não traz segredo, dependência nem workflow).
