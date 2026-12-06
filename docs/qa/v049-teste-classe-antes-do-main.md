---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-teste-classe-antes-do-main
commit: 3f0415709d988092941bfef1ee363328b8421672
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-06
---
# QA: v049 (E1.726 e E1.759, PR 1282, TESTE-CLASSE-DEPOIS-DO-MAIN)

- ci: 3f0415709d988092941bfef1ee363328b8421672 verde

Revalidação (volta 1, E1.759) no head `3f041570`. CI lido nos check-runs do head: todos `success` (suíte 10/10, instalação, catraca, catraca (conferência), teto de pulados, verificações longas); fica só `bateria (espera parecer)`, que espera este parecer. Delta desde `5a69dc0b`: `tests/apoio_sandbox.py` (`identificador`), `tests/test_apoio_sandbox.py` (teste novo) e `tests/mutantes/v049-teste-classe-antes-do-main.json`.

A1 da 1ª rodada resolvido: `exigir` usa `identificador(teste)`, que troca `__main__.` pelo nome do arquivo só quando ele está em `tests/`; fora de `tests/` ou sem `__file__` (`-c`) continua reprovando.

- Rodada direta: `FORGE_SUITE_PROCS=1 python3 -I tests/test_atualizar.py` -> `Ran 111 tests in 68.789s`, `OK (skipped=3)` (antes: FAILED failures=3); os 3 pulam com motivo e contagem em stderr.
- Mutantes: `bin/forge-mutante tests/mutantes/v049-teste-classe-antes-do-main.json` (rev=3f0415709d98): `M1 · morreu · tests/apoio_sandbox.py:116`, `M2 · morreu · tests/apoio_sandbox.py:116`; nenhum sobrevivente. A condição mudada em `identificador` tem os 2 mutantes.
- Não rerrodado: a rodada direta de `test_hooks.py` (sem veredito na 1ª rodada, estourou 550 s); a mudança é comum aos 8 arquivos e a suíte pelo CI está verde.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Nenhum def/class de topo depois do main | test_nenhum_arquivo_de_teste_define_algo_depois_do_main | mínimo de 100 arquivos | passou (CI); vermelho na base (1ª rodada) |
| Detector acha classe e função depois do main | test_classe_e_funcao_depois_do_main_sao_achadas | main no meio | passou (CI) |
| Main no fim ou ausente não acusa | test_main_no_fim_ou_ausente_nao_acusa | main ausente, main no fim | passou (CI) |
| Rodada direta roda as classes que ficavam depois do main | test_rodado_direto_de_tests_vale_pelo_nome_do_arquivo_e_de_fora_reprova e rodada direta de test_atualizar | arquivo dentro de tests/, fora de tests/, sem `__file__` | passou; M1 e M2 morrem |
