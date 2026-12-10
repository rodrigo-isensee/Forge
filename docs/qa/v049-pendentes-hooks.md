---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-pendentes-hooks
commit: 5d1432fec47186acc8258054ffc8dfa3aa7985bf
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: v049-pendentes-hooks

- ci: 5d1432fec47186acc8258054ffc8dfa3aa7985bf verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.1074: 7 mutantes (M103-M105, M106, M4, M3, A5) com o `de` em uma ocorrência | `bin/forge-mutante <spec> --ids <id>`, um por spec | `de` ambíguo (mais de uma ocorrência) | os 7 morreram |
| 7 linhas fora de `tests/fixtures/mutantes-pendentes.txt` | `tests.test_suite_partes` (62) e `tests.test_forge_mutante` (212), FORGE_SUITE_PROCS=1 | lista de pendentes lida pelo corte | passaram |
| hooks do dono sem diff | `git diff a26f36fb...HEAD -- hooks bin` vazio | n/a | confirmado |

## Cenários e resultado real
- Delta: 5 specs em `tests/mutantes/` e a fixture; nenhum arquivo de `hooks/` mudou, então os mutantes não alteram guarda.
- M103, M104, M105: morreu · hooks/parecer.py:107. M106: morreu · hooks/parecer.py:107. M4: morreu · hooks/pesado.py:449. M3: morreu · hooks/conformidade.py:2508. A5: morreu · hooks/conformidade.py:3311 (`--ids`, `--prazo 600 --processos 1`, rev=d78a221c993a, código idêntico ao do commit revisado).
- `--conferir --todas` sai rc 1 na base (6 linhas de s8-verde-protegido, ids repetidos com est-m4-parte1/3, mesmo pedido versao-037) e no head (5), por specs de outros cartões; não vem do delta. `--conferir --base` no head repete as mesmas 5 linhas.
- Vermelho antes do verde: não se aplica, não há teste novo; o que muda são specs, provadas pela morte dos mutantes.
- CI do commit revisado verde fora dos três checks que esperam o parecer (bateria (pareceres), bateria, catraca), lido pela API de check-runs do sha 5d1432fe.
