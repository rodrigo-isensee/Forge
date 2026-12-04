---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-reserva-sessao-morta
commit: 0282769a874cea2678521940d5e3f098b49cc2d0
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049, PR 1169 (reserva de sessão morta noutro namespace), E1.118

## Achados
- A1 (recomendado) tests/test_agentes_namespace_morto.py:85 · duas linhas em branco entre `test_mesmo_namespace_com_sessao_viva_fica_mesmo_com_vida_velha` e `test_a_hora_do_evento_vale_para_a_vida`; só formato.
- A2 (recomendado) hooks/agentes.py:383 · `carimbar_vida` lê `namespace_de_pid()` de novo a cada evento, e `sessao_morta` já o leu no `vigentes` do mesmo evento; passar o `atual` evita a leitura dupla e a chance de as duas divergirem no meio do evento.

## Parecer
Aprovado. 1.ª rodada, instância diferente do autor (E1.97), diff `37d3e976...0282769a`: 4 commits, 7 arquivos, `hooks/agentes.py` com +44/-6 (dentro do teto H1, um comportamento só).

O que o cartão I-241 pede está feito, sem mais: `sessao_morta(registro, agora)` desvia o registro de outro namespace para `namespace_extinto`, que só dá por morto com `vida` finita, não booleana, vencida em `VIDA_S` (= `_maquina.BATIMENTO_S`, sem constante duplicada) e com `proc_proprio()`. Sem namespace atual, sem `pidns` gravado, `vida` ausente, malformada ou no futuro, o registro fica e segue o prazo, como pede o R-TETO (dúvida mantém). O `kill(pid, 0)` segue só no mesmo namespace. `carimbar_vida` toca só registros com o `pidns` do evento e roda depois das recusas (`bloquear`), logo evento recusado não prolonga vida. `vigentes` e `caidos_da_sessao` recebem a hora do evento, então a mesma prova decide a liberação e o `interrompidos`. Os outros leitores de `vigentes` (`bin/forge-status`, `bin/forge_sempre_atual.py`, `hooks/vigia.py`) herdam a regra; no sandbox do Bash `proc_proprio()` é falso e nada sai por namespace. O risco de dois containers vivos sobre o mesmo clone está declarado no PR e fora do modelo da fábrica (uma máquina, um container por clone); não bloqueia.

Specs antigas realinhadas (`trava-agente-morto.json` M1, `v0479-bp3-s3-registro.json` M1 a M3): só o texto `de`/`para` acompanha a chamada nova; a guarda e o teste citado não mudam. TRAVA-PREPUSH-PRESA fora do item, como o PR diz (outro arquivo).

Testes: os 16 novos exercitam o comportamento (estado gravado, `vigentes`, `caidos_da_sessao`, `/proc/self/stat` falso), sem ler a fonte. Rodei, um por vez com a carga abaixo de 8 (5,34 na partida):
- `python3 -m unittest tests.test_agentes_namespace_morto tests.test_agentes_interrompidos tests.test_trava_agente_morto`: 106 testes, OK.
- `bin/forge-mutante tests/mutantes/v049-reserva-sessao-morta.json tests/mutantes/v049-reserva-sessao-morta-2.json`: M1 a M13 morreram.
- `bin/forge-mutante tests/mutantes/v0479-bp3-s3-registro.json` (M1 a M3) e `tests/mutantes/trava-agente-morto.json` (M1): morreram.
- `bin/forge-mutante --cobertura --base 37d3e976`: rc=0, toda guarda mudada com mutante declarado.

CI do head lido em `gh pr checks 1169`: todos os checks concluídos e verdes no `0282769a`, suíte 1/10 a 10/10 e instalação inclusos, fora `bateria (espera parecer)`, que espera os pareceres.

- ci: 0282769a874cea2678521940d5e3f098b49cc2d0 verde
