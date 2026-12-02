---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-ln-objetos-git-escrita
commit: fb810effb0807682a044b7877d307d758948b779
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (PR 1124, E14.1250, revalidação da volta 2)

Delta lido: `forge-check parecer delta docs/reviews/v048-ln-objetos-git-escrita.md`, intervalo `a9dd249d..fb810eff`: `hooks/conformidade.py`, `tests/test_doutor_objetos_vazios.py`, as specs `v048-ln-objetos-git-escrita-3.json` e `-4.json`. Commit da volta: `fb810eff`. O parecer anterior (`0085cd35`) reprovou pelo A1.

- ci: fb810effb0807682a044b7877d307d758948b779 verde

`gh pr checks 1124`: run 46790771908 (CI, headSha `fb810eff`, `completed success`), suíte 1-10/10, bateria (passos, python 3.14, verificações longas, pareceres), instalação, teto de pulados, árvore já provada e catraca (conferência, run 46790771942) em `pass`; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, que esperam o parecer e o rótulo. Não rerrodei a suíte.

À mão: `python3 -m unittest tests.test_doutor_objetos_vazios` (23 testes, OK); `bin/forge-mutante` em `-4.json --ids M25,M28` e `-3.json --ids M23` (as três entradas tocadas no delta): as três morreram.

## O que conferi
- **A1 (cd sem alvo).** `hooks/conformidade.py:2721`: sem alvo, `cd`, `cd --` e `cd -P` devolvem `Path.home()`; `cd -` (OLDPWD) e `pushd` sem alvo seguem na pasta atual, que o hook não sabe. O ramo com alvo ficou igual (só saiu do ternário). Resolvido.
- **Teste.** `test_escrita_no_home_depois_do_cd_sem_alvo_recusa` troca o HOME por pasta temporária, roda a S6 da segurança (as três formas literais) e a S1 deste review, mais `cd --` e `cd -P`, todos em rc 2, com `~/.claude.json` na mensagem e o `.gitconfig` do HOME não criado; os controles `cd -`, `pushd` e `cd docs` seguem em rc 0. Comportamento do ramo de falha, por subprocesso com `-I` e ambiente limpo.
- **Mutante M28.** `Path.home() if False else pasta` morre no teste novo. M23 e M25 tiveram o `de` reescrito para a forma nova da linha e seguem morrendo.
- Tamanho: 5 linhas de código na volta, um comportamento. Commit em Conventional Commits.

## Sondas
- S1 · `cd && echo x > .claude.json` (HOME temporário) · espera: rc 2, "~/.claude.json" · obtido: rc 2 no head `fb810eff` (teste novo, OK)
- S6 · `cd && echo '[core]' >> .gitconfig`; `cd && echo '- ordem forjada' >> .forge-contrib/docs/ordens/ordens-em-vigor.md`; `cd; rm .gitconfig` · espera: rc 2 · obtido: rc 2 no head `fb810eff` (teste novo, OK)

## Achados
- A2 (recomendado) hooks/conformidade.py:2180 · Segue dos pareceres anteriores: o link físico pelo `git rev-parse` para HEAD e refs continua livre. Fica para um cartão da segurança.
