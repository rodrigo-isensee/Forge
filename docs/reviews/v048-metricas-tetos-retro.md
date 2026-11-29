---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-metricas-tetos-retro
commit: 51ad562de7039eb10e24dad0e06fe9fd23efe658
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.528, PR 1027, delta da volta 1 até 51ad562d)

Revalidação: li só o delta de `forge-check parecer delta docs/reviews/v048-metricas-tetos-retro.md`, intervalo `7290aaec..51ad562d`: `bin/forge-ritmo`, `tests/test_ritmo.py`, `tests/mutantes/v048-metricas-tetos-retro-3.json`, `skills/kanban-metricas/SKILL.md`, `changelog.d/v048-metricas-tetos-retro.md`.

## Verificação
- ci: 51ad562de7039eb10e24dad0e06fe9fd23efe658 verde (run 46297806918: bateria, instalação, suíte 1/5 a 5/5, teto de pulados, catraca e conferência, todos `pass`).
- Testes do diff, à mão: `python3 -m unittest tests.test_ritmo` · 27 testes, OK.
- Mutantes declarados: `bin/forge-mutante --processos 1 tests/mutantes/v048-metricas-tetos-retro-3.json` · M16 a M19 morreram.
- A1 da 1.ª rodada: resolvido. O `git log` usa `:/caminho`, e `test_rodado_de_subpasta_acha_o_teto_que_subiu` cobre a subpasta (M16 morre).
- A3 da 1.ª rodada: resolvido. A linha da skill diz "Tetos do Forge".
- A2 da 1.ª rodada: o autor o implementou com `mensagem_do_merge`. Os 3 testes passam, mas só cobrem o ramo de um commit único mesclado direto. Veja A4.

## Achados
- A4 (bloqueante) bin/forge-ritmo:101 · Com `--first-parent`, o `--ancestry-path` do git 2.43 só vê descendentes no caminho do primeiro pai: se o commit do teto não é a ponta do ramo (outro commit depois, parecer ou merge da develop), não acha o merge e sai `sem-motivo`, rc=1 (S1, S2, S3). No Forge, o parecer vem sempre depois do código.

## Sondas
- S1 · ramo `feat: sobe no ramo` 110->300 e depois `docs: depois`; develop anda; merge --no-ff com corpo `[afrouxa-regra: decisão do dono]` · espera: motivo=afrouxa-regra, rc=0 · obtido: `sem-motivo · feat: sobe no ramo`, rc=1
- S2 · ramo sobe 110->300, develop anda, ramo faz merge da develop, develop mescla o ramo com `[afrouxa-regra: y]` no corpo · espera: motivo=afrouxa-regra, rc=0 · obtido: `sem-motivo · feat: sobe`, rc=1
- S3 · sub-ramo sobe 300->400, mesclado em ramo2, ramo2 mesclado na develop com `[afrouxa-regra: w]` no corpo · espera: motivo=afrouxa-regra, rc=0 · obtido: `sem-motivo · feat: sobe sub`, rc=1

## Parecer
Reprovado por A4. O docstring e o changelog dizem que o motivo vem do corpo do merge que trouxe o commit, mas no caso comum o código não acha esse merge: no Forge, todo PR tem commits de parecer depois do código. A medida segue com `sem-motivo` falso, o mesmo efeito que o A2 apontou. Na sonda de depuração (S2), `git rev-list --first-parent --merges --ancestry-path <sha>..HEAD` volta vazio; sem `--ancestry-path`, volta o merge.

Correção no autor: liste os merges da linha principal (`rev-list --first-parent --merges <sha>..HEAD`, sem `--ancestry-path`). Do mais antigo para o mais novo, escolha o primeiro com `merge-base --is-ancestor <sha> <merge>`; se `<sha>` já é ancestral do `^1` desse merge, devolva "". A guarda do commit direto (M17) fica como está.

Testes que faltam: na `Tetos`, um ramo com um commit depois do que sobe o teto (S1) e um ramo que mesclou a develop antes do merge (S2), com mutante para a guarda nova. A1 e A3 fecham. Na volta, revalido só o delta.
