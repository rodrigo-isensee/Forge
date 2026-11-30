---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-conformidade-leitura-variavel
commit: 2bf5a23e1c5c5a933cc093f9f9b727509b4b040b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.600, PR #1036, volta 1 no head 2bf5a23e)

Delta lido: `forge-check parecer delta` de be407ceb a 2bf5a23e (commits ee986634 e 2bf5a23e): `VARIAVEL_LIDA` vira lista fechada (`$?` em qualquer lugar; `$TMPDIR`/`${TMPDIR}` só no início da palavra), `<` recusa (entrada e heredoc), 11 fixtures `-bloqueia` novas, 2 `-libera` trocadas para `$TMPDIR`, teste da S3 que roda o bash e mutantes M11 a M14. Fora do delta nada foi relido.

## Achados anteriores
- A1 (1.ª rodada, `$_`): resolvido. `$_` e `${_}` saem da forma lida; S1 e S2 dão False na prova no head, e a S3 virou `test_leitura_com_variavel_nao_grava_pelo_sublinhado` (bash em pasta descartável, ambiente limpo, `--noprofile --norc`), que passa.

## Casos do A2 de QA (decisão do dono 29/11 20:11, 2b)
Rodados contra `leitura_com_variavel` no head, todos False: `cat <<$X`, `cat $F<$G`, `cat ~/.ssh/$F` (os três citados no A2 de `docs/qa/v048-conformidade-leitura-variavel.md:50`), mais `cat <<$TMPDIR`, `cat $TMPDIR<$TMPDIR`, `cat 0<$TMPDIR`, `git log HEAD$IFS--output=x`, `git diff ${_}`, `cat $TMPDIR_X`, `cat ${TMPDIR:-/etc}/x`, `cat "x$TMPDIR"`, `cat $HOME/x`, `$1`, `$$`, `$!`, `$-`, `$@`, `${!X}`, `git diff --output=$TMPDIR/x`, `git diff --output $TMPDIR/x`, `rg --pre $TMPDIR/x y`. Seguem True só as formas pretendidas: `echo $?`, `grep -n x "$TMPDIR/x"; echo $?`, `cat "$TMPDIR"/x`, `cat ${TMPDIR}x`, `cat $TMPDIR-x` (este último é caminho no bash; a prova o trata como opção depois da troca, o que só restringe).

## Verificações
- ci: 2bf5a23e1c5c5a933cc093f9f9b727509b4b040b verde
- CI: `gh pr checks 1036` rc=0 com o head do PR em 2bf5a23e (suíte 1/5 a 5/5, instalação, passos, verificações longas, teto de pulados, árvore provada e catraca verdes). Suíte inteira não rerrodada.
- À mão (testes do arquivo mudado que o delta toca): `test_leitura_com_variavel_recusa_o_que_nao_prova_leitura`, `test_fixtures_da_leitura_com_variavel` e `test_leitura_com_variavel_nao_grava_pelo_sublinhado`: `Ran 3 tests ... OK`.
- Mutantes (`bin/forge-mutante --processos 1`): M11, M12, M13 (linha 1061) e M14 (linha 1071) morreram; M1, com o `de` atualizado, morreu. Um mutante por guarda mudada.

## Leitura (checklist)
- Escopo: o delta faz o que o A1 e o A2 pediram, sem mais; 17 linhas no hook, dentro do teto H1; changelog atualizado com a lista fechada.
- A premissa agora vale: só entram `$?` e o `$TMPDIR` do ambiente, que a linha não define (atribuição, `read`, `for` e `export` seguem recusados), e só no início da palavra, onde não esconde caminho sensível nem divide palavra.
- O teste com subprocesso limpa o ambiente (só PATH, a pasta descartável como casa e `GIT_CONFIG_NOSYSTEM`) e não chama Python; o ramo de falha é testado pelo comportamento (o arquivo intacto), não pelo texto da fonte.
- Commits: dois, Conventional Commits em português, com a etapa.

## Parecer
Aprovado. O A1 está resolvido e todos os casos de ataque do A2 de QA passam a ser recusados, com teste, fixture e mutante para cada guarda nova; CI do head verde.
