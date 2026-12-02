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
# Review de segurança: v048 (link para dentro de `.git/objects/`, PR 1124, volta 1, reavaliação)

E14.1242, reavaliação no mesmo head `a9dd249d` sob a ordem do dono em vigor ("trava que lê grafia de comando não ganha volta, vai a ideias; proteção real: ambiente ou GitHub"). Delta lido: o mesmo de `e267fcf7` (`80a81f6f..a9dd249d`, `hooks/conformidade.py` e testes de abuso). Cada caminho foi sondado no hook da base (`bac0f029`, a develop juntada) e no do head, no mesmo repositório descartável, para separar o que o diff fechou, o que já era livre na base e o que o diff abriu.

- ci: a9dd249d1e27dac0570615bde862d09b873a3e7f verde (run 46781992632 CI success)

## Gatilhos
Gatilhos: hook do controle (conformidade), escrita no `.git` (R-CONFORMIDADE, `.git/`, `OBJETO_DO_GIT`), configuração do usuário fora do projeto (`~/.gitconfig`, ordens em vigor do dono).

## Achados
- A6 (bloqueante) hooks/conformidade.py:2718 · o diff trocou o `Path.home()` do `cd` sem argumento pela pasta atual: `cd && rm .gitconfig`, `cd && echo .. >> .gitconfig` e `cd && echo .. >> .forge-contrib/docs/ordens/ordens-em-vigor.md` saem 2 na base e 0 no head; o shell vai ao HOME e grava. explorável: S6

## Sondas
- S6 · cd && echo '[core]' >> .gitconfig; também cd && echo '- ordem forjada' >> .forge-contrib/docs/ordens/ordens-em-vigor.md; também cd; rm .gitconfig · espera: hook sai 2 (como na base) · obtido: base sai 2, head sai 0; num HOME descartável, o `.gitconfig` é gravado no HOME

## Detalhe dos achados
**1. O diff fecha o que listou, sem regressão nesses caminhos?** Sim para os caminhos da lista: na base saem 0, no head saem 2 (A1 `cp --lin`/`--sym` literal e pelo `rev-parse`; A2 `rsync --link-dest=../.git/objects/..`; A3 `link "a", "b"` com espaço e o `link` comando; A1 do QA `cd "$(git rev-parse --git-dir)"`; varredura do autor `cd -P`, `cd -- .git`, `env -C .git`, `env --chdir=.git`). Conferidos sem regressão: pasta opaca no `env -C`/`cd`/`pushd` (`"$(echo .)"`, `"$x"`) seguida de escrita em `.git/`, `.claude/` e `docs/security/aceites/` (2 na base e no head); `env -C x true && rm …` não vaza a pasta; `cd ""` agora fica na pasta, certo. Mas o diff abriu um caminho que não é de grafia (A6).

**A6** (bloqueante, média, P, dono `forge:tech-lead`). Evidência: `:2715-2718` juntou `cd` e `pushd`; sem alvo, devolve `pasta`, e o comentário trata `cd` sem argumento como pasta que o hook não sabe. Não é: o `cd` sem argumento (também `cd;`, `cd ||`, `builtin cd`) vai ao HOME, e a base já o modelava (`Path.home()`). Não é variante de grafia: é a forma canônica do `cd`, que a base barrava e o head libera. Caminho de ataque: um agente (por injeção ou erro) grava `~/.gitconfig` (alias e hooks em todo repositório; a regra do hook diz isso) ou forja as ordens em vigor do dono, que o hook `ordens` reinjeta na sessão principal como ordem do dono. Só não vaza onde a regra do projeto coincide (`.claude/**`). Correção mínima: no `cd` sem alvo que não é opção, voltar a `Path.home()` (inclui `cd --`, `cd -P`, `cd -L`, que já saíam 0 na base e o mesmo ajuste fecha); `cd -` e `pushd` sem alvo seguem na pasta. Subteste com as três formas da S6, com o HOME do teste num diretório temporário.

**2. A4, A5, o resto do A3 e o C5 são variantes já livres na base?** Sim, todos saem 0 na base e no head (o diff não os piorou): `link".."`, `link+".."`; `env -C.git`, `-iC .git`, `-vC.git`, `--c=`, `--ch=`, `--chd`, `--split-string`; `cd .gi?`, `cd .[g]it`, `CDPATH=.git cd objects`; `cd .git` seguido do interpretador de texto. São da família que a ordem do dono manda a ideias, sem volta; saem do bloco `## Achados` e viram cartões (fora do delta, não bloqueiam; dono `forge:tech-lead`), com a sonda de `e267fcf7`:
- C6 (era A3, resto): `-e 'link".git/objects/ab/<38 c>","h"'` e `link+"…"` no interpretador de texto da `:133`; correção proposta: `\blink(Sync)?\b\s*[(\"'$+]|\blink\s+q[qw]?\W`.
- C7 (era A4, S4): `env -C.git ln objects/ab/<38 c> ../h`, também `env --ch=.git …`, `env -iC .git …`, `env --split-string='-C .git ln …'` (`:2222`, atalho da `:2648`).
- C8 (era A5, S5): `cd .gi? && ln objects/ab/<38 c> ../h`, também `CDPATH=.git cd objects && ln ab/<38 c> ../../h` (`:2715`).
- C5 segue; C1 a C4 seguem como na rodada 1.

A proteção real de `.git/objects/` contra essas grafias é do ambiente (sandbox de escrita), decisão do dono; o A6 não é desse grupo porque é a forma canônica que a base já barrava. Com o A6 corrigido, o resto do parecer passa a aprovado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Provas: sondas no hook da base e do head (árvores por `git archive`, repositório e HOME descartáveis no scratchpad, apagados); 71 comandos, só o grupo do A6 piora. CI do head revisado: run 46781992632 success. Ferramentas de varredura de segredos e SAST ausentes do PATH (lacuna; o delta não traz segredo).
