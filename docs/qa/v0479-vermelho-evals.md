---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v0479-vermelho-evals
commit: 7fd41020633bfa995c38bfa969f8c1dce5993d3c
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: v048 E14.16 (VERMELHO-TESTS-EVALS), delta da volta 1 (05ee6676..7fd41020)

- ci: 7fd41020633bfa995c38bfa969f8c1dce5993d3c verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 da volta 0: specs de mutantes conferem com a fonte | `test_forge_mutante.ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes` (módulo inteiro, 159 testes, OK local) e CI parte 1-5 verdes | linha de guarda movida (bin/forge-testes:1287) | passou |
| M1 e M2 de `forge-testes-modulos-nome` realinhados sem retirar mutante | `bin/forge-mutante tests/mutantes/forge-testes-modulos-nome.json` | um corte só do prefixo `tests.` | passou, M1-M3 mortos |
| Spec `vermelho-tests-evals` segue viva no head | `bin/forge-mutante tests/mutantes/vermelho-tests-evals.json` | módulo de pacote no `--vermelho` | passou, M1-M11 mortos |

## Cenários e resultado real
- Delta 05ee6676..7fd41020 fora de docs: só `tests/mutantes/forge-testes-modulos-nome.json` (4+/4-); só `de`/`para` de M1 e M2 mudam, para a linha nova `nome_do_modulo(m) or m.removeprefix("tests.")`; os três mutantes e seus `testes` ficam.
- `forge-testes-modulos-nome` rev=7fd41020633b: M1 morreu :1287; M2 morreu :1287; M3 morreu :1288.
- `vermelho-tests-evals` rev=7fd41020633b: M1 morreu :144; M2 :144; M3 :1287; M4 :942; M5 :142; M6 :940; M7 :872; M8 :903; M9 :900; M10 :940; M11 :942. Sem sobrevivente.
- CI do head: todos concluídos e verdes (bateria passos, bateria python 3.14, verificações longas, suíte 3.12 partes 1 a 5, instalação, catraca (conferência)); `bateria (pareceres)` falha por esperar parecer, fora do escopo (G3).
- Sem teste novo no delta, logo sem vermelho-antes-do-verde novo; a prova é a rodada de mutantes acima.
