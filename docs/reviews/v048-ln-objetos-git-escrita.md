---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-ln-objetos-git-escrita
commit: a9dd249d1e27dac0570615bde862d09b873a3e7f
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (PR 1124, E14.1240, revalidação da volta 1)

Delta lido: `forge-check parecer delta docs/reviews/v048-ln-objetos-git-escrita.md`, intervalo `80a81f6f..a9dd249d` sem o que veio da develop: `hooks/conformidade.py`, `tests/test_doutor_objetos_vazios.py`, `tests/apoio_volta_unica.py`, `tests/test_hooks_volta_lancador.py`, `tests/provas/v0479-corpus-custo.md`, as specs `v048-ln-objetos-git-escrita{,-2,-3,-4}.json` e `v0451-n1n3.json`, o fragmento do changelog. Commits da volta: `11f9310e`, `49058c4c`, `609b02aa` e o merge `a9dd249d`.

- ci: a9dd249d1e27dac0570615bde862d09b873a3e7f verde

`gh pr checks 1124`: run 46781992632 (headSha `a9dd249d`, `completed success`), suíte 1-10/10, bateria (passos, python 3.14, verificações longas, pareceres), instalação, teto de pulados, árvore já provada e catraca (conferência) em `pass`; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, que esperam o parecer e o rótulo. Não rerrodei a suíte.

À mão: `python3 -m unittest tests.test_doutor_objetos_vazios` (22 testes, OK); `bin/forge-mutante` nas quatro specs `v048-ln-objetos-git-escrita*.json` (M1 a M27) e em `v0451-n1n3.json --ids L1,L2,L3`: os 30 morreram.

## O que conferi
- **A1 da segurança (prefixo longo do cp).** `LINK_DO_CP` aceita `--l…--link` e `--sy…--symbolic-link`, e não `--s` (ambíguo no getopt do cp, que o recusa). `test_cp_com_prefixo_da_opcao_longa_recusa` roda a sonda S1 literal e os controles `cp --lin x h`, `cp --s …` em rc 0; M5, M6 e M24 morrem.
- **A2 da segurança (`rsync --link-dest`).** `rsync_link_dest` lê a pasta pela atual e pelo destino, recusa o opaco e o curinga, e o link `g -> .git`. `test_rsync_link_dest_no_git_recusa` roda a sonda S2 e deixa livres `--link-dest=../x` e `--compare-dest`; M7, M9 a M11 e M17 a M19 morrem.
- **A3 da segurança (`link` sem parêntese).** A regex nova casa `link "…"`, `link q(…)`, `File.link "…"` e `os.link (`; os controles `print("link")` e `link "a", "h"` fora do protegido seguem em rc 0. M2 e M8 morrem.
- **A1 do QA (cd no git-dir).** `pasta_do_cd` e `pasta_do_lancador` cobrem `cd`/`pushd` pelo `rev-parse`, pela variável, opaco que cita o git-dir, `cd -P`, `cd --`, `env -C`, `env --chdir[=]`; `env ls -C` não troca a pasta; a pasta do `env -C` não segue na linha. M12 a M16, M20 a M23, M25 a M27 morrem.
- **Merge com a develop e o teto do corpus.** `MEDIDA_DO_CORPUS["interpretador"]` = 6719304 = 6719012 (develop) + 292 (medido entre `e0e251db` e o head da volta), +0,004%, abaixo do 0,5% da alçada do time; subprocessos 6047 vêm da develop. A prova está em `tests/provas/v0479-corpus-custo.md`, "LN-OBJETOS-GIT-ESCRITA", e a parte 3/10 do CI (o teste do corpus) passou no head.
- Tamanho: cerca de 45 linhas de código na volta, um comportamento (os caminhos de link ao `.git/objects`). Commits em Conventional Commits; o fragmento do changelog foi atualizado.

## Sondas
- S1 · `cd && echo x > .claude.json` (pasta atual: repositório; `~/.claude.json` protegido) · espera: rc 2, "configuração do usuário: ~/.claude.json", como na develop em `bac0f029` · obtido: rc 0 no head `a9dd249d`; na base, rc 2

## Achados
- A1 (bloqueante) hooks/conformidade.py:2718 · `cd` sem argumento devolve `pasta` (antes, `Path.home()`): a escrita relativa depois do `cd` para o home deixa de ser conferida (sonda S1, rc 0 no head e rc 2 na base). Afrouxa uma trava. Volte ao `Path.home()` quando `args` é vazio, com teste do ramo e mutante.
- A2 (recomendado) hooks/conformidade.py:2180 · Segue do parecer anterior (A1 de `80a81f6f`): o link físico pelo `git rev-parse` para HEAD e refs continua livre. Fica para um cartão da segurança.
