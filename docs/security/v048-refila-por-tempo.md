---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-refila-por-tempo
commit: c21c693f04d0873c6a5cf272c1524d388e3cbdc4
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048, agente que passa do prazo vai a `interrompidos` com motivo `tempo` (E14.1164, 1ª rodada)

PR 1112, base develop 223f4d83, head revisado c21c693f. Diff contra a develop: `hooks/agentes.py` (+29/-3), `tests/test_agentes_refila_por_tempo.py` (novo), `tests/test_agentes_interrompidos.py` (um teste renomeado e restrito à reserva sem id), dois arquivos de mutante e o fragmento de changelog.

- ci: c21c693f04d0873c6a5cf272c1524d388e3cbdc4 verde

## Gatilhos
Gatilhos: hook de controle (`hooks/agentes.py`, teto de agentes R-TETO, eventos `PreToolUse`, `SubagentStart`, `SubagentStop`).

## O que foi conferido
- Disparo além do teto: o teto continua contando só `agentes` (`hooks/agentes.py:1484`) e o uso da máquina, `len(agentes)` (`hooks/agentes.py:1643`). `caidos_por_tempo` (`hooks/agentes.py:672-687`) só lê o `agentes` gravado e acrescenta a `interrompidos`; não tira nem põe registro em `agentes`, que segue saindo de `vigentes` como antes. `interrompidos` não entra em nenhuma conta de vaga. Sonda local: 80 registros vencidos com brief viram 64 itens em `interrompidos` (o corte `INTERROMPIDOS_MAX`) e 0 em `agentes`: a lista não trava o teto e não cresce sem limite; o item vence pelo `caiu_em` no prazo (`interrompidos_vigentes`).
- Motivo forjado: `motivo` é literal do código (`"tempo"` em `hooks/agentes.py:684`, `"sessao"` no padrão); o item só leva campos de forma conhecida (`interrompido`), id na forma `a` + 16 hex, `desde` finito (`caiu_em_finito`, sem estouro do inteiro enorme). Quem grava `agentes.json` à mão já está dentro da fronteira de confiança (mesmo caso do BP3-S3). Testes `test_sem_brief_ou_sem_id_de_agente_nao_vira` (id com quebra de linha) e `test_desde_nao_finito_nao_vira`.
- Fim de outro agente: o `SubagentStop` fecha só o item do `agent_id` do próprio evento (`hooks/agentes.py:1637`), dado pelo cliente e não pelo agente; o `Stop` do `--limpar` vem sem `agent_id` e não fecha nada. Sonda local: o `SubagentStop` de outro id deixa o item do primeiro. Teste `test_fim_do_agente_fecha_o_interrompido_do_mesmo_id`.
- Corrida entre o prazo e o `SubagentStop`: tudo corre sob a mesma trava (`hooks/agentes.py:1601`), e na mesma chamada os caídos são calculados antes do fechamento. Sonda local: registro vencido e o `SubagentStop` do mesmo id no mesmo evento terminam com `agentes` e `interrompidos` vazios. Dois eventos seguidos não duplicam o item (o vencido sai de `agentes` na primeira gravação); o evento recusado antes de gravar recalcula na próxima vez, sem perda nem duplicação.
- Falha: exceção num registro (inclusive a leitura do transcript que estoura o prazo em `Liberacao.status`) deixa só ele fora de `interrompidos`; o registro sai de `agentes` como sempre. É só registro: nenhum disparo é liberado ou recusado por esse caminho. Teste `test_erro_num_registro_deixa_so_ele_fora`.
- Custo de tempo: o `Liberacao.status` agora roda também nos vencidos com id e brief, sobre o transcript lido uma vez (prazo de 2 s) e o meta de até 64 KB por registro; o vencido sai na primeira gravação, então o custo não se repete.
- Teste novo rodado localmente: `python3 -m unittest tests.test_agentes_refila_por_tempo tests.test_agentes_interrompidos`, 47 testes OK. Suíte inteira pelo CI do PR (linha acima).
- Segredos: diff sem credencial nem token.

## Achados

## Sondas

## Detalhe dos achados
Sem achado nesta rodada. Nota para o item seguinte (a leitura pela fila, fora deste diff): o `Liberacao.status` só prova o fim pela notificação da mesma sessão; o agente de outra sessão que acabou sem `SubagentStop` vira `tempo`. Quando a fila relançar a partir desse registro, o relançamento passa pelo teto e pelo selo de sempre, mas convém a fila conferir a entrega antes de recolocar o item.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: git, `gh pr checks`, execução local dos testes e sondas em processo (apagadas). O varredor de segredos dedicado e o SAST não estão no PATH (lacuna registrada).
