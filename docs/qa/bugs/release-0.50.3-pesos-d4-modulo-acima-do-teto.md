# Bug: pesos-d4.json da marca da 0.50.3 põe test_conferencia_dois_pedidos acima de 25% do teto

- **Severidade:** média (bloqueia o merge do PR 1605: `bateria` e `suíte (python 3.12, parte 5/10)` vermelhas; contorno simples: regravar os pesos ou dividir o módulo)
- **Responsável sugerido:** tech-lead (dono da marca) com o devops-engineer (pesos do CI)
- **Ambiente:** PR 1605, head fdcf3b71645bc9ca03dbbccb9eb256709b4c846c, run 50532026182, job 155920632463

## Passos
1. A marca regerou `tests/pesos-d4.json` (`scripts/pesos-do-ci.py`, 20 execuções da develop).
2. O CI do PR roda `test_pesos_teto.PesosDoD4.test_nenhum_modulo_passa_de_25_por_cento_do_teto_do_job`.

## Esperado
Nenhum módulo acima de 225 s (25% do teto de 900 s); na develop o peso era 219.9.

## Obtido
`test_conferencia_dois_pedidos pesa 255.7 s, acima de 225 s ... divida o módulo ... e regrave os pesos com FORGE_SUITE_MEDIR=1` (FAILED failures=1, guarda=1).

## Evidência
`git show origin/develop:tests/pesos-d4.json` linha 86 = 219.9; `tests/pesos-d4.json` do head, linha 86 = 255.7. O módulo tem 109 testes.
