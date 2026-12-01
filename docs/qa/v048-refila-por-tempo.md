---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-refila-por-tempo
commit: c21c693f04d0873c6a5cf272c1524d388e3cbdc4
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 (E14.1163, PR 1112: o agente com brief selado que passa do prazo vai a `interrompidos` com `motivo: tempo`)

- ci: c21c693f04d0873c6a5cf272c1524d388e3cbdc4 verde

CI lido de `gh pr checks 1112` no head c21c693f: suíte 1 a 10 de 10, python 3.14, instalação, passos, pareceres, verificações longas, teto de pulados, catraca (conferência) e árvore já provada: todos `pass`. Só `bateria (espera parecer)` espera o parecer. Suíte inteira não rerrodada (G3).

## Critério → teste → resultado
Obrigação: M2-REFILA-POR-TEMPO (E14.1136); sem `CA-n` de UX (mudança interna do hook).
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| iniciado fora do prazo com brief vai a interrompidos, `motivo: tempo`, sem pid | test_agente_iniciado_fora_do_prazo_vai_para_interrompidos_com_motivo_tempo | prazo de 2 h | passou |
| sessão morta dentro do prazo segue `motivo: sessao` | test_sessao_morta_dentro_do_prazo_segue_com_motivo_sessao | n/a | passou |
| dentro do prazo e sessão viva fica | test_dentro_do_prazo_com_sessao_viva_fica_nos_agentes | logo dentro do limite | passou |
| sem brief, sem id ou id forjado não vira | test_sem_brief_ou_sem_id_de_agente_nao_vira | vazio, caractere de controle | passou |
| `desde` não finito não vira | test_desde_nao_finito_nao_vira | NaN | passou |
| notificação terminal não vira | test_agente_com_notificacao_terminal_nao_vira | agente que acabou | passou |
| erro num registro deixa só ele fora | test_erro_num_registro_deixa_so_ele_fora | falha parcial | passou |
| SubagentStop fecha o interrompido do mesmo id | test_fim_do_agente_fecha_o_interrompido_do_mesmo_id | id igual; outro id fica | passou |
| reserva sem id fora do prazo não vira (M3 do BP3-S3 realinhado) | test_reserva_fora_do_prazo_que_nunca_comecou_nao_vira_interrompido | reserva | passou |

Local: `python3 -m unittest tests.test_agentes_interrompidos tests.test_agentes_refila_por_tempo`: 47 testes, OK. Os 8 casos do módulo novo rodaram.

## Vermelho antes do verde
`bin/forge-testes --vermelho 223f4d83a7b23d77bb96b14d4b1d0ffefaeb9e3f --modulos test_agentes_refila_por_tempo` (saída 0; log `/root/.forge-contrib/wt/melhoria-v048-refila-por-tempo-vermelho.log`):
```
vermelho: base=223f4d83a7b2 head=c21c693f04d0 módulos=test_agentes_refila_por_tempo (restrito por --modulos)
revertidos à base: changelog.d/v048-refila-por-tempo.md, hooks/agentes.py
test_agente_com_notificacao_terminal_nao_vira · H=ok · B=erro · prova (API ausente)
test_agente_iniciado_fora_do_prazo_vai_para_interrompidos_com_motivo_tempo · H=ok · B=erro · prova (exceção)
test_dentro_do_prazo_com_sessao_viva_fica_nos_agentes · H=ok · B=ok · não prova (passa na base)
test_desde_nao_finito_nao_vira · H=ok · B=erro · prova (API ausente)
test_erro_num_registro_deixa_so_ele_fora · H=ok · B=erro · prova (API ausente)
test_fim_do_agente_fecha_o_interrompido_do_mesmo_id · H=ok · B=falha · prova (asserção)
test_sem_brief_ou_sem_id_de_agente_nao_vira · H=ok · B=ok · não prova (passa na base)
test_sessao_morta_dentro_do_prazo_segue_com_motivo_sessao · H=ok · B=erro · prova (exceção)
contagem: não prova (passa na base)=2; prova (API ausente)=3; prova (asserção)=1; prova (exceção)=2
```
Os dois que passam na base são guardas negativas (o que não deve virar); quem as prova são os mutantes M2, M4 e M1 abaixo, que morrem.

## Cobertura e mutantes
`bin/forge-mutante --cobertura --base 223f4d83a7b23d77bb96b14d4b1d0ffefaeb9e3f`: as linhas de guarda mudadas (agentes.py:679, 681, 683) têm mutante declarado (M1 a M5); M6 cobre o `except` e M7 o fechamento no `SubagentStop`.

`bin/forge-mutante tests/mutantes/v048-refila-por-tempo.json --processos 3` (saída 0; log `/root/.forge-contrib/wt/melhoria-v048-refila-por-tempo-mut1.log`):
```
forge-mutante: pedido=v048-refila-por-tempo rev=c21c693f04d0 spec=ad873f3d8cfd...
M1 a M7 · morreu (agentes.py:679, 681, 681, 683, 683, 685, 1637)
```
`bin/forge-mutante tests/mutantes/v0479-bp3-s3-registro.json --processos 3` (saída 0; M3 e M12 realinhados; uma chamada por pedido; log `/root/.forge-contrib/wt/melhoria-v048-refila-por-tempo-mut2.log`):
```
forge-mutante: pedido=v0479-bp3-s3-registro rev=c21c693f04d0 spec=e73d364468ac...
M1 a M15 · morreu (M3 em agentes.py:665, M12 em 1612; M15 morreu com (erro), controle verde)
```
Nenhum sobrevivente.

## Cenários e resultado real
- Só registro: nenhum teste novo libera ou recusa disparo; os existentes de `agentes.py` seguem verdes no CI.
- Sem interface: acessibilidade e E2E não se aplicam.
- `forge-check proximo v048 --etapa E14.1163` recusou a etapa de 4 dígitos (defeito conhecido, ordem do dono).
