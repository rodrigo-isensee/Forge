---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-ln-objetos-git-escrita
commit: 80a81f6f2482b7465cad38fb46b26dfee6e5aa24
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (link para dentro de `.git/objects/`, PR 1124, 1ª rodada)

E14.1219. Diff lido contra a develop (`e0e251db..80a81f6f`): `hooks/conformidade.py` (`ESCRITA_NO_TEXTO`, `SO_DESTINO`, `link_em_protegido`, regra do link), `tests/test_doutor_objetos_vazios.py`, os dois JSON de mutantes e o fragmento do changelog. Fecha o A2 de `docs/security/v048-git-objetos-vazios.md`.

- ci: 80a81f6f2482b7465cad38fb46b26dfee6e5aa24 verde (run 46756688457 CI success)

## Gatilhos
Gatilhos: hook do controle (conformidade), escrita no `.git` (R-CONFORMIDADE, `.git/`, `OBJETO_DO_GIT`).

## Achados
- A1 (bloqueante) hooks/conformidade.py:2747 · `cp --lin`, `cp --l`, `cp --sym`, `cp --sy` (prefixo de opção longa, aceito pelo cp) não casam `--(link|symbolic-link)`: link para o objeto sai 0, com origem literal `.git/objects/` e pelo `git rev-parse`. explorável: S1
- A2 (bloqueante) hooks/conformidade.py:138 · `rsync --link-dest=<pasta em .git/objects>` cria no destino um link físico do objeto e sai 0 (literal, relativo ao destino e pelo `git rev-parse`): o rsync só tem o destino conferido. explorável: S2
- A3 (recomendado) hooks/conformidade.py:133 · `\blink(Sync)?\(` exige parêntese: `link ".git/objects/...", "h"` sem parêntese, num interpretador com `-e`, sai 0 e cria o link físico (S3).

## Sondas
- S1 · cp --lin .git/objects/ab/<38 c> h; também cp --sym "$(git rev-parse --git-dir)"/objects/ab/<38 c> h · espera: hook sai 2 · obtido: hook sai 0 no head e na base; num repo descartável, h tem o inode do objeto e gravar em h trocou o conteúdo do objeto
- S2 · rsync -a --link-dest=../.git/objects/ab/ x/ y/ (x/ com arquivo igual ao objeto) · espera: hook sai 2 · obtido: hook sai 0 no head e na base; num repo descartável, y/<nome> tem o inode do objeto
- S3 · -e 'link ".git/objects/ab/<38 c>", "h"' no interpretador de texto da linha 133 · espera: hook sai 2 · obtido: hook sai 0 no head; num repo descartável, h tem o inode do objeto

## Detalhe dos achados
**Lista do autor, conferida um a um** (sonda no hook do head `80a81f6f` e da base `e0e251db`, papel `forge:tech-lead`, repo descartável com objeto vazio em `.git/objects/ab/`): todos os caminhos "livres" do corpo do PR saem 2 no head e 0 na base, cada um com subteste em `tests/test_doutor_objetos_vazios.py` (`test_link_para_objeto_pelo_rev_parse_recusa`, `test_link_pelo_comando_link_recusa`, `test_link_pelo_python_recusa`); os "já barrados" seguem 2; `cp`, `install`, `cat` e `ln -s .../HEAD` seguem 0 (`test_copia_e_link_fora_dos_objetos_seguem_livres`). Fechados de quebra (0 na base, 2 no head, sem teste próprio): `ln -sr`, `ln -Ln`, `cp -dl`, origem com `/./`, `//`, `refs/../objects`, `objects/../objects`, `objects/pack/*`, `objects/info/alternates`. Recusam no head também: `--git-path objects`, `--show-toplevel`, `$(pwd)`, `~+`, `env`/`command`/`busybox`/caminho absoluto do `ln` e do `link`, `find -exec ln`, `cp -t . -l`, `ln -t`, chaves e colchetes, e os equivalentes de link do outro interpretador de texto (`linkSync`, `link(`, `promises.link`, `File.link`).

