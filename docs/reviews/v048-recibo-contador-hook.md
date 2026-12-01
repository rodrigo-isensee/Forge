---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-recibo-contador-hook
commit: 01d4ac16452269134b8af312a8882e7595a9e5bd
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (E14.891, PR 1082, 1ª rodada)

Diff contra a `develop` (merge-base 7cc653a3b1b7, igual ao Base-sha): `hooks/recibo.py` novo, `hooks/ordens.py` sem corte, `hooks/hooks.json`, mapa do `bin/forge-testes`, derivados, fixtures e testes.

## Achados
- A1 (bloqueante) hooks/recibo.py:41 · a rodada só para na fala digitada do dono; o aviso de agente terminado abre turno novo (stop_hook_active falso) e a falha velha (agente sem recibo, texto em inglês) devolve a fala certa de novo, a cada turno até o dono escrever (S1, S2); medir recibo e idioma só no turno do Stop
- A2 (recomendado) hooks/ordens_teto.py:20 · a mensagem de recusa ("o hook ordens cortaria o fim") e a emenda "ordens em vigor" da ADR 0003 item 3 ainda descrevem o corte; pendência declarada no PR, vira cartão de documentação
- A3 (recomendado) tests/test_hooks.py:4576 · o nome test_acima_do_teto_corta_e_avisa afirma o contrário do que o teste prova; renomear num item que possa trocar o nome pela catraca

## Sondas
- S1 · transcrito [dono, Agent sem recibo, saída do contador, fala com a linha, <task-notification>, saída do contador] e final com a linha certa · espera: saída 0 (a falha é de outro turno, já voltou) · obtido: saída 2, "recibo (texto que abre com a linha do contador) antes de acionar o agente"
- S2 · transcrito [dono, saída do contador, texto em inglês, fala com a linha, <task-notification>, saída do contador] e final certa em português · espera: saída 0 · obtido: saída 2, "escreva em português"

## Verificação
- ci: 01d4ac16452269134b8af312a8882e7595a9e5bd verde
- `gh pr checks 1082` no head 01d4ac16: suíte 1/5 a 5/5, catraca (conferência), instalação, passos, verificações longas, python 3.14, teto de pulados e árvore já provada verdes; `bateria (espera parecer)` pendente só pelo parecer.
- Testes do diff, rodados aqui: `tests.test_hook_recibo` (27, OK), `tests.test_hook_ordens_teto` (23, OK), `tests.test_hooks -k Ordens -k recibo -k hooks_json` (30, OK).
- Mutantes: `bin/forge-mutante --processos 1 --base 7cc653a3 ...` nas 3 specs: M1 a M24 morreram, rc=0; `--cobertura --base`: toda guarda do diff coberta (o `hooks/hooks.json` é configuração).
- Tamanho (H1): cerca de 138 linhas de código (recibo.py 109, ordens.py 15, hooks.json 12, forge-testes 2), dentro do teto.
- Regex conferida contra a saída real do `forge-contador --quadro` (`0.48.5: 9 de 20` e `backlog: 63 abertos (Pronto para fazer 50 · ...)`): casa.

## Parecer
Reprovado por A1. O `hooks/recibo.py` mede recibo e idioma em todos os textos desde a última fala digitada do dono (`rodada`, linhas 31 a 44), mas o Stop dispara a cada turno do Jarvis, e o turno aberto por `<task-notification>` (que o `texto_do_dono` descarta, com razão) não fecha a rodada. Resultado provado nas sondas S1 e S2: uma falha antiga, que já voltou uma vez, devolve de novo a fala seguinte, que está certa e não tem como corrigir o passado; isso se repete em todo turno até o dono escrever, contra a ordem "a fala que falhar volta uma vez" (E14.854) e com custo de um turno por aviso de agente. Sugestão: para os critérios 1 (recibo antes do agente) e 3 (idioma), contar só os registros do turno corrente (desde o último registro `user` que não é `tool_result`, dono ou aviso); a linha do contador pode seguir procurando a saída na rodada inteira. Teste novo com S1 e S2 como casos, e mutante da guarda nova.

O resto está correto: o `ordens.py` deixa de cortar e põe o aviso logo depois da linha fixa; o `recibo` só fala pelo stderr, cala no `stop_hook_active`, não executa nada (ADR 0003, item 2) e trata registro torto. A2 e A3 não bloqueiam e viram cartão depois do merge.
