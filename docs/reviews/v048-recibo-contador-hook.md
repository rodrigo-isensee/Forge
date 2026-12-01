---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-recibo-contador-hook
commit: 8371f3b79a2f7c4ee5a64c5aec2a3b9e47b31173
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (E14.939, PR 1082, volta 1)

Revalidação delta (H3): li só `forge-check parecer delta docs/reviews/v048-recibo-contador-hook.md`, intervalo 01d4ac16..8371f3b7, domínio código e testes: `hooks/recibo.py`, `tests/test_hook_recibo.py`, `tests/mutantes/v048-recibo-contador-hook-4.json`, as fixtures `tests/hooks/recibo/` (duas novas `turno-*`, duas com a chamada do Bash), `docs/hooks-fixtures.md` e o fragmento do changelog.

## Achados
- A2 (recomendado) hooks/ordens_teto.py:20 · fora do delta, segue da 1ª rodada: a recusa e a emenda "ordens em vigor" da ADR 0003 item 3 ainda descrevem o corte; vira cartão de documentação depois do merge
- A3 (recomendado) tests/test_hooks.py:4576 · fora do delta, segue da 1ª rodada: o nome test_acima_do_teto_corta_e_avisa afirma o contrário do que o teste prova; vira cartão depois do merge

## Sondas
- S1 · transcrito [dono, Agent sem recibo, Bash do contador, fala com a linha, <task-notification> com a forma real (isSidechain falso, origin task-notification), Bash do contador] e final com a linha certa · espera: saída 0 · obtido: saída 0, stderr vazio
- S2 · transcrito [dono, Bash do contador, texto em inglês, fala com a linha, <task-notification>, Bash do contador] e final certa em português · espera: saída 0 · obtido: saída 0, stderr vazio
- S3 · controle [dono, Agent sem recibo, Bash do contador] no mesmo turno · espera: saída 2 · obtido: saída 2, "recibo (texto que abre com a linha do contador) antes de acionar o agente"

## Verificação
- ci: 8371f3b79a2f7c4ee5a64c5aec2a3b9e47b31173 verde
- `gh pr checks 1082` no head 8371f3b7: suíte 1/5 a 5/5, instalação, passos, verificações longas, python 3.14, teto de pulados, árvore já provada, catraca (conferência) e pareceres verdes; `bateria (espera parecer)` pendente só pelo parecer.
- Forma real do aviso conferida num transcrito local: registro `user` com `content` texto, `origin.kind` task-notification e `isSidechain` falso; o `abre_turno` o aceita (a marca `is*` só exclui com valor verdadeiro).
- Testes do diff, rodados aqui: `tests.test_hook_recibo` e `tests.test_hook_ordens_teto` (58, OK); `tests.test_hooks -k recibo -k Ordens -k hooks_json` (30, OK).
- Mutantes: `bin/forge-mutante --processos 1 --base 01d4ac16` na spec `-4`: M25 a M32 morreram, rc=0; spec `-3` de novo (a linha 91 mudou de alvo): M17 a M24 morreram, rc=0. `--cobertura --base 7cc653a3`: toda guarda coberta, fora `hooks/hooks.json` (configuração); com `--base 01d4ac16` a ferramenta marca a linha 91 sem mutante só por ler a spec nova, e o M23 da `-3` a cobre e morre.
- Tamanho (H1): `hooks/` e `bin/` somam 142 linhas acrescentadas contra a base, com docstring e linhas vazias; dentro do teto.

## Parecer
Aprovado. A1 resolvido: o `falhas` mede recibo e idioma só no turno do Stop (`turno`, linha 90, desde o último registro que `abre_turno`: `user` de texto sem marca `is*` nem `tool_result`), e o aviso de agente abre turno sem fechar a rodada, então a falha de um turno que já voltou não volta de novo (S1, S2). A linha do contador segue lida na rodada inteira, agora só do resultado cujo `tool_use_id` é de um Bash do assistente que chama `forge-contador --quadro`. Cada guarda nova tem mutante declarado e teste do ramo de falha (meta no meio do turno, resultado do agente, Bash sem o contador, outra ferramenta, chamada vinda de registro `user`). A2 e A3 não bloqueiam.
