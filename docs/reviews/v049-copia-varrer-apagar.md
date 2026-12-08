---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-varrer-apagar
commit: 0acfe874bbe387d21d3f798b639ce01f5f1cfc15
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 E1.829 e revalidações E1.853 e E1.892 (PR 1294, `forge-copia varrer --apagar`, PR-4 do desenho limpeza-clones-velhos)

## Escopo lido
Diff `f56da2dc..0ec42a60`: `bin/forge-copia` (+132/-9, 141 linhas, dentro do H1), `tests/test_forge_copia_varrer.py` (classe `Apagar`, 10 testes), `tests/mutantes/v049-copia-varrer-apagar{,-2,-3,-4}.json` (25 mutantes), `tests/mutantes/v049-copia-varrer-seco-3.json` (a guarda do `varrer` sem flag) e `changelog.d/v049-copia-varrer-apagar.md`. Confrontado com as condições 1 a 5, "Como sai" e A1, A4, A5, A9 de `docs/arquitetura/limpeza-clones-velhos.md`.

- CI da rodada 1: head 0ec42a60 verde
- checks lidos (`gh pr checks 1294`): suíte 1/10 a 10/10, instalação, bateria passos/verificações longas/python 3.14, teto de pulados, catraca conferência todos `pass`; só `bateria (espera parecer)` pendente, à espera deste parecer
- teste do item: `python3 -m unittest tests.test_forge_copia_varrer` · Ran 24 tests, OK
- mutantes: `bin/forge-mutante --processos 1` nas 4 specs do item · os 25 `morreu`; a guarda realinhada de `v049-copia-varrer-seco-3.json` (`bin/forge-copia:648`) e a de `v0476-stack-deps.json` (`bin/forge-copia:266`) · `morreu`; `--cobertura --base f56da2dc` · nenhuma linha sem mutante

## Julgamento dos pontos pedidos
- **Condição 5 no `--seco`:** correta. O desenho põe "fora de uso agora" no critério de quem sai, e o `--seco` só serve se prevê o `--apagar`; sem ela, o `--seco` marcaria `sairia` cópias que o `--apagar` deixa. A mudança só desloca casos de `sairia` para `fica` (lado seguro), e os testes do `--seco` passaram a envelhecer a cópia, sem afrouxar nenhuma asserção.
- **Specs realinhadas:** a de `v049-copia-varrer-seco-3.json` troca só o trecho para a linha nova do `main`, e o teste que mata é o mesmo (recusa do `varrer` sem flag); a de `v0476-stack-deps.json` (comando ausente sai 1) segue única porque a variável nova virou `erro`. As duas morrem no head. O texto da guarda do `varrer` ainda diz "o --apagar é a PR-4", sem efeito no veredito.
- **Desenho:** flock com `O_NOFOLLOW` e `LOCK_NB`; `.lixo` aberto com `O_DIRECTORY|O_NOFOLLOW` e `rmtree` por `dir_fd`; segunda `sujeira()` depois do gh e terceira depois do rename, com volta ao nome; worktree por `git worktree remove` sem `--force` (o teste com a conferência neutralizada prova a recusa do git); todo git na cópia pelo `BLINDADO`. A dúvida (`agentes.json` ilegível, HEAD não lido, `lstat` que falha) segura a cópia. Cada ataque tem teste de comportamento, sem teste que lê a fonte.

## Achados
- A1 (recomendado) bin/forge-copia:463 · O agentes.json é lido por read_text (segue link, sem teto, FIFO bloqueia a varredura) e o arquivo None vira set(); o vigia lê pelo agentes.ler_estado e trata None como dúvida. Usar ler_estado e devolver None sem arquivo daria a mesma leitura do desenho.
- A2 (recomendado) bin/forge-copia:581 · Cópia que sujou e não voltou ao nome fica em .lixo/ com rc 0, e a próxima varredura a apaga pelo terminar_lixo sem sujeira(): trabalho não enviado sai. Raro (dois renames falham), mas contar como falha (rc 1) e conferir no terminar_lixo fecha o caminho.
- A3 (recomendado) bin/forge-copia:556 · Link dentro de .lixo/ nunca sai (rmtree recusa link) e toda varredura seguinte sai 1 para sempre; os.unlink(nome, dir_fd=lixo) no link é seguro (não segue) e encerra a sobra.
- A4 (recomendado) bin/forge-copia:623 · principal_confiavel só reconhece extensions.worktreeconfig=true; o git aceita yes, on e 1 como verdadeiro. Ler com git config --type=bool --get (ou normalizar o valor) fecha a grafia alternativa; gatilho só pela config do principal, que o sandbox não escreve. (rodada 2)
- A5 (recomendado) bin/forge-copia:348 · O --ignore-submodules=all depende de rede ser verdadeiro, que hoje só a conferida passa; o vínculo "rede, logo sombra" é implícito. Um parâmetro próprio (sombra=True) ou a flag sempre ligada no status deixa a barreira explícita. (rodada 3)

