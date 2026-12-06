---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-teste-classe-antes-do-main
commit: 5a69dc0b546df58498fceb15703f564ca66b386e
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-06
---
# QA: v049 (E1.726, PR 1282, TESTE-CLASSE-DEPOIS-DO-MAIN)

- ci: 5a69dc0b546df58498fceb15703f564ca66b386e verde

CI lido nos check-runs do `5a69dc0b`: todos `success` (suíte 10/10, instalação, catraca, catraca (conferência), teto de pulados); fica só `bateria (espera parecer)`, que espera este parecer. Depois do `5a69dc0b` entraram só `docs/reviews/` e `docs/security/` (head 2fa6680b).

## Achados
- A1 (bloqueante) tests/apoio_sandbox.py:114 · rodado direto, `python3 tests/test_atualizar.py` dá FAILED (failures=3): `exigir` monta o ident `__main__.<classe>`, que não está em PODEM_PULAR, e reprova antes da sondagem; via `-m unittest` os 3 pulam. O objetivo do PR (rodada direta) não fecha.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Nenhum def/class de topo depois do main | test_nenhum_arquivo_de_teste_define_algo_depois_do_main | mínimo de 100 arquivos | passou no head; vermelho na base |
| Detector acha classe e função depois do main | test_classe_e_funcao_depois_do_main_sao_achadas | main no meio | passou |
| Main no fim ou ausente não acusa | test_main_no_fim_ou_ausente_nao_acusa | main ausente, main no fim | passou |
| Rodada direta dos 8 arquivos roda as classes que ficavam depois do main | rodada direta | n/a | reprovado em test_atualizar (A1); hooks sem veredito |

## Cenários e resultado real
- Vermelho: `bin/forge-testes --vermelho 3f1c3735 --modulos test_main_por_ultimo` saiu "não prova (passa na base)" nos 3 testes, porque a ferramenta mantém os 8 arquivos corrigidos no HEAD. Refeito à mão: árvore `tests/` de 3f1c3735 com só o teste novo; `python3 -I tests/test_main_por_ultimo.py` dá FAILED (failures=1) (acusa test_atualizar.py: CtrlCNaTroca, ...). No head: Ran 3 tests, OK.
- Rodada direta (`python3 -I tests/<arquivo>.py`, FORGE_SUITE_PROCS=1), testes executados (estimativa por AST das classes antes do main na base → executados no head):
  - atualizar: 75 → 111, FAILED (failures=3), os 3 de A1
  - catraca: 439 → 521, OK
  - clareza: 7 → 9, OK
  - forge: 345 → 679, OK
  - modelos_projeto: 19 → 25, OK
  - novo_projeto: 42 → 47, OK
  - sempre_atual: 70 → 148, OK
  - hooks: 276 → sem veredito (estourou 550 s); vale como não rodado.
- Mutação e mutantes declarados: não se aplicam (sem lógica de guarda em `bin/`, `hooks/`, `.githooks/` no diff).
- Os 8 arquivos só movem o bloco (conferido pelo review); o teste novo cobre o detector.
