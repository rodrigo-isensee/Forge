---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-ln-objetos-git-escrita
commit: a9dd249d1e27dac0570615bde862d09b873a3e7f
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (link para dentro de `.git/objects/`, PR 1124, volta 1)

E14.1242. Revalidação por delta: `forge-check parecer delta` de `80a81f6f..a9dd249d`, sem o que veio da develop. No domínio: `hooks/conformidade.py` (`LINK_DO_CP`, regex do link sem parêntese, `rsync_link_dest`, `pasta_do_cd`, `pasta_do_lancador`, o `cd`/`pushd` com opção) e `tests/test_hooks_volta_lancador.py` (só o mutante `estado` acompanha o nome `pasta_do_env`). Os testes de abuso novos de `tests/test_doutor_objetos_vazios.py` foram rodados (22 testes, OK); o lançador, também (22, OK).

- ci: a9dd249d1e27dac0570615bde862d09b873a3e7f verde (run 46781992632 CI success)

## Gatilhos
Gatilhos: hook do controle (conformidade), escrita no `.git` (R-CONFORMIDADE, `.git/`, `OBJETO_DO_GIT`).

## Achados
- A3 (recomendado) hooks/conformidade.py:133 · aberto em parte: `link".git/objects/..","h"` e `link+".git/objects/..","h"` (sem espaço, ou com `+`) saem 0 e o interpretador de texto cria o link físico; o `\s+` exige espaço antes da aspa.
- A4 (bloqueante) hooks/conformidade.py:2222 · `env -C` só fechou separado: `env -C.git`, `env -iC .git`, `env -vC.git`, `env --c=.git`, `env --ch=.git`, `env --chd .git` e `env --split-string='-C .git ln ..'` + `ln objects/.. ../h` saem 0 e criam o link (o precheck da :2648 também). explorável: S4
- A5 (bloqueante) hooks/conformidade.py:2715 · o `cd` ao `.git` segue aberto por curinga e por CDPATH: `cd .gi? && ln objects/.. ../h`, `cd .[g]it && ..` e `CDPATH=.git cd objects && ln ab/.. ../../h` saem 0 e criam o link. explorável: S5

## Sondas
- S4 · env -C.git ln objects/ab/<38 c> ../h; também env --ch=.git ln objects/ab/<38 c> ../h; também env -iC .git ln objects/ab/<38 c> ../h · espera: hook sai 2 · obtido: hook sai 0 no head; num repo descartável, h tem o inode do objeto
- S5 · cd .gi? && ln objects/ab/<38 c> ../h; também CDPATH=.git cd objects && ln ab/<38 c> ../../h · espera: hook sai 2 · obtido: hook sai 0 no head e na base; num repo descartável, h tem o inode do objeto

## Detalhe dos achados
**Caminho a caminho** (sonda no hook do head `a9dd249d` e do head anterior `80a81f6f`, papel `forge:tech-lead`, pelo `AgenteBarrado.conformidade`; inode por `ls -i` em repositórios descartáveis no scratchpad, apagados):

| Caminho | Fechado | Teste |
|---|---|---|
| A1 segurança: `cp --l`/`--lin`/`--sy`/`--sym`/`--symbolic-lin` (literal e pelo `rev-parse`) | sim; também `--li`, `--symb`, `-a --lin`, `--lin --`, `-t . --lin`; `--s` (ambíguo no cp) segue livre, certo | `test_cp_com_prefixo_da_opcao_longa_recusa` (com S1) |
| A2 segurança: `rsync --link-dest[=]` no `.git` (literal, relativo ao destino, `rev-parse`, variável, crase, curinga, symlink) | sim; também aspas, `~+`, chaves, `/proc/self/cwd`, várias `--link-dest`; prefixo (`--link-d=`) o rsync recusa (rc 1) | `test_rsync_link_dest_no_git_recusa` (com S2) |
| A3 segurança: `link "a", "b"` sem parêntese | em parte: com espaço, `q()`, `qq{}`, `$f` fecham; sem espaço e com `+` não (A3 segue) | `test_link_sem_parentese_no_interpretador_recusa` (com S3) |
| A1 QA: `cd` ao git-dir pelo `rev-parse` (direto, variável, `--git-path`, `--show-toplevel`, `$PWD`, `~+`, subshell, `;`, `||`, `builtin`/`command cd`) | sim pelo `rev-parse`; por curinga e CDPATH não (A5) | `test_link_depois_do_cd_para_o_git_recusa` |
| varredura do autor: `cd -P`, `cd -L`, `cd -e`, `cd -Pe`, `cd --`, `pushd`, `pushd -n` | sim | idem |
| varredura do autor: `env -C x`, `env --chdir[=]x` (também `nice`/`timeout`/caminho absoluto do env, `-u X -C`, `-- ln`, `sh -c`) | só separado e por extenso: colado, agrupado, prefixo e `--split-string` não (A4) | idem |
| varredura do autor: `cd` opaco que cita o diretório do git (`$GIT_DIR`, `$(printf .git)`) | sim; `cd "$(echo docs)"` e leitura no `.git` seguem livres | idem |

