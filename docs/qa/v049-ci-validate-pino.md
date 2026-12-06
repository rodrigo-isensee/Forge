---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-ci-validate-pino
commit: b6b0d86ee64dd08bf0c57e7a958867163a6b5a70
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049-ci-validate-pino (E1.661, PR 1253, revalidação da volta 1)

- ci: b6b0d86ee64dd08bf0c57e7a958867163a6b5a70 verde via 829ebe436123a183c128aa9afd2c3116bd9cec35 (o run do Revisar-sha foi cancelado pelo envio do parecer de devops; o diff b6b0d86e..829ebe43 é só docs/devops/v049-ci-validate-pino.md; no 829ebe43 todos os check-runs concluídos e verdes, fora os `skipped` de push na develop)

Escopo: delta do domínio do QA desde c4dea821 (`forge-check parecer delta`): `.github/workflows/ci.yml`, `tests/mutantes/v049-ci-validate-pino.json`, `tests/test_ci_validate_pino.py`; o resto até 2dd5d235 é só parecer de review. Mutantes rodam no CI (ordem do brief); aqui, só leitura e o módulo afetado: `python3 -m unittest tests.test_ci_validate_pino` → 12 OK.

## Fechamento dos achados anteriores
| Achado | Situação | Evidência |
|---|---|---|
| A1 (M1 sobrevivia, ci.yml:598) | fechado | `test_dois_blocos_de_um_aviso_reprovam`: dois blocos "Found 1 warning:" com o aviso de bin/ no primeiro; só o contador (:598) reprova; M1 aponta para ele |
| A2 (ci.yml:600 sem caso isolado) | fechado | `test_aviso_de_bin_com_erro_real_reprova` (aviso de bin/, "✘ Found 1 error:", última linha do --strict): só a cláusula dos erros reprova; mutante M5 para a linha |
| A3 (rc diferente de 1 aceito) | fechado | `[ "$rc" = 1 ]` no passo; `test_aviso_de_bin_com_processo_caido_reprova_com_o_rc_original` (rc 2 sai 2); mutante M6 |

Cada guarda do passo tem agora um mutante (M1 contador, M2 posição do aviso de bin/, M3 última linha, M5 erros, M6 rc 1, M7 rc 0, M8 saída com o rc original, M4 pino) e cada um aponta teste que reprova pela guarda alterada, conferido por leitura da saída de cada caso contra a cláusula. A cláusula nova de posição (`-A2 ... sed -n 3p`) tem `test_aviso_de_bin_longe_do_cabecalho_reprova`. O ambiente do `rodar_passo` ficou isolado (env mínimo), sem defeito novo. O rótulo afrouxa-regra do `.github/` é do dono e não reprova.

## Defeito novo no delta
Nenhum: rc 0 e rc 1 sem o aviso seguem como antes; a cláusula de posição falha de forma segura (reprova) se o formato mudar.

## Parecer
Aprovado. A1 a A3 fecharam; a prova de mutação (M1 a M8) roda no check `bateria (verificações longas)` do CI e fica como evidência do PR, sem rerrodar aqui.
