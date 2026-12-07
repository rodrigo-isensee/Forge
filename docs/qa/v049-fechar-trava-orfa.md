---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-trava-orfa
commit: fda317a3bcbe33a31da960049cb1f0205613533a
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: FECHAR-TRAVA-ORFA-NO-FATAL (PR 1289, E1.780), volta 2 no head fda317a3 (E1.803)

Sem UX nem API. A obrigação é o cartão E1.780: TERM, INT ou HUP só ao pid do forge-fechar com o passo 1 ou o recomeço do 2b em curso solta a trava por PR (R-QA). A volta 1 (head 5187e992) reprovou pelo A1 (l5 de `test_fechar_sinal` estourando 90 s sob carga por causa do `wait` no `fim()`). Esta volta revalida só o delta 5187e992..fda317a3: `bin/forge-fechar` (o `wait` vira laço `kill -0` + `sleep 0.1`) e a spec de mutantes (o `de` do M6 acompanha). O A2 (HUP sem teste) foi às ideias e não volta.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| TERM ao pid, filho do 2b em comando em primeiro plano: a trava fica até o filho sair | `test_term_ao_pid_com_o_filho_do_2b_num_comando_em_primeiro_plano_espera_o_filho` | filho vivo ao soltar a trava | passa no head (19 de 19 do módulo); M6 morre |
| TERM no grupo de processos grava `fim: código 143` (A1) | `test_fechar_sinal.Teste.test_l5_term_no_grupo_de_processos_tambem_grava_fim_codigo_143` | grupo inteiro recebe o sinal, sob carga | 24 de 24 OK simultâneas |

## CI
- ci: fda317a3bcbe33a31da960049cb1f0205613533a verde
- leitura: `gh pr checks 1289`: bateria em passos, pareceres, verificações longas, python 3.14, suíte 1/10 a 10/10, teto de pulados e catraca verdes; só `bateria (espera parecer)` pendente, que espera este parecer; run 47836899672, headSha conferido

## Provas da volta 2
- A1 fechado: 24 execuções simultâneas do l5 de grupo (`FORGE_SUITE_PROCS=1`, 4 CPUs): 24 OK, 0 `TimeoutExpired` (no head anterior, 5 de 24 estouravam).
- S1: `python3 -m unittest tests.test_fechar_trava_pr`: `Ran 19 tests ... OK`.
- Mutantes (`bin/forge-mutante tests/mutantes/v049-fechar-trava-orfa.json --base 5187e992`):
```
base=5187e99287d9aa5cdebb0f78d1feebcb27115a89 mb=5187e99287d9aa5cdebb0f78d1feebcb27115a89 rev=fda317a3bcbe33a31da960049cb1f0205613533a
M1 · morreu · bin/forge-fechar:625
M2 · morreu · bin/forge-fechar:627
M3 · morreu · bin/forge-fechar:628
M4 · morreu · bin/forge-fechar:2374
M5 · morreu · bin/forge-fechar:1435
M6 · morreu · bin/forge-fechar:582
```
A linha de guarda mudada no delta tem o M6.

## Veredito
Aprovado no head fda317a3: o A1 está fechado, o teste da S1 segue verde e o M6 morre; CI do head verde fora o check que espera o parecer.
