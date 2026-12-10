---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-pendentes-catraca-suite
commit: 42d6e6e539359f2cfb7575067ead114d25d427bd
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: v049 pendentes da catraca e da suíte (PR 1334, E1.1032)

- ci: 42d6e6e539359f2cfb7575067ead114d25d427bd verde

Leitura: `gh pr checks 1334` no head, todos os checks concluídos e verdes, a suíte nas 10 partes inclusa, fora `bateria (espera parecer)`, que aguarda o parecer.

## Escopo
Diff da entrega: duas specs de `tests/mutantes/` reancoradas (mutantes de `tests/catraca.py:1877` e de `bin/forge-testes:178`), duas linhas a menos em `tests/fixtures/mutantes-pendentes.txt` (26 entradas na base, 24 no head) e o fragmento de changelog. Nenhuma fonte editada.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 do PR: lista sem as 2 linhas, conferência verde | `tests.test_forge_mutante.ConferirTodas` (10 testes) | `de` fora da fonte atual | passou, `OK` |
| O `de` de `tests/catraca.py:1877` tem uma ocorrência e o mutante morre | `bin/forge-mutante --ids` na spec `acelera-p3c-rotulados-funcao-2` | ocorrência única do `de` | `morreu · tests/catraca.py:1877` |
| O `de` de `bin/forge-testes:178` tem uma ocorrência e o mutante morre | `bin/forge-mutante --ids` na spec `hooks-corpus-rapido` | ocorrência única do `de` | `morreu · bin/forge-testes:178` |
| Sonda S1: o mutante de `scripts/suite-paralela.py:743` sobrevive reancorado | spec temporária commitada só localmente e descartada (`reset --hard` no head) | guarda sem teste que a mate | `sobreviveu · scripts/suite-paralela.py:743`, igual ao PR |
| Sonda S2: o mutante de `bin/forge-testes:209` sobrevive reancorado | idem | guarda equivalente | `sobreviveu · bin/forge-testes:209`, igual ao PR |
| Os dois que ficam na lista seguem inválidos na spec atual | `bin/forge-mutante --ids` nas specs deles | a catraca os segura | `inválido`: 2 ocorrências (`scripts/suite-paralela.py`) e 0 ocorrência (`bin/forge-testes`), como a lista declara |

Vermelho antes do verde: não há teste novo nem regra nova (só spec e lista); a prova de que a spec antiga caía é a A1 do PR, e a conferência fecha verde no head.

## Julgamento: deixar os dois na lista
É a saída certa. Reancorar os dois só troca a falha "`de` fora da fonte" por mutante sobrevivente (bloqueante pela regra de mutante), e a lista existe para segurar justamente o que ainda não tem prova. Um dos dois pede teste mais forte e o outro é equivalente: ambos pedem decisão em cartão próprio, que o PR já declara em "Riscos e pendências". Tirar as linhas agora esconderia dívida; manter encolhe a lista de 26 para 24 entradas sem afrouxar nada.

## Cenários e resultado real
- `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_forge_mutante.ConferirTodas`: `Ran 10 tests`, `OK`.
- Primeira tentativa dos mutantes recusada por carga da máquina (load1/nproc 1.00, teto 0.75); repetida com a carga baixa, sem contorno.
- A suíte inteira ficou no CI do head.
