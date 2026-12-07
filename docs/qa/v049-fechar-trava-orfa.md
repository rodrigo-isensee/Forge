---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-trava-orfa
commit: 5187e99287d9aa5cdebb0f78d1feebcb27115a89
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: FECHAR-TRAVA-ORFA-NO-FATAL (PR 1289, E1.780), volta 1 no head 5187e992

Sem UX nem API. A obrigação é o cartão E1.780: TERM, INT ou HUP só ao pid do forge-fechar com o passo 1 ou o recomeço do 2b em curso solta a trava por PR (R-QA). O parecer anterior (05982d0a, head a9b99433) estava aprovado; esta volta revalida só o delta a9b99433..5187e992 (`bin/forge-fechar`, spec de mutantes, `tests/test_fechar_trava_pr.py`).

## Achados
- A1 (bloqueante) bin/forge-fechar:581 · o `wait "$dorme_pid"` novo no `fim()` faz `test_fechar_sinal` (l5, TERM no grupo, 143) estourar 90 s sob carga: 5 de 24 no head, 0 de 24 na base; `bateria` vermelha no CI. Bug: docs/qa/bugs/v049-fechar-wait-no-fim-trava-sob-carga.md
- A2 (recomendado) tests/test_fechar_trava_pr.py:141 · HUP sem teste próprio (herdado do parecer anterior; cartão depois do merge).

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| TERM ao pid, filho do 2b em comando em primeiro plano: a trava fica até o filho sair | `test_term_ao_pid_com_o_filho_do_2b_num_comando_em_primeiro_plano_espera_o_filho` | filho vivo ao soltar a trava | passou no head; cai na base; M6 morre |
| TERM/INT passo 1 e recomeço do 2b (parecer anterior) | `test_term_e_int_...` e `test_term_ao_pid_com_o_recomeco_...` | sinal só ao pid | passam no head |
| TERM no grupo de processos grava `fim: código 143` | `test_fechar_sinal...test_l5_term_no_grupo_de_processos_...` | grupo inteiro recebe o sinal | passa isolado, estoura sob carga no head (A1) |

## CI
- ci: 5187e99287d9aa5cdebb0f78d1feebcb27115a89 vermelho: `bateria` e `suíte (python 3.12, parte 1/10)` falharam; log: `test_fechar_sinal.Teste.test_l5_term_no_grupo_de_processos_tambem_grava_fim_codigo_143: subprocess.TimeoutExpired ... after 90 seconds` (run 47832216779). Os demais checks passaram.

## Vermelho antes do verde (`bin/forge-testes --vermelho a9b99433 --modulos test_fechar_trava_pr`, rc=0)
```
vermelho: 1 módulos em duas cópias, em série; prazo de 600 s por módulo e cópia (teto 1200 s)
tests.test_fechar_trava_pr.TravaPorPr.test_term_ao_pid_com_o_filho_do_2b_num_comando_em_primeiro_plano_espera_o_filho · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=18; prova (asserção)=1
```
Nenhum teste cai no head.

## Mutantes (`bin/forge-mutante tests/mutantes/v049-fechar-trava-orfa.json --base a9b99433`)
```
base=a9b9943327128090d1f3d0a6e3982a0bf214fb58 mb=a9b9943327128090d1f3d0a6e3982a0bf214fb58 rev=5187e99287d9aa5cdebb0f78d1feebcb27115a89
M1 · morreu · bin/forge-fechar:624
M2 · morreu · bin/forge-fechar:626
M3 · morreu · bin/forge-fechar:627
M4 · morreu · bin/forge-fechar:2373
M5 · morreu · bin/forge-fechar:1434
M6 · morreu · bin/forge-fechar:581
```
A linha de guarda mudada no delta (581) tem o M6.

## Regressão sob carga (A1)
Teste l5 de grupo, 24 execuções simultâneas, `FORGE_SUITE_PROCS=1`: head 5187e992 = 19 OK e 5 `TimeoutExpired`; base a9b99433 = 24 OK. Isolado e em série (6 rodadas do módulo `test_fechar_sinal`), passa no head: o defeito aparece com a máquina ocupada, como no runner do CI.

## Veredito
Reprovado no head 5187e992: a correção E1.780 prova (vermelho e M6), mas o `wait` novo quebra o corte por TERM no grupo sob carga e a `bateria` do CI está vermelha. Volta ao autor; sem rerun do CI, que não é falha de infraestrutura.
