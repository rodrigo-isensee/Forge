---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-ambiente-caminhos-do-isolamento
commit: a820234934a82038f06c94162cda3800dc47f188
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: v048-ambiente-caminhos-do-isolamento, volta 2 (E14.1427)

Delta de 70fd6881 para a8202349: só `tests/test_preparar_estacao.py` (+9 linhas, o teste `test_destino_existente_fora_do_home_nao_e_apertado`); `scripts/` sem mudança. O A1 da volta 1 (guarda `dentro_do_home` do go-rwx, hoje na linha 501, sem mutante) está atendido: com a guarda trocada por `if true; then`, esse teste e só ele falha (26 testes, 1 falha). Nada ficou menos protegido: o script é o mesmo e o teste só soma proteção.

Sem a linha `ci:`: o GitHub Actions está em queda parcial e `gh pr checks 1140` não reporta nenhum check no head a8202349.

- suíte: a820234934a82038f06c94162cda3800dc47f188 rc=0 módulos=test_preparar_estacao

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 (volta 1): guarda do go-rwx só no home | `test_destino_existente_fora_do_home_nao_e_apertado` | destino 0755 fora do home segue 0755 | passou; cai sob o mutante `if true` |

## Provas
- `python3 -m unittest tests.test_preparar_estacao`: 26 testes OK.
- Mutante à mão numa cópia descartável, `scripts/preparar-estacao.sh:501`, a condição `dentro_do_home` do alvo trocada por `if true; then`: `FAIL: test_destino_existente_fora_do_home_nao_e_apertado`, `FAILED (failures=1)`. Morreu.
- Vermelho do teste novo: teste de regra já implementada (a guarda existe na base); a falha sem a guarda é a do mutante acima, equivalente ao vermelho.
- `git ls-remote origin refs/heads/melhoria/v048-ambiente-caminhos-do-isolamento`: a820234934a82038f06c94162cda3800dc47f188, igual ao head local.
