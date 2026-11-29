---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-metricas-tetos-retro
commit: 51ad562de7039eb10e24dad0e06fe9fd23efe658
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (MEDIDA-TETOS-RETRO, volta 1, E14.530)

Volta 1 do PR 1027, só o delta 7290aaec..51ad562d lido por `forge-check parecer delta` (no domínio: `bin/forge-ritmo`, `skills/kanban-metricas/SKILL.md`; fora: `tests/test_ritmo.py`, `tests/mutantes/v048-metricas-tetos-retro-3.json`, o fragmento do changelog, lidos só para conferir os testes e M16 a M19). A 1ª rodada (head 7290aaec, aprovado, sem achado) fica no git.

- ci: 51ad562de7039eb10e24dad0e06fe9fd23efe658 verde

## Gatilhos
Gatilhos: execução de processo externo com entrada do usuário (a ref de `--desde` chega ao git).

## Achados
- A1 (bloqueante) bin/forge-ritmo:101 · `--first-parent` com `--ancestry-path` não acha o merge quando o commit que sobe o teto não é a ponta do ramo mesclado (o caso comum de PR com mais de um commit): o motivo no corpo do merge é ignorado e sai sem-motivo (S1). O requisito A2 só vale com ramo de um commit.

## Sondas
- S1 · repositório de prova: ramo com "feat: sobe no ramo" (teto 110->300) e depois "docs: depois no ramo"; merge --no-ff com corpo "[afrouxa-regra: decisao]"; forge ritmo tetos --desde <base> · espera: motivo=afrouxa-regra, rc 0 · obtido: sem-motivo, rc 1 (rev-list devolve 0 merges)

## Detalhe dos achados
**A1.** Evidência: `bin/forge-ritmo:101`; o teste `tests/test_ritmo.py:215` (`sobe_no_ramo_e_mescla`) mescla um ramo de um commit só, em que o commit que sobe é o próprio pai do merge, único caso em que o git 2.43 devolve o merge com as duas opções juntas. Caminho de ataque: nenhum; a falha é fechada (mais `sem-motivo`, nunca menos), então não há ganho para quem escreve o texto do merge. Bloqueia como defeito provado do requisito A2 da volta (`R-REVIEW`). Severidade: baixa (medida, não portão). Correção mínima: trocar a busca por `git rev-list --first-parent --merges --reverse <sha>..HEAD` e ficar com o primeiro merge M em que `git merge-base --is-ancestor <sha> M` dá 0, mantendo a recusa quando `<sha>` já está em `M^1`; teste novo com um commit depois do que sobe no ramo (o caso de S1) e mutante que o guarde. Esforço: P. Dono: o autor do PR (`developer`).

**O pedido do brief (texto de outro PR não dá motivo):** conferido e mantido. Só o merge mais antigo da linha principal que contém o commit é lido (`merges[-1]`), e a recusa por `M^1` impede que um merge posterior conte; o teste `test_merge_posterior_nao_da_motivo_a_commit_da_linha_principal` e as sondas locais cobrem o merge posterior de outro PR, tanto para commit da linha principal quanto para commit trazido por um merge anterior sem a marca (sai `sem-motivo`, rc 1), e o ramo de tópico que mescla a `develop` com a marca no próprio merge não dá motivo ao teto que veio pela `develop`. A correção de A1 precisa manter essas duas recusas.

**Resto do delta, sem achado:** os argumentos novos do git (`<sha>..HEAD`, `<merge>^1`, `-1 --format=%B <merge>`) vêm só da saída do próprio git, em hexadecimal, por lista de argumentos sem shell; nada da entrada vira opção nem caminho. `:/{caminho}` (`bin/forge-ritmo:114`) prefixa as duas constantes de `FONTES_DE_TETOS` com a raiz do repositório, e `git show <rev>:<caminho>` já era relativo à raiz; a sonda de subpasta e a de `--desde '<sha>;touch pwn'` (sai 2, nada criado) seguem como na 1ª rodada. O subcomando segue só de leitura. A linha da skill (`skills/kanban-metricas/SKILL.md:37`) só renomeia o item. Os mutantes M16 a M19 guardam as linhas do delta; nenhum guarda o caso de A1.

Teste rodado localmente: o módulo `tests.test_ritmo`, 27 testes, OK. A suíte inteira fica com o CI do head (verde).

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: revisão estática e sondas locais em repositório de prova no diretório temporário; o varredor de segredos e o SAST não estão no PATH (lacuna registrada; o delta não traz credencial nem configuração).
