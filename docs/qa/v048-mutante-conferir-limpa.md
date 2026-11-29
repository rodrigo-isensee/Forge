---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-mutante-conferir-limpa
commit: 988d7765c9007ed769784cafdae99dca726cde2e
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: v048 MUTANTE-CONFERIR-SPEC-DE-TESTE (E14.145)

- ci: 988d7765c9007ed769784cafdae99dca726cde2e verde (PR 985; `gh pr checks`: suíte python 3.12 partes 1 a 5, instalação, verificações longas, catraca e catraca (conferência) passaram; `bateria` e `bateria (pareceres)` esperam parecer)

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E14.129: `--conferir --todas` e `--conferir --base` recusam spec com arquivo `tests/test_*.py` (rc 2, mesma mensagem da execução) | `ConferirTodas.test_spec_que_aponta_para_arquivo_de_teste_sai_2_com_a_mensagem_da_execucao_em_todas_e_em_base` | arquivo de teste como alvo de mutação; ausência de `conferidas:` na saída | passou |
| Guarda `validar_caminho` (bin/forge-mutante:501) | mutante M1 | n/a | morreu |
| `--conferir` valida a spec antes do trecho (bin/forge-mutante:860) | mutante M2 | n/a | morreu |

## Cenários e resultado real
- Diff: só `tests/test_forge_mutante.py` (+16), a spec `tests/mutantes/v048-mutante-conferir-spec-de-teste.json` e o fragmento de changelog; `bin/forge-mutante` não muda. Duas linhas de guarda citadas, dois mutantes, sem lacuna.
- `python3 -m unittest tests.test_forge_mutante.ConferirTodas`: 6 testes, OK.
- `bin/forge-mutante tests/mutantes/v048-mutante-conferir-spec-de-teste.json`, rc 0: `M1 · morreu · bin/forge-mutante:501` e `M2 · morreu · bin/forge-mutante:860`.
- Vermelho antes do verde: `forge-testes --vermelho c6edfe25… --modulos test_forge_mutante` sai "nenhum teste prova a mudança" (o teste passa na base). Esperado: é teste de regressão de guarda já existente, sem mudança em `bin/`; a prova de que ele falha sem a guarda são os mutantes M1 e M2 mortos pela asserção nova. Não bloqueia.
- Teste sem skip; cobre os dois modos (`--todas`, `--base`) por subTest e a execução direta.
