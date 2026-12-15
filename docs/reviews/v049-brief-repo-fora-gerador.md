---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-brief-repo-fora-gerador
commit: fd9ba7a11a1e05be4f207981a1719fc6f1fc97df
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049 (E1.2333, PR 1511, 1.ª rodada)

Revisão do `forge-check brief gerar --codigo-em` (E1.2326) em fd9ba7a1, diff contra a base 265e408f: `bin/forge-check`, `bin/forge-testes`, teste novo, duas specs de mutante e o fragmento do changelog.

## Achados

- A1 (bloqueante) bin/forge-check:11768 · No parecer, a cópia sai por `worktree add --detach` e o envio (ENVIO_LOCAL) manda commitar o parecer: o commit fica em HEAD solto, fora de qualquer branch (S1), e o dono não o acha para enviar. O brief tem de dizer onde o commit do parecer cai.
- A2 (recomendado) bin/forge-check:11908 · Com `--codigo-em`, o brief de parecer segue pedindo a linha `- ci:` pelo `gh pr checks` (G3) e o `forge-check pr --previo`, que leem um PR que a forma local não abre; decida o que vale sem PR.

## Sondas

- S1 · num repo com `melhoria/x` numa worktree do autor, `git worktree add --detach <rev> melhoria/x`, commit do parecer nela e `git branch --contains <sha>` · espera: o commit numa branch que o dono envia · obtido: 0 branches; `merge-base --is-ancestor <sha> melhoria/x` rc=1

## Parecer

Reprovado por A1.

- O que o cartão pede (checklist 1): o brief de código sai sem `git push`, sem `forge-copia clone` e sem o PQ do `ls-remote`, e sem a opção a saída não muda. Gerei os dois briefs, `codigo` e `review`, na base do próprio teste e eles batem com isso. As recusas (caminho relativo, fora da forma de shell, subpasta, pasta inexistente, o repositório de controle e uma worktree dele) têm teste de comportamento cada uma.
- A1 · bin/forge-check:11768 e :11889 · `--detach` impede o conflito com a branch que já está na worktree do autor, o que é correto. Mas o ENVIO_LOCAL diz "commit local só do parecer", e a linha da cópia, "a entrega é o commit local, que o dono do repositório envia". Em HEAD solto, esse commit não fica em `melhoria/x` (S1): o dono não o envia, e o `forge-check pr` da branch não vê o parecer. `test_parecer_sem_push_nem_clone` confere só o texto, então o defeito passa verde. Sugestão: nas etapas de parecer, o brief deve dizer o destino do commit, por exemplo o revisor informa o sha e o dono o traz para a branch, ou o parecer vai para uma branch própria do revisor. Inclua um teste que confira o destino. Severidade: bloqueia, porque contradiz o requisito do item: a entrega é o commit que o dono envia.
- A2 · bin/forge-check:11908 (`linha_do_ci_do_parecer`) e as PQs do `forge-check pr` · Fica fora do que o item declarou. Vira cartão.
- Guardas e mutantes (V2): cada linha de guarda nova tem um mutante por operando, nas duas specs em `tests/mutantes/`. As duas pernas `mutação (specs do diff)` do CI estão verdes. Rodei `python3 -m unittest tests.test_brief_repo_fora_gerador`: 13 testes, OK. O teste roda o subprocesso com `-I` e ambiente sem `GIT_`/`FORGE_`.
- Tamanho (H1): 48 linhas de código, um comportamento. Nomes e funções estão curtos e claros (checklist 3). O refactor fd9ba7a1 tira o `isdir` e se apoia no `git -C` que falha. Conferi que o `git()` roda com `-C <raiz>` e que a pasta inexistente cai em rc≠0, coberto por `test_pasta_inexistente_recusa`.
- Commits (checklist 9): 4 commits coerentes, em Conventional Commits em português.

- ci: fd9ba7a11a1e05be4f207981a1719fc6f1fc97df verde
`gh pr checks 1511` no head: tudo verde, a suíte 1-10, instalação, mutação nas duas specs, catraca (conferência) e bateria (passos, verificações longas). Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.