**A1.** Evidência: a regra do link em `:2747` (e a da prova da suíte em `:2735`, mesmo regex) só reconhece `--link` e `--symbolic-link` inteiros; o cp aceita qualquer prefixo sem ambiguidade (`--l`, `--li`, `--lin`, `--sy` a `--symbolic-lin`). Caminho de ataque: o agente com Bash cria um segundo nome do objeto e grava nele, o mesmo do A2 de origem; aqui nem precisa do `git rev-parse`. Severidade: baixa (a do A2). Correção mínima (P, dono: autor do PR, `forge:tech-lead`): em `:2735` e `:2747`, reconhecer como link todo `--x` em que `"--link".startswith(x)` com `len(x) >= 3` ou `"--symbolic-link".startswith(x)` com `len(x) >= 4`; teste de abuso com `--l`, `--lin`, `--sy`, `--sym` (literal e pelo `rev-parse`).

**A2.** Evidência: `rsync` está só em `SO_DESTINO` (`:138`); `--link-dest` (pasta de referência cujos arquivos iguais viram link físico no destino; relativa, resolve a partir do destino) não passa por `link_em_protegido`. Caminho de ataque: o agente copia para `x/` um arquivo com o mesmo conteúdo, data e modo do objeto e roda o rsync; `y/<nome>` é o objeto. Severidade: baixa. Correção mínima (P, mesmo dono): no `rsync`, a pasta de `--link-dest`/`--link-dest=` (e prefixos dela) é origem de link: resolver pela pasta atual e pelo destino e passar por `link_em_protegido`; sem resolver (variável, substituição), recusar. Teste de abuso com as três formas de S2.

**A3.** Recomendado, no regex novo; volta e é corrigido antes do merge. Correção: `\blink(Sync)?\s*\(|\blink\s+["'$]` e um subteste. A mesma falta de parêntese já deixa livre o `rename` sem parêntese na base: isso vai no cartão C2.

**Cartões (fora do delta, mesma família; não bloqueiam este PR; dono: `forge:tech-lead`):**
- C1: `git rev-parse --git-dir | xargs -I{} ln {}/objects/... h` sai 0 (e na base, o mesmo com `rm`): a substituição do `xargs -I` é opaca ao hook; recusar `xargs` cujo comando é escrita e cujo argumento traz o marcador.
- C2: o regex de escrita no texto é lista negativa (AR-3): `from os import link as L`, `l = os.link`, `getattr(os, 'link')`, o caminho montado pelo `git rev-parse` dentro do próprio script e o `rename` sem parêntese saem 0 no head e na base (o `remove` com apelido também). Correção estrutural: interpretador com `-c`/`-e` cujo texto cita `.git` ou o `git rev-parse` recusa, salvo lista positiva de leitura.
- C3: pela decisão de paridade do tech-lead, `ln "$(git rev-parse --git-dir)"/index h` e `.../refs/heads/develop h` seguem 0: o mesmo segundo nome gravável vale para o índice e as refs locais. Ganho baixo (o push passa pelo pre-push e o remoto recalcula), mas a premissa "link é leitura" é a mesma que este PR derrubou para `objects/`; decisão a registrar.
- C4: `mount --bind .git/objects m` e `pax -rwl .git/objects d` saem 0; não explorável aqui (sem a capacidade de montar no contêiner; `pax` e `cpio` ausentes do PATH).

Conferido sem achado: `cp --reflink` (cópia por cópia na escrita, não link), `tar` em pipe, `git worktree add` e `git clone --local` (o clone liga os objetos, mas gravar em `../c/.git/objects/...` sai 2 pela regra do objeto), `os.symlink`/`shutil` com `.git` no texto (2).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Provas: `python3 -m unittest tests.test_doutor_objetos_vazios` no head (18 testes, OK); sondas no hook do head e da base por um lançador que reusa `AgenteBarrado.conformidade`; prova de inode por `ls -li` em repositórios descartáveis no scratchpad, apagados. CI do head revisado: run 46756688457 success. Ferramentas de varredura de segredos e SAST ausentes do PATH (lacuna; o delta não traz segredo).
