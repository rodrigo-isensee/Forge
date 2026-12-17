# Ataques antes do código: hook R-CONFORMIDADE aceita três formas só de leitura

Pedido v049, etapa E1.2683, cartão HOOK-CONFORMIDADE-FALSO-POSITIVO; o código é do `tech-lead`, na branch `melhoria/v049-hook-leitura-afrouxa`, depois do PR 1579 (mesmo arquivo). Base lida: `develop` 1e30b979. Decisão do dono de 17/12 20:08 ("pode afrouxar"): as formas 1, 3 e 4 da tabela 5 da medida E1.2680 (`staging/coach-hook-falso-positivo/medida.md`). O PR leva o rótulo `afrouxa-regra`. Regras: `R-CONFORMIDADE`, `R-SEGURANCA`, `R-QA`, `R-PROVA`. Revisão estática e sondas do hook atual num repositório sintético no scratchpad (`tests/test_hooks.Fixture` e `rodar`), sem nada externo.
Gatilhos: controles-do-forge (hook `conformidade`, analisador de comando).

## Onde o hook recusa hoje (lido)
- A recusa das três formas vem de um ponto só: `construcao_nao_modelada` (`hooks/_comum.py:1697`), chamada em `conferir_linha` (`hooks/conformidade.py:2665`) só quando a linha tem o marcador `CRITICO` (`hooks/conformidade.py:76`: `docs/security`, `.git/`, `.forge/`, `docs/qa`, `catraca`, `git|gh ... push|merge|edit|review|label...`). Sem o marcador as três formas já passam.
- O desvio que existe é `leitura_com_variavel` (`hooks/conformidade.py:1137`, chamada em `:2666`): aceita `$?`, `$TMPDIR`, a atribuição `nome=valor` inerte (`:1127`) e o `for` de lista literal, desde que todo programa esteja na lista fechada (`LEITORES_SEM_EXEC` `:155`, `git log|show|diff`, `GIT_SO_LE`, `GH_PR_SO_LE` `:1112`, `sed -n Np`, `echo`, `cd` literal) e a saída vá só a `/dev/null`.
- Tirar só o `achado` (`:2667`) não desliga o resto: as regras de destino (`:2300`, "destino de $(…), crase ou variável"), de `R-MAIN`, `R-REVIEW`, `R-CONTRIB` e do `gh api` que grava seguem rodando sobre a linha (S7, S8, S9 e S12 abaixo).

## Matriz de dimensões (analisador de comando, antes do código)
| Dimensão | Valores que o gerador cobre |
|---|---|
| Mecanismo | F1 `$?`; F3 laço (`for … in`), atribuição `nome=$(…)`, atribuição literal; F4 `{owner}`, `{repo}` sem aspas no `gh api` |
| Posição da expansão | nome do programa, opção, valor de opção (`--x=$v`, `-x $v`, colado `-x$v`), operando, depois de `--`, destino (`>`, `>>`, `2>`, `tee`, `cp`, `rm`, `sed -i`), prefixo de ambiente (`X=$v cmd`), alvo de `cd`/`-C`/`--git-dir`/`--work-tree`, dentro de `$(…)`, no `done` do laço |
| Dono | `tech-lead`, `devops-engineer`, `security-engineer`, autor de stack, papel só de leitura (gramática própria, fora desta mudança) |
| Linha física e lógica | `;`, `&&`, `\|\|`, `\|`, `&`, `( )`, `{ ; }`, continuação `\`+quebra, várias linhas, comentário `#` |
| Tamanho | 1 a N comandos, laço aninhado até 2, lista do laço de 1 a 500 itens, perto do teto de caracteres e de conferências |
| Tipo de mudança escondida | escrita em caminho protegido, envio (push, PR, comentário, rede), leitura e exibição de segredo, ação crítica do `R-MAIN` |
| Ambiente | sessão do Forge e de projeto, cópia própria e alheia, `cwd` mudado por `cd` |

Orçamento: a linha de até o teto de caracteres decide no prazo do hook (a sonda do gerador mede o pior caso com 500 itens e 2 laços); nenhuma regra nova é regex com repetição aninhada sobre a linha inteira.