## Parecer da rodada 1
Aprovado no head 0ec42a60. Faz o que a PR-4 pede, sem PR-5 a PR-7 misturadas; guardas com mutante e teste do ramo de falha; CI do head verde. Os três achados são recomendados (nenhum tem gatilho alcançável hoje fora de erro do sistema de arquivos ou escrita no estado protegido) e viram cartões depois do merge.

## Revalidação no head 6ce630fd (E1.853, volta 1 do E1.828)
Delta lido: `forge-check parecer delta docs/reviews/v049-copia-varrer-apagar.md`, intervalo `0ec42a60..6ce630fd`, no domínio `bin/forge-copia` (+117 linhas: `config_da_copia`, `estado`, `sombra`, `principal_confiavel`, `conferida`, `remover`, `terminar_lixo`), `tests/test_forge_copia_varrer.py` (12 testes novos), `tests/mutantes/v049-copia-varrer-apagar-{5,6}.json` (15 mutantes), o realinhamento de uma guarda em `v048-copia-limpar-pr-mesclado.json` e outra em `v049-copia-caminho-real.json` (o texto novo de `head_do_pr_mesclado`) e o fragmento do changelog. Nada fora do delta foi relido.

- ci: 6ce630fda6fb5c728b2707c5437fe9585c8c7e43 verde
- checks lidos (`gh pr checks 1294`, head 6ce630fd): suíte 1/10 a 10/10, instalação, bateria passos/verificações longas/python 3.14/pareceres/suíte verde, teto de pulados, catraca e catraca conferência todos `pass`; só `bateria (espera parecer)` pendente
- testes do delta, um por vez: `python3 -m unittest tests.test_forge_copia_varrer` · Ran 36 tests, OK; os dois testes das guardas realinhadas em `tests.test_forge_copia.Limpar` · Ran 2 tests, OK
- mutantes: `bin/forge-mutante --processos 1 tests/mutantes/v049-copia-varrer-apagar-5.json` recusado pelo semáforo da máquina (load1/nproc perto de 2,3 contra o teto 0,75, sem baixar em 5 min); vale a execução do autor no corpo do PR (as specs `-5` e `-6` e as duas guardas realinhadas, todos `morreu`; `--cobertura --base f56da2dc` sem linha sem mutante). Cada guarda nova tem mutante e teste de comportamento do ramo de falha; nenhum lê a fonte.

### O que a volta fecha
- **A1 da segurança (filtro na janela):** a sujeira depois do gh roda pela `sombra` (`bin/forge-copia:590`): `GIT_COMMON_DIR` nosso com config própria sem driver, `env -i` com `AMBIENTE`, links só para refs, logs, worktrees e `info/exclude`; a releitura de `config_da_copia` antes dela dá o sinal. `test_s1_j1_filtro_na_janela`, `test_j3_include_e_includeif_na_janela` e `test_ambiente_herdado_nao_chega_ao_git_da_sombra` provam o caminho. O veredito de segurança é do `security-engineer`; aqui, a lógica está correta e coberta.
- **A3 da segurança e A2 deste parecer (sobra suja):** a cópia que não volta ao nome vira `.lixo/fica-<nome>-<epoch>`, que o `terminar_lixo` lista e nunca apaga (`test_j9_sobra_suja_nao_some_na_varredura_seguinte`). O rc segue 0 nesse caso; essa parte do A2 continua cartão.
- **V1 do adendo `limpeza-a7-sem-janela.md`:** rede do PR mesclado no principal com `--no-write-fetch-head` (S-B), `worktree remove` com o comum do principal no ambiente e `wt_ok` lido uma vez (S-C), `log.showSignature=false` e `core.untrackedCache=false` no `BLINDADO` (J5). Bate com a linha V1 da tabela de corte.
- **J11 (commondir da worktree):** `GIT_DIR` e `GIT_COMMON_DIR` no ambiente do remove fazem o status filho ignorar o `commondir` gravável; a `sombra` recusa o `.git` de worktree que não aponta para `<comum>/worktrees` (`test_j11_commondir_da_worktree_na_janela`, `test_worktree_com_git_para_fora_do_principal_fica`).
- **Extração de `config_da_copia`:** sem mudança de comportamento em `conferir_entrada` (o mutante da lista positiva em `-6.json` morre pelo teste antigo do A7).

