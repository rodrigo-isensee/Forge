---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-recibo-hook-turno
commit: 96e22ae20ed719c8c1d27c7187a939e4f2c89f94
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 recibo do hook, turno sem abertura do dono (PR 1219, E1.522)

- ci: 96e22ae20ed719c8c1d27c7187a939e4f2c89f94 verde
Revalidação (E1.664) sobre o delta 6db7d7bd..96e22ae2: o run CI 47586863378 do 96e22ae2 concluiu `success` (suíte 10/10, instalação, catraca, teto de pulados); o head do PR avançou para 74ce6f44 só com docs/reviews/ e o run dele ainda corre. Antes, em 6db7d7bd (1ª rodada), li `gh pr checks 1219`: tudo `pass` (suíte 10/10, instalação, catraca, teto de pulados); só `bateria (espera parecer)` pendente, à espera deste parecer.

## Achados
- A2 (recomendado) hooks/recibo.py:28 · `MARCA` continua sem uso depois que o trecho do dono removeu o teste das marcas `is*`; remover a constante morta na próxima mexida.

## Critério → teste → resultado
O pedido não traz `CA-n` para esta etapa; as obrigações são as do brief (R1 a R4 e as guardas G1 a G7).
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| R1 aviso com `isMeta` abre turno e vale o recibo do turno | `test_r1_aviso_com_marca_ismeta_abre_turno_e_o_recibo_do_turno_vale` | marca `is*` no registro que abre o turno | passou; cai na base |
| R2 inglês de turno anterior não volta | `test_r2_ingles_de_outro_turno_com_aviso_ismeta_nao_volta` | limite entre turnos | passou; cai na base |
| R3 sem fala do dono, mensagem de outra sessão abre turno | `test_r3_sem_fala_do_dono_a_mensagem_de_outra_sessao_abre_turno` | transcrito sem abertura do dono | passou; cai na base |
| R4 aviso na fila (`attachment`) abre turno | `test_r4_aviso_na_fila_abre_turno` | registro que nem é `user` | passou; cai na base |
| G1 agente sem recibo depois do aviso volta | `test_g1_...` | turno aberto sem recibo | passou |
| G2 texto e agente na mesma mensagem não fecham | `test_g2_...` | mensagem com `tool_use` | passou |
| G3 registro injetado não dá recibo ao agente | `test_g3_...` | recibo só do turno corrente | passou |
| G4 inglês no turno aberto pelo aviso volta | `test_g4_...` | idioma no turno novo | passou |
| G5 resultado de ferramenta não fecha | `test_g5_...` | `tool_result` | passou |
| G6 registro sem texto do assistente não fecha | `test_g6_...` | só `thinking` | passou |
| G7 `user` com texto não fecha a fala | `test_g7_...` | tipo do registro que fecha | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho 181afe19 --modulos test_hook_recibo` (FORGE_SUITE_PROCS=1):
```
vermelho: base=181afe19ccf3 head=6db7d7bde4e8 módulos=test_hook_recibo (restrito por --modulos)
revertidos à base: changelog.d/v049-recibo-hook-turno.md, hooks/recibo.py
... test_r1_... · H=ok · B=falha · prova (asserção)
... test_r2_... · H=ok · B=falha · prova (asserção)
... test_r3_... · H=ok · B=falha · prova (asserção)
... test_r4_... · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=46; prova (asserção)=4
```
Os 4 testes de regra (R1 a R4) caem na base e passam no head; nenhum teste cai no head. G1 a G7 passam também na base: são guardas contra o `fecha_fala` frouxo, não provas de regra nova, e a spec de mutante os liga ao mutante que cada um mata.
Suíte do módulo no head: `python3 -m unittest tests.test_hook_recibo`: 50 testes, OK.

## Mutação
Pelo brief, nenhum mutante rodou nesta máquina (mutação grande fica no CI). Conferi à mão, sem executar:
- `bin/forge-mutante --cobertura --base 181afe19`: `hooks/recibo.py:57` coberta (M25, M26, M27 da v048 e M1 a M4 da v049) e `:92` coberta (M28); as duas condições removidas (base :58 e :60) saem `isenta`, com motivo.
- O trecho `de` dos 8 mutantes M1 a M4 e M25 a M28 aparece exatamente uma vez em `hooks/recibo.py` do head, então nenhum falha por trecho ausente.
- Cada linha de guarda mudada no diff tem mutante; o teste declarado de cada um exercita a condição trocada (conferido por leitura: G7 cai com M25; o teste do nota-no-meio com M26; R3 com M27; S2 com M28).
- Nada executado, então nenhuma saída de `forge-mutante` é colada.

## Escopo e bordas
- Diff: `hooks/recibo.py` (abre_turno virou fecha_fala), `tests/test_hook_recibo.py`, duas specs de mutantes e o fragmento do changelog; nada fora do pedido.
- Bordas testadas por leitura e execução: transcrito vazio (`registros[:-1]` e `default=0`), última linha assistente, texto partido em registros (assistente seguinte não fecha), mensagem com texto e `tool_use`, `thinking`, resultado de ferramenta; só A1 aparece como lacuna.
- Sem interface nem acessibilidade neste pedido.

## Revalidação do delta (E1.664): 6db7d7bd..96e22ae2
Delta pelo `forge-check parecer delta`: `hooks/recibo.py` (`de_conversa`; a fronteira do turno passa a olhar o próximo registro da conversa), `tests/test_hook_recibo.py` (S1 a S3), as specs M5 a M7 (v049) e M28 (v048) e o fragmento do changelog. Nada fora do pedido.
- **A1 fechado.** `attachment` que não é `queued_command`, `system` e `queue-operation` ficam fora de `de_conversa` e não fecham a fala; o aviso na fila e o `user` continuam fechando. As sondas S1 a S3 da segurança viraram teste.
- **Vermelho antes do verde** (`FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho 6db7d7bd --modulos test_hook_recibo`): `contagem: não prova (passa na base)=50; prova (asserção)=3`; os 3 que provam são `test_s1_seg_queue_operation_...`, `test_s2_seg_system_entre_o_recibo_e_o_agente_...` e `test_s3_seg_system_entre_o_texto_e_o_contador_...` (H=ok, B=falha). Nenhum teste cai no head. Módulo no head: `python3 -m unittest tests.test_hook_recibo`: 53 testes, OK.
- **Mutantes M5 a M7 e M28** (conferidos por leitura e `--cobertura`, sem executar; mutação roda no CI, pelo brief): `bin/forge-mutante --cobertura --base 6db7d7bd` lista `hooks/recibo.py:58` coberta (M5, M6), `:100` (M7) e `:101` (M28). O trecho `de` de todos os mutantes das duas specs aparece exatamente uma vez no `hooks/recibo.py` do head. M5 (`user` fora da conversa) cai em `test_turno_aberto_pelo_aviso_e_medido`, que depende de o aviso `user` fechar a fala; M6 em `test_r4_aviso_na_fila_abre_turno`; M7 (`if True`, tudo é conversa) nas S1 a S3, que dependem de `queue-operation`/`system` não fecharem; M28 em S2 de inglês, com o `de` alinhado ao código novo.
- **Isenta tirada de `v048-recibo-contador-hook-4.json`:** o trecho `any(MARCA.match(...))` tem 0 ocorrências no código do head, então a isenta era resíduo e não esconde mutante vivo. Sobra uma isenta (`isinstance(mensagem.get("content"), str)`), que já estava na spec da base.
- Defeito novo no delta: nenhum. O rótulo `afrouxa-regra` do `hooks/` é do dono e não reprova. Nenhuma saída de `forge-mutante` é colada: nada rodou local.