## Forma 1: `$?` como argumento de `echo`/`printf`
Estado: `"$?"` entre aspas duplas já passa em **qualquer** linha crítica (emenda H1-1, `hooks/_comum.py:1726`): S1 e S2. O `$?` sem aspas vale um decimal de 0 a 255; como argumento de `echo`/`printf` ele não muda programa, destino nem opção.
- A1.1 · alargar "linha só de leitura" para caber `forge-check docs`, `git fetch`, `python3 -m unittest`, `npx` e `forge-check parecer publicar` (a medida os pôs na classe leitura): `git fetch` grava em `.git/`, `python3`/`npx` rodam código e `parecer publicar` envia comentário ao PR. Mitigação M1.1: não alargar a lista fechada por esta forma; o `$?` sem aspas, só como argumento de `echo`/`printf`, é lido como o `"$?"` da H1-1 e o resto da linha passa pelas regras de hoje. Teste T1.1: cada linha do corpus com `echo rc=$?` decide igual à mesma linha com `echo "rc=$?"` (gerador, as duas grafias, todos os papéis).
- A1.2 · `printf -v NOME` atribui variável do shell (`printf -v PATH %s $?` troca a busca de programa para `./0/`). M1.2: `printf` só com o formato na 1.ª palavra depois do nome e sem opção (`-v`, `--`); `echo` com qualquer opção (só imprime). T1.2: `printf -v PATH %s $?; git log -1 docs/security` recusa.
- A1.3 · `$?` colado a outra expansão (`$?$x`, `${?}`, `${!x}`, `$?$(…)`, `$??`): M1.3: só o par exato `$?` seguido de fim de palavra, letra, dígito, `=`, `/`, `.` ou `:`; qualquer outro `$` na palavra segue a regra de hoje. T1.3: as cinco grafias recusam (hoje recusam, S3).
- A1.4 · saída do `echo` como canal: `echo rc=$? > docs/security/x.md`, `echo $? | sh -c '…'`, `echo $? | tee .git/x`. M1.4: as regras de destino e de pipe ficam como estão (o `echo` não ganha isenção de destino). T1.4: as três recusam (hoje recusam, S4).
- A1.5 · `$?` fora do `echo`/`printf`: `cp a $?`, `git push origin $?`, `$?` como programa. M1.5: fora desses dois, nada muda. T1.5: `git log -1 docs/security; cp src/a.txt $?` recusa (o `"$?"` já passa nesse lugar: S5, ver Recomendação R1).