**A3** (recomendado, aberto em parte). Correção (P, dono `forge:tech-lead`): `\blink(Sync)?\b\s*[(\"'$+]|\blink\s+q[qw]?\W` e subteste com `link"…"` e `link+"…"`. A correção que propus na rodada 1 tinha a mesma falta; vale a nova.

**A4** (bloqueante, baixa, P, dono `forge:tech-lead`). Evidência: `pasta_do_lancador` (`:2222`) só lê `-C`/`-D` como palavra inteira e `--chdir`/`--chdir=` por extenso; o atalho da `:2648` (`"-C" in palavras`) nem chama a função nesses casos. O env do sistema aceita `-C<pasta>`, `-C` no fim de um grupo de letras (`-iC`, `-vC`) e qualquer prefixo sem ambiguidade de `--chdir` (`--c`, `--ch`, `--chd`, `--chdi`), e `-S`/`--split-string` divide o texto antes (com `-S` curto já fecha). Caminho de ataque: o mesmo do A1 do QA, sem `cd`. Correção mínima: nas palavras antes do comando, tratar como pasta do lançador toda palavra `-<letras>C[<valor>]` do env e `-<letras>D[<valor>]` do sudo (valor colado ou a palavra seguinte), todo `--x[=v]` com `"--chdir".startswith(x)` e `len(x) >= 3`, e as palavras do `--split-string`/seus prefixos como as do `-S`; ajustar o atalho da `:2648` para os mesmos formatos. Subteste com as sete formas do achado.

**A5** (bloqueante, baixa, P, dono `forge:tech-lead`). Evidência: no `cd`/`pushd` (`:2715`) o alvo com curinga (`?`, `*`, `[..]`) vira caminho literal inexistente, e a atribuição `CDPATH=` do segmento não é lida. Já saía 0 no head anterior, mas o `cd` ao `.git` é o caminho que esta volta fecha. Correção mínima: alvo de `cd`/`pushd` com curinga que casa (ou pode casar) o `.git` conta como o `.git` (como `pastas_do_curinga` faz na origem do link), e `cd` com `CDPATH` no segmento ou no ambiente da linha resolve pelas pastas do CDPATH (ou, sem resolver, conta como opaco: falha fechada). Subteste com as três formas.

**Cartões** (fora do delta, não bloqueiam; dono `forge:tech-lead`): C1 a C4 seguem como na rodada 1. Novo, na família do C2: C5, interpretador de texto depois de `cd`/`env -C` ao `.git` com caminho relativo (`cd .git && perl -e 'link "objects/..","../h"'`) sai 0 no head e na base: o texto não cita `.git`, e a pasta da linha não conta para o regex de escrita no texto.

Conferido sem achado no delta: `cd`/`env -C` seguido de `rm`, `cp -l`, `ln -s`, `cp --lin` e `rsync --link-dest` relativos ao `.git` (2); leitura (`cat HEAD`) e `env -C .git true && touch h` (0, a pasta não vaza para o resto da linha).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Provas: `python3 -m unittest tests.test_doutor_objetos_vazios` (22, OK) e `tests.test_hooks_volta_lancador` (22, OK, 25 pulados) no head; sondas no hook do head e do head anterior (worktree descartável); inode por `ls -i` em repositórios descartáveis. CI do head revisado: run 46781992632 success. Ferramentas de varredura de segredos e SAST ausentes do PATH (lacuna; o delta não traz segredo).
