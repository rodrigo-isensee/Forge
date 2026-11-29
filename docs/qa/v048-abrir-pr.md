---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr
commit: 2cffc7e583f484f4ae4ffcff1d37cac9730c320a
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: v048 forge-abrir-pr (O2-ABRIR-PR-UNICO, PR1, classe C, E14.198, volta 2, delta até 2cffc7e5)

Delta de c1f81d6b a 2cffc7e5 (`forge-check parecer delta`): só `tests/test_forge_abrir_pr.py` (import e a chamada `remoto_sem_manutencao(self.origem)` logo depois do `git init --bare` do setUp) e o parecer do review. `bin/forge-abrir-pr` não mudou. O A1 da volta 1 está resolvido: a guarda de ambiente de git passa, os 11 testes passam e os 13 mutantes seguem mortos.

- ci: 2cffc7e583f484f4ae4ffcff1d37cac9730c320a verde

## Critério → teste → resultado (delta)
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Todo repositório bare de teste recebe a configuração do remoto (A1 da volta 1) | `test_ambiente_git.LeituraEstatica.test_todo_repositorio_bare_recebe_a_configuracao_no_remoto` | bare do setUp sem `remoto_sem_manutencao` | passa (falhava no c1f81d6b) |
| Comportamento do `forge-abrir-pr` inalterado | `tests.test_forge_abrir_pr` (11) | n/a (código de produção intacto) | passa |

## Execução
- `python3 -m unittest tests.test_ambiente_git.LeituraEstatica.test_todo_repositorio_bare_recebe_a_configuracao_no_remoto` · Ran 1 test, OK; no c1f81d6b, FAIL registrado na volta 1.
- `python3 -m unittest tests.test_forge_abrir_pr` · Ran 11 tests, OK.
- `python3 -m unittest tests.test_forge_abrir_pr tests.test_ambiente_git` · Ran 31 tests, OK.
- `bin/forge-mutante --base c1f81d6b5f007e360057a026c95dd074a4c5109b tests/mutantes/v048-abrir-pr.json tests/mutantes/v048-abrir-pr-2.json` · `base=c1f81d6b5f00 rev=2cffc7e583f4`; M1 a M13 `morreu`.
- Vermelho antes do verde: o delta não cria teste; a falha antes (c1f81d6b) e o verde depois (2cffc7e5) são os do `test_ambiente_git` acima. Os 11 testes do módulo seguem vermelhos na base, provados na volta 1.
