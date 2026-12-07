---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-varrer-apagar
commit: 0ec42a60b44c671fa9b281aace97700c22055bbb
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 (PR 1294, varrer --apagar, E1.831)

Escopo: `bin/forge-copia` (diff f56da2dc..0ec42a60), testes `tests/test_forge_copia_varrer.py` (classe `Apagar`) e mutantes; ataques A1, A4, A5, A7 e A9 de `docs/arquitetura/limpeza-clones-velhos.md` (PR-4). CI do head: todos os checks da suíte verdes (`gh pr checks 1294`); só `bateria (espera parecer)` pendente. Testes novos de abuso rodados localmente: 24 OK.

## Gatilhos
Gatilhos: remoção de pasta fora do sandbox, git sobre cópia que o agente escreve (config da cópia, A7), trava fora do sandbox

## Achados
- A1 (bloqueante) bin/forge-copia:567 · A7 no --apagar: a config da cópia só é conferida em conferir_entrada; o git status de remover() (567, 571 e 575) roda depois da janela do gh sem reler a config: filter.*.clean escrito nesse meio executa fora do sandbox e a cópia ainda é apagada (S1).
- A2 (recomendado) bin/forge-copia:573 · rename e conferência por caminho: o rename sai de `real` (caminho), a 2ª conferência roda em `dentro` (caminho, 574) e a volta vai a `real` (579); trocar wt/ ou .lixo por link entre os passos leva o rename e o git a outra pasta. Usar o fd da pasta e do .lixo.
- A3 (recomendado) bin/forge-copia:556 · terminar_lixo apaga sem conferir: a cópia que sujou e não voltou ao nome (581) fica em .lixo/ e a varredura seguinte a apaga com o trabalho novo (A1). Marcar essa sobra (outro prefixo ou fora do .lixo) e não terminá-la.

## Sondas
- S1 · varrer --apagar com o fim_do_item falso escrevendo `filter.x.clean = "touch <marca> && cat"` na .git/config, `* filter=x` em .git/info/attributes e tocando o arquivo rastreado (sonda_filtro.py sobre a classe Apagar) · espera: marca ausente e c1 fica · obtido: marca criada e "apagada 'c1'"

## Detalhe dos achados
**A1 (alta).** Evidência: `bin/forge-copia:567` (sujeira depois do gh), `:571` (`git worktree remove` roda `git status` em processo filho), `:575` (sujeira em `.lixo/`); a lista positiva da config (COPIA-VARRER-SECO, A7) só roda em `conferir_entrada` (`:500-510`). Caminho de ataque: um agente com instrução injetada, dentro do sandbox, escreve na `.git/config` da própria cópia (o sandbox escreve em `~/.forge-contrib/wt`; o `forge-copia clone` já grava `gc.auto` ali) durante a consulta ao gh (`fim_do_item`, `:401`), ou ao ver por inotify a leitura da config. O `--apagar` só roda fora do sandbox (a trava em `~/.local/state` não é gravável nele; a PR-9 o põe no `jarvis-forge`), então o filtro roda no shell do dono: fuga do sandbox. O `BLINDADO` não neutraliza `filter.*` (nome livre). Sonda S1 reproduz com o gh falso no papel do agente. Correção mínima: antes de cada git de `remover()` (os três pontos) e do `worktree remove`, refazer a condição 3 (lista positiva, `--no-includes`) e recusar `filter=` em `.git/info/attributes` e no `.gitattributes` da árvore; a corrida residual (escrita entre essa releitura e o git, por inotify) vai como cartão ao `software-architect`: o controle do A7 precisa ser sem TOCTOU (git do `--apagar` sem ler a config viva da cópia, ou dentro do bwrap). Teste de abuso: a S1 como teste em `Apagar`, para a config e para o attributes. A mesma janela, menor, existe desde a PR-3 entre `conferir_entrada` e o `sujeira` do `avaliar` (`:396`): fora do delta, vai no mesmo cartão. Esforço: M. Dono: `tech-lead`.

**A2 (média).** Evidência: `:573` `os.rename(real, novo, dst_dir_fd=lixo)` com `real` absoluto; `:574-575` git em `dentro` por caminho; `:579` volta para `real` por caminho. Caminho de ataque: o agente troca `~/.forge-contrib/wt` (ou `wt/.lixo`) por link entre a conferência e o rename e, por inotify, desfaz a troca logo depois: o rename leva para o `.lixo` uma pasta de mesmo nome fora do sandbox (mesmo sistema de arquivos) e a 2.ª conferência roda numa pasta que o atacante escolhe. Não provado por sonda (corrida dupla). Correção mínima: abrir a pasta das cópias uma vez com `O_DIRECTORY|O_NOFOLLOW`, renomear com `src_dir_fd`/`dst_dir_fd` pelos nomes, rodar a conferência em `/proc/self/fd/<lixo>/<novo>` e voltar com `dst_dir_fd` da pasta. Esforço: P. Dono: `tech-lead`.

**A3 (baixa).** Evidência: `:581` deixa a cópia suja em `.lixo/<novo>`; `:550-560` (`terminar_lixo`) apaga tudo do `.lixo` sem `sujeira`. Caminho: sem atacante; o agente que recria o nome original durante o rename faz as duas voltas falharem, e a próxima varredura apaga trabalho não enviado (A1). Correção mínima: a sobra que sujou não fica em `.lixo/` (ou ganha prefixo que `terminar_lixo` pula e lista como `fica`). Esforço: P. Dono: `tech-lead`.

**O que está coberto (sem achado):** A4 link na entrada e `.lixo` link (`:540-547` `O_NOFOLLOW`; testes `test_a4_*`); A4 link dentro do `.lixo` não seguido (`rmtree` por fd; `test_a9_*`); A5 agente vigente, `agentes.json` ilegível segura tudo e recência de 60 min (`:452-482`, `:520-524`; `test_a5_*`), trava `flock` com `O_NOFOLLOW` (`:528-537`); `worktree remove` sem `--force` (`:571`; `test_nunca_force_no_worktree_remove`); `--apagar` só no `varrer` e sem `--seco` (`main`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, a suíte nova local e a sonda S1 (temporários só no scratchpad, HOME e XDG_STATE_HOME falsos do teste; nenhuma cópia real tocada). Faltam no PATH: gitleaks, zizmor, semgrep, osv-scanner (lacuna; o diff não traz segredo, dependência nem workflow).
