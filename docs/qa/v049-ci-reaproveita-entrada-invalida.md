---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-ci-reaproveita-entrada-invalida
commit: a43ad85e4c3a9576966b9caa9d919067a706e673
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049 ci-reaproveita-entrada-invalida (E1.2443, PR 1545)

Diff testado: só testes (`tests/test_suite_partes.py`, classe `ReaproveitaEntradaInvalida`), a spec `tests/mutantes/v049-ci-reaproveita-entrada-invalida.json` e o fragmento do changelog; `scripts/ci-reaproveita.py` não muda.

- ci: a43ad85e4c3a9576966b9caa9d919067a706e673 verde

`gh pr checks 1545` no head: todos os checks pass (10 partes da suíte, teto de pulados, mutação das specs do diff, catraca, instalação) fora `bateria (espera parecer)`, que espera este parecer.

## Achados
- A1 (recomendado) tests/test_suite_partes.py:1046 · o controle de entrada válida cobre só o filtro `verdes`; `run` e `base` com entrada válida não têm controle. Fora da obrigação do pedido (guarda do except); vira cartão.

## Critério → teste → resultado
O pedido não tem `CA-n`; a obrigação é a regra do script (falha fechada) e o achado CI-REAPROVEITA-EXCEPT-SEM-TESTE.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Entrada inválida imprime linha vazia, stderr vazio, rc 0 em `run`, `base`, `verdes` | `test_entrada_invalida_imprime_vazio_com_rc_zero` | stdin vazio, não JSON, lista no lugar de objeto | passou |
| Argumento ausente, nenhum filtro, filtro desconhecido: mesma saída | idem (2.º laço) | argv curto ou desconhecido | passou |
| O vazio vem do except, não de filtro mudo | `test_entrada_valida_nao_imprime_vazio` | entrada válida imprime `1` | passou |

## Evidência
- Teste na cópia do head: `python3 -m unittest tests.test_suite_partes.ReaproveitaEntradaInvalida` deu `Ran 2 tests ... OK`.
- Vermelho: `bin/forge-testes --vermelho` e `bin/forge-mutante` foram recusados pelo semáforo da máquina (load1/nproc 1.00, teto 0.75): sem veredito local, não vale como vermelho. Como o script não muda, o vermelho é o dos mutantes, que apliquei à mão na cópia (restaurada, árvore limpa):
  - `scripts/ci-reaproveita.py`, captura do except: `except Exception` para `except ZeroDivisionError`: `FAILED (failures=13)`
  - `scripts/ci-reaproveita.py`, saída do except: `print("")` para `print("0")`: `FAILED (failures=13)`
  - `scripts/ci-reaproveita.py`, retorno de `main`: `return 0` para `return 1`: `FAILED (failures=14)`
- No CI do head: `mutação (specs do diff) (tests/mutantes/v049-ci-reaproveita-entrada-invalida.json)` pass (17s), que roda o `bin/forge-mutante` da spec.
- Lista de mutantes conferida contra o diff: o script não tem linha de guarda mudada; os 3 mutantes cobrem as 3 linhas do except (captura, saída, rc). Nenhum sobrevivente.
- Rodada longa, E2E e acessibilidade: não se aplicam (sem tela nem E2E).
