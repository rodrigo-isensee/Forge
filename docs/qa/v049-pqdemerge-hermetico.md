---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-pqdemerge-hermetico
commit: 5c27665e18f8ed73dd6ded8a66079dfdb79ae4c8
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-21
---
# QA: v049 (E1.3267, PR 1649: testes de `brief gerar` herméticos, volta 1)

- ci: 5c27665e18f8ed73dd6ded8a66079dfdb79ae4c8 verde

Revalidação do A1 do parecer anterior (head 3cba1cf0e, reprovado: `tests/test_forge.py:5552` lia o origin real). Delta lido: `tests/remoto_local.py` (novo apoio comum), `tests/test_forge.py` (`ConferirBrief`), `tests/test_volta_por_delta.py` (`PqDeMerge`) e o fragmento de changelog. Só teste e apoio de teste: sem código de produção e sem guarda mudada, então não há mutante a declarar.

## Critério → teste → resultado
O pedido é um conserto sem `CA-n`; as obrigações vêm do brief.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1: o teste do `ConferirBrief` não depende do origin real | `tests.test_forge.ConferirBrief.test_gerar_cita_as_decisoes_por_referencia_e_traz_a_marca_e_as_provas` | `origin/develop` local atrás do remoto | passou no head; caiu na base ecf6af7 |
| O `PqDeMerge` segue hermético e afirma o motivo da recusa (P2, não a base atrasada) | `tests.test_volta_por_delta.PqDeMerge` (2 testes) | recusa por falta de parecer, sem `BRIEF-BASE-ATUAL-CONFERIDO` | passou |
| Nenhum outro teste de `brief gerar` lê o origin real | os 49 módulos que citam `gerar`, rodados num clone atrasado | `origin/develop` e `origin/main` locais atrás do remoto | passou: 2929 testes OK |
| CI do head verde | `gh pr checks 1649` | n/a | passou, fora `bateria`/`catraca` que esperam o parecer |

## Cenários e resultado real
- **Vermelho antes do verde (ConferirBrief).** Clone descartável do head, com `origin/develop` em 2409765 e `origin/main` em 3d63546 (o remoto da develop estava em 7ea99d9, depois da9283e). Em ecf6af7 (sem a correção): `AssertionError: 1 != 0 : brief gerar: recusado: origin/develop local em 2409765 e o remoto em 7ea99d9 ... (BRIEF-BASE-ATUAL-CONFERIDO)`, `FAILED (failures=1)`. No head 5c27665, mesmo estado atrasado: `python3 -m unittest tests.test_forge.ConferirBrief tests.test_volta_por_delta.PqDeMerge` dá `Ran 30 tests ... OK`. O `forge-testes --vermelho` não aceita `-k`, e o módulo `test_forge` inteiro cabe pouco no prazo; por isso rodei o unittest direto na base e no head, com o mesmo clone.
- **Varredura (nenhum outro teste lê o origin real).** `grep` por `gerar` em `tests/test_*.py` achou 49 módulos. Rodados juntos no clone atrasado do head: `Ran 2929 tests in 3361.897s`, `OK`, rc=0. Um teste que lê o origin real cairia com a recusa de base atrasada; nenhum caiu. O resultado bate com o do autor (48 módulos, 2881 testes; a diferença é o módulo de apoio e a contagem do grep).
- **Subteste P2 do PqDeMerge.** O `assertIn` da recusa agora cita a linha do review (`sem parecer para o pedido ... (R-REVIEW)`) e o `assertNotIn("BRIEF-BASE-ATUAL-CONFERIDO", ...)`: a recusa não pode mais vir da base atrasada. Fecha o recomendado do review.
- **Apoio comum.** `tests/remoto_local.py` monta o repositório e o remoto bare do próprio teste; o `brief gerar` roda nele (`cwd` e `--raiz`), nunca no RAIZ. Os dois consumidores usam a mesma função, sem cópia da montagem.
- **CI do head 5c27665:** todos os checks concluídos e verdes (`suíte` 1/10 a 10/10, `bateria (passos)`, `bateria (pareceres)`, `catraca (conferência)`, `instalação`, `mutação` nas duas formas, `teto de pulados`), fora `bateria` e `catraca`, que esperam o parecer.