### Teto excedido (258 linhas)
O corte sugerido pelo `forge-check pr` (PR 1 `conferir_entrada` 149, PR 2 o resto) não separa comportamento: o git atribui ao contexto `conferir_entrada` o bloco inteiro que vem depois dele (`travar`, `terminar_lixo`, `sombra`, `conferida`, `remover`), e o PR 2 fica com a chamada no `varrer` e no `main`. O PR 1 seria código sem chamador e sem teste possível (todo teste passa por `varrer --apagar`). Cortar na outra linha (a PR-4 de 141, depois a V1 de 117) também não serve: a PR-4 sozinha mantém o A1 bloqueante da segurança e não passa no `R-SEGURANCA`, e a V1 só existe sobre o `remover` da PR-4; o adendo põe a V1 no PR 1294, antes do merge. O separável que sobra é o J9 (`fica-*`, poucas linhas, a 4d do adendo), que não traz o item a 150. O teto excedido se sustenta; a linha `teto: excedido, 258 linhas, ...` já está no corpo do PR.

## Parecer
Aprovado no head 6ce630fd. A volta fecha o A1 e o A3 da segurança, a V1 do adendo e o J11, com mutante e teste de comportamento por guarda; CI do head verde. O teto excedido se sustenta. O A4 é recomendado e vira cartão depois do merge, com o A1 a A3 da rodada 1.

## Revalidação no head 0acfe874 (E1.892, volta 2 do E1.828)
Delta lido: `forge-check parecer delta docs/reviews/v049-copia-varrer-apagar.md`, intervalo `6ce630fd..0acfe874`, no domínio `bin/forge-copia` (status com `--ignore-submodules=all` quando há `rede`; a `conferida` lê o índice pela sombra e segura a cópia com gitlink 160000 ou índice ilegível), `tests/test_forge_copia_varrer.py` (2 testes da S2), `tests/mutantes/v049-copia-varrer-apagar-4.json` (2 guardas novas: gitlink no índice e status sem descer), a guarda "sem a sombra, a worktree fica" de `-6.json`, a do arquivo ignorado de `v049-copia-caminho-real-2.json` e a do `-uall` de `v049-copia-limpar-clone-d2.json` realinhadas ao texto novo. Nada fora do delta foi relido.

- ci: 0acfe874bbe387d21d3f798b639ce01f5f1cfc15 verde
- checks lidos (`gh pr checks melhoria/v049-copia-varrer-apagar`, head 0acfe874): suíte 1/10 a 10/10, instalação, bateria passos/verificações longas/python 3.14/pareceres/suíte verde, teto de pulados, catraca e catraca conferência, todos `pass`; só `bateria (espera parecer)` pendente
- testes do delta, um por vez (`FORGE_SUITE_PROCS=1`): os 2 da S2, `test_worktree_com_git_para_fora_do_principal_fica` e os 2 de `tests.test_forge_copia.Limpar` das guardas realinhadas · Ran 5 tests, OK
- mutantes (`bin/forge-mutante --processos 1 --ids`, uma guarda por vez): gitlink no índice (`bin/forge-copia:640`) `morreu`; status sem descer, arquivo ignorado e `-uall` (`bin/forge-copia:348`) `morreu`; sem a sombra a worktree fica (`bin/forge-copia:637`) `morreu` por erro (sem a guarda, o `g` None quebra o `ls-files`); `--cobertura --base 6ce630fd` · as linhas 348, 637 e 640 cobertas

### O que a volta fecha
- **S2 da segurança (submódulo na janela):** a `conferida` lê o índice pela sombra e a cópia com gitlink fica (`test_s2_submodulo_na_janela_fica`, clone e worktree, janelas 1 e 2); o gitlink gravado depois da leitura do índice não faz o status descer (`--ignore-submodules=all`), e a conferência depois do rename o vê e devolve a cópia ao nome (`test_s2_submodulo_depois_da_leitura_do_indice`). O veredito de segurança é do `security-engineer`; a lógica está correta e coberta.
- **Janela entre a conferência e o `worktree remove`:** sondada à mão (S1); o git recusa a worktree com submódulo antes do status filho, sem executar o filtro.
- **Teto (266 linhas):** a volta soma 8 linhas à mesma V1; o julgamento da revalidação anterior vale, e a linha `teto: excedido, 266 linhas, ...` está no corpo do PR.

## Sondas
- S1 · worktree com gitlink no índice e `sub/` com filtro na config dele; `git worktree remove` com o comum do principal e `env -i` (git 2.53.0) · espera: recusa sem rodar o filtro · obtido: rc 128, "working trees containing submodules cannot be moved or removed", sem a marca

## Parecer da rodada 3
Aprovado no head 0acfe874. A volta fecha a S2 da segurança com mutante e teste de comportamento por guarda, sem furo novo no delta; CI do head verde. O A5 é recomendado e vira cartão depois do merge, com o A1 a A4.