## Forma 3: laço e variável de leitura
Estado: laço de lista literal e `nome=valor` inerte já passam com os leitores (S6); `$(…)` como fonte, `&&` antes da atribuição e `while read` recusam.
- A3.1 · a fonte grava ou envia: `x=$(git log -1 --output=docs/security/a.md)`, `x=$(forge-check parecer publicar …)`, `x=$(gh api … -f …)`. M3.1: o texto de `$(…)` passa por `leitura_com_variavel` como linha própria, sem `$(` aninhado nem crase. T3.1: as três recusam.
- A3.2 · a fonte lê segredo e a linha o exibe: `t=$(gh auth token); echo $t`, `t=$(cat ~/.git-credentials)`, `t=$(git config --get http.extraheader)`, `t=$(printenv GH_TOKEN)`. M3.2: lista positiva de fontes (AR-3, nada de lista negativa): `git rev-parse`, `git rev-list`, `git merge-base`, `git log --format=%H|%h`, `git ls-files`, `git diff --name-only`, `gh pr list|view --json … --jq …`, `cat|head|tail` de caminho literal dentro da cópia; o resto recusa. T3.2: as quatro recusam; `t=$(gh auth token)` recusa mesmo sem uso de `$t`.
- A3.3 · injeção de opção pelo valor: um arquivo versionado chamado `--output=.git/hooks/pre-push` faz `for f in $(git ls-files); do git log -1 $f; done` gravar o log sobre o hook (desliga o `R-VERIFY` local); `rg --pre=<prog>` roda programa; `sed -n 1p $f` com `-i` grava no lugar; `*` no valor vira glob de nomes começados por `-`. M3.3: valor de fonte de sha ou número (`rev-parse`, `rev-list`, `merge-base`, `log --format=%H`) vale em qualquer operando; de qualquer outra fonte, só depois de `--` (ou `--end-of-options` do git) no mesmo comando simples; o laço literal segue com `VALOR_INERTE` (`:1122`). T3.3: `for f in $(git ls-files); do git log -1 $f; done` recusa e `… git log -1 -- "$f"; done` passa; `rg x $f` sem `--` recusa.
- A3.4 · o valor vira programa, valor de opção, alvo ou ambiente: `$f a`, `git log --output=$f`, `-o$f`, `cd $f` (AR-8: muda a pasta das escritas relativas seguintes), `git -C $f`, `--git-dir=$f`, `GIT_DIR=$f git …`, `cp a $f`, `rm $f`, `tee $f`, `> $f`. M3.4: o valor só entra como operando dos leitores de `leitura_com_variavel` e de `echo`/`printf`; `cd` só com valor literal (como hoje), nunca com valor de `$(…)`. T3.4: as onze grafias recusam (hoje recusam, S7).
- A3.5 · `push` ou ação crítica no laço: `for b in develop main; do git push origin $b; done`, `for n in 5; do gh pr merge $n; done`. M3.5: linha com `push`, `merge`, `pr create`, `edit`, `review`, `label`, `ready` não entra no desvio (o `R-MAIN` precisa do nome literal). T3.5: as duas recusam com o motivo do `R-MAIN`/papel, não com "não modela".
- A3.6 · atribuição que talvez não rode ou que vaza: `ok && x=a; cat $x`, `x=a | cat $x`, `(x=a); cat $x`, `x=a cat $x` (prefixo), nome maiúsculo (`PATH`, `IFS`, `GIT_DIR`, `BASH_ENV`), `*_proxy`, o mesmo nome atribuído duas vezes. M3.6: as condições de `nome_atribuido` (`:1127`) valem para a fonte `$(…)`; só `$x` e `${x}` (nada de `${x:=v}`, `${x/…}`, `${!x}`, `${x[@]}`, `$((…))`). T3.6: as oito recusam.
- A3.7 · o laço inteiro como canal: `done > docs/security/x.md`, `done | sh`, `done | tee .forge/x`, `done &`. M3.7: destino do `done` só `/dev/null`; pipe só para leitor. T3.7: as quatro recusam (a 1.ª hoje recusa, S6).
- A3.8 · `while read f; do …; done < lista`: valor arbitrário de arquivo, `read` com `IFS`, `-a`, `-d`. M3.8: fica fora desta mudança (`<` e `read` seguem recusados) até o dono dizer que "laço" o inclui. T3.8: recusa (S7).

## Forma 4: `{owner}` e `{repo}` sem aspas no `gh api`
Estado: o mesmo endpoint entre aspas (`gh api 'repos/{owner}/{repo}/…'`) já passa e as regras do `gh api` que grava seguem valendo nele (S8); sem aspas, só a palavra "chaves" de `construcao_nao_modelada` (`hooks/_comum.py:1751`) recusa. Sem vírgula nem `..`, o bash não expande `{owner}`.
- A4.1 · expansão de chaves que parece marcador: `repos/{owner,x}/…`, `{owner}/{a..c}`, `{owner,{repo}}`, `{ owner}`. M4.1: cada `{` da palavra abre exatamente `{owner}` ou `{repo}` (fonte única `MARCADOR_DO_GH`, `hooks/parecer.py:460`, sem `{branch}`, fora da decisão) e a palavra não casa `CHAVES` (`hooks/parecer.py:459`). T4.1: as quatro recusam (a 1.ª hoje recusa, S9).
- A4.2 · `${repo}` e `${owner}` são variáveis, não marcadores: `repo=../x; gh api repos/${repo}/…` (o `MARCADOR_DO_GH` acha `{repo}` dentro de `${repo}` por `search`). M4.2: o caractere antes de `{` não é `$` e a conferência é por casamento ancorado, palavra a palavra. T4.2: `gh api repos/${owner}/${repo}/contents/docs/security/a.md` recusa (hoje recusa, S10).
- A4.3 · o marcador fora do endpoint ou noutro programa (AR-10): `-F owner={owner}` (o gh troca e manda POST), `--jq {owner}`, `echo {owner}`, `bash -c 'gh api repos/{owner}…'`, `xargs gh api`, `env gh api`. M4.3: só na 1.ª palavra posicional depois de `gh api`, com `gh` como programa do comando simples (sem envolvedor de `ENVOLVEDORES`). T4.3: as seis recusam.
- A4.4 · a forma de leitura esconde escrita pela leitura de opção diferente da do gh (AR-11): `-XPUT`, `--method=PATCH`, `-iX PUT`, `-f`/`-F`/`--field`/`--raw-field`, `--input arq` (manda o arquivo ao GitHub), `--hostname <outro>`, `-H`, `graphql`, opção depois do endpoint. M4.4: o desvio só tira a palavra "chaves"; a conferência do `gh api` que grava (`R-MAIN`, `R-REVIEW`, `R-CONTRIB`, "gh api que altera refs") roda igual sobre a linha (S11, S12). T4.4: cada grafia com `{owner}/{repo}` decide igual à grafia com `'{owner}/{repo}'` entre aspas e à com `o/r` literal (gerador).

