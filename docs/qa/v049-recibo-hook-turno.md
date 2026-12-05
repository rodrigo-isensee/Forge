---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-recibo-hook-turno
commit: 6db7d7bde4e8f9d3ff24e57bb97f8754cc22dcff
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 recibo do hook, turno sem abertura do dono (PR 1219, E1.522)

- ci: 6db7d7bde4e8f9d3ff24e57bb97f8754cc22dcff verde
O PR 1219 está em rascunho; li `gh pr checks 1219` no head 6db7d7bd: tudo `pass` (suíte 10/10, instalação, catraca, teto de pulados); só `bateria (espera parecer)` pendente, à espera deste parecer.

## Achados
- A1 (recomendado) hooks/recibo.py:55 · fecha_fala fecha o turno com qualquer registro seguinte que não seja assistente nem resultado, inclusive `attachment` ou `system` no meio do turno (reproduzido: devolve True). Falha para o lado seguro (devolve a rodada); vira cartão se aparecer no uso real.
- A2 (recomendado) hooks/recibo.py:28 · `MARCA` ficou sem uso depois que o trecho do dono removeu o teste das marcas `is*`; remover a constante morta na próxima mexida.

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
