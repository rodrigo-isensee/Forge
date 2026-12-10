---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-teste-temp-passo-2
commit: cf92ca1bc7c30fccfc3bc88291da19d03b3c17f6
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-09
---
# QA: v049 TESTE-TEMPORARIOS-NA-RAIZ-DA-COPIA, passo 2 (E1.1112, PR 1351)

- ci: cf92ca1bc7c30fccfc3bc88291da19d03b3c17f6 verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| TMPDIR na cópia: o desvio aponta `tempfile.tempdir` e o TMPDIR dos filhos para a base fora dela | `DesvioNaCarga` A1, A2, A4 (caem na base 684ba709) | TMPDIR igual à raiz ou dentro dela | passou |
| TMPDIR fora da cópia: nada muda, devolve None | `DesvioNaCarga` A3 (passa na base, não é regressão) | TMPDIR fora da cópia (caso do CI) | passou |
| Corte em `modelo_git.py` (condição, base, atribuições) | mutantes M1 a M6 | uma troca por linha de guarda mudada | 6 de 6 mortos |
| Ajuste do M7 do PR 1349 não enfraquece | leitura do diff do teste | n/a | passou |

## Cenários e resultado real
- `tests.test_teste_temp_fora_da_copia`: 13 OK; `git status` limpo (rodada anterior, mesmo código).
- Controles (hooks, catraca) no CI: `desviar_temporarios_da_copia()` devolve None quando o TMPDIR não está na cópia (o caso do CI) e não toca `tempfile.tempdir` nem o TMPDIR dos filhos; nenhuma regra afrouxa. O desvio só age no sandbox, onde o TMPDIR cai na cópia.
- CI de cf92ca1b: `gh pr checks 1351` com tudo verde (run 48226118933), fora `bateria (espera parecer)`, que aguarda este parecer.

Mutantes (`bin/forge-mutante tests/mutantes/v049-teste-temp-passo-2.json`, saída 0):

```
M1 · morreu · tests/modelo_git.py:43
M2 · morreu · tests/modelo_git.py:43
M3 · morreu · tests/modelo_git.py:42
M4 · morreu · tests/modelo_git.py:46
M5 · morreu · tests/modelo_git.py:47
M6 · morreu · tests/modelo_git.py:50
```