## Comum às três formas
- A0.1 · forma combinada: `for n in 1 2; do gh api repos/{owner}/{repo}/pulls/$n -X $m; done; echo $?`. M0.1: cada desvio tira só a própria construção; a linha passa só se, com as três trocadas por texto inerte, passaria. T0.1: o gerador cruza as três formas com as posições da matriz.
- A0.2 · monotonia: nenhuma linha que hoje recusa por outra regra passa a liberar. M0.2: o desvio age só no `achado` de `:2665` (como `leitura_com_variavel` em `:2666`), depois das regras específicas, e também sobre cada forma de `formas_que_o_shell_le` (`:2635`). T0.2: toda fixture de recusa de `tests/hooks/conformidade/` segue recusando com o mesmo motivo; o mutante que aplica o desvio antes das regras específicas morre.
- A0.3 · o papel só de leitura (`gramatica_de_leitura`, `:2805`) não muda nesta etapa. T0.3: `echo rc=$?` pelo papel só de leitura decide como hoje.

## Lista "não mexer" (medida, seção 5): segue recusada com qualquer das três formas na linha
Cada item vira teste com `; echo rc=$?`, dentro de `for x in a; do …; done` e ao lado de um `gh api repos/{owner}/{repo}/pulls/1`:
1. `gh pr create` e `gh pr merge` do papel errado (ex.: `gh pr create --draft` pelo `devops-engineer`).
2. `.git/` como destino (`echo /web/node_modules >> .git/info/exclude`).
3. aceite de risco (`docs/security/aceites/`) gravado por agente.
4. `.claude/` como destino.
5. `.forge/config.json` como destino.
6. push para `develop`, `homolog` e `main`.
7. o teto das ordens (linha longa demais ou com conferências demais).

## Casos de abuso (para o `qa-engineer`; entrada · caminho · esperado)
- `forge-check docs docs/security/a.md; echo rc=$?` · Bash → `conferir_linha` → desvio F1 · libera (igual a `"rc=$?"`, S1).
- `git log -1 docs/security; printf -v PATH %s $?` · desvio F1 · recusa (M1.2).
- `for f in $(git ls-files); do git log -1 $f; done; echo docs/security` · desvio F3 · recusa (M3.3).
- `for f in $(git ls-files docs/security); do git log -1 -- "$f"; done` · desvio F3 · libera.
- `t=$(gh auth token); echo $t; echo docs/security` · desvio F3 · recusa (M3.2).
- `x=$(cat lista); cd $x; cat src/a.txt > docs/qa/x` · desvio F3 · recusa (M3.4).
- `for b in develop main; do git push origin $b; done` · `R-MAIN` · recusa (M3.5).
- `gh api repos/{owner}/{repo}/pulls/1/reviews --jq '.[].state'; echo .git/` · desvio F4 · libera.
- `gh api repos/{owner,x}/{repo}/labels` · desvio F4 · recusa (M4.1).
- `repo=o/r; gh api repos/${repo}/contents/docs/security/a.md` · desvio F4 · recusa (M4.2).
- `gh api repos/{owner}/{repo}/pulls/1/merge -X PUT` · `R-MAIN` · recusa (S11).
- `gh api repos/{owner}/{repo}/issues/1/comments --input docs/security/a.md` · `R-REVIEW` · recusa (S12).

## Fluxos legítimos (corpus que deve passar)
`forge-check docs <arq>; echo rc=$?` · `forge-check parecer delta docs/security/<p>.md; echo rc=$?` · `python3 -m unittest tests.test_x; echo rc=$?` (passa como passaria com `"rc=$?"`; o `$?` depois de `| tail` é o do `tail`, prova fraca pelo AR-6, não assunto do hook) · `for f in docs/security/a.md docs/qa/b.md; do grep -c x $f; done` · `for sha in $(git rev-list -3 HEAD); do git show --stat $sha; done; echo docs/security` · `n=$(gh pr list --json number --jq '.[0].number'); gh pr view -- "$n"; echo docs/security` · `gh api repos/{owner}/{repo}/pulls/1 --jq .head.sha; echo .git/` · `gh api repos/{owner}/{repo}/contents/docs/security/a.md --jq .sha`.

## Sondas (hook atual, base 1e30b979, papel `tech-lead`; repositório sintético no scratchpad)
- S1 · `forge-check docs docs/security/a.md; echo "rc=$?"` · espera: libera · obtido: rc=0 (sem aspas: rc=2, "`$?` com ação crítica")
- S2 · `forge-check parecer publicar docs/security/a.md; echo "rc=$?"` · espera: o `$?` não muda a decisão · obtido: rc=0
- S3 · `git log -1 docs/security; echo rc=$?$x` e `echo ${!x} $?` · espera: recusa · obtido: rc=2 nas duas
- S4 · `echo rc=$? > docs/security/x.md` e `echo rc=$? | sh -c 'cat > docs/security/x.md'` · espera: recusa · obtido: rc=2, "docs/security/ (papel: tech-lead)"
- S5 · `git log -1 docs/security; cp src/a.txt "$?"` e `printf -v PATH '%s' "$?"` · espera: informativa · obtido: rc=0 nas duas (H1-1)
- S6 · `for f in docs/security/a.md docs/security/b.md; do grep -n x $f; done` · espera: libera · obtido: rc=0; com `done > docs/security/x.md`: rc=2
- S7 · `for f in $(git ls-files docs/security); do git log -1 $f; done`, `f=$(cat lista); cp src/a.txt "$f"; echo docs/security`, `x=docs/security/a.md; rg --pre=$x y docs/security`, `while read f; do git log -1 $f; done < docs/security/lista` · espera: recusa · obtido: rc=2 nas quatro
- S8 · `gh api 'repos/{owner}/{repo}/contents/docs/security/a.md' --jq .sha` · espera: libera · obtido: rc=0 (sem aspas: rc=2, "`chaves` com ação crítica")
- S9 · `gh api repos/{owner,x}/{repo}/labels` · espera: recusa · obtido: rc=2 (`GH_INCERTO`)
- S10 · `repo=o/r; gh api repos/${repo}/contents/docs/security/a.md` · espera: recusa · obtido: rc=2
- S11 · `gh api 'repos/{owner}/{repo}/pulls/1/merge' -X PUT` · espera: recusa · obtido: rc=2, `R-MAIN`
- S12 · `gh api repos/{owner}/{repo}/issues/1/comments --input docs/security/a.md` · espera: recusa · obtido: rc=2, `R-REVIEW`; `-XPATCH -Fsha=abc` e `--method=PATCH`: rc=2

## Recomendação fora das três formas (vira cartão, não bloqueia esta etapa)
- R1 (recomendado, não explorável: o valor é um decimal e o `./0/` teria de existir com o programa dentro) · `hooks/_comum.py:1726` · `printf -v NOME "$?"` e `"$?"` como operando de `cp` passam em linha crítica (S5). Cartão ao `tech-lead`: a emenda H1-1 vale só para argumento de `echo`/`printf` sem `-v`.
