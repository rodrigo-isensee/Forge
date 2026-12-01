---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-ci-reusa-bateria
commit: 6d69ac62a7296a915057e3f46dc8cad4816caf35
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 · selo da árvore testada (E14.839, PR 1072)

- ci: 6d69ac62a7296a915057e3f46dc8cad4816caf35 verde

`gh pr checks 1072` no head: todos os checks concluídos em pass (suíte 1 a 5 de 5, instalação, teto de pulados, verificações longas, python 3.14, catraca conferência); só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, que esperam parecer e rótulo.

## Achados
- A1 (recomendado) scripts/arvore-testada.py:167 · a variável `selada` é verdadeira quando a árvore do head DIFERE da do commit (sentido invertido); renomear (ex.: `por_selo`) evita erro de leitura futuro.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Árvore do head difere e o run selou a árvore do commit: reaproveita | `test_e14_839_head_de_arvore_diferente_prova_pelo_selo_do_merge_de_teste` | base fora do head | passou; vermelho na base (falha de asserção) |
| Selo ausente, de outra árvore, vermelho, pulado, duplicado, de outro run/head/tentativa, bateria vermelha: roda tudo | `test_e14_839_sem_selo_ou_selo_que_nao_vale_roda_a_suite_inteira` (15 subcasos) | falha fechada | passou |
| Árvore igual: selo dispensável, base/develop anterior fora do head ainda reprovam | `test_e14_839_o_selo_nao_afrouxa_o_caminho_da_arvore_igual` | não afrouxa o caminho antigo | passou |
| Passo do selo no ci.yml: só PR para develop, sem uses/secrets, último passo, não é job | `FiacaoDoCI.test_e14_839_selo_da_arvore_testada_no_pr_nao_toca_o_check_exigido` | check exigido intacto | passou; vermelho na base |

Os dois testes negativos passam também na base por desenho (a base já recusa tudo sem selo); o vermelho vale pelo teste positivo e pelo da fiação (`forge-testes --vermelho 7cc653a3...`: `prova (asserção)=1` em cada módulo, nenhum cai no HEAD).

## Mutantes
- `bin/forge-mutante tests/mutantes/v048-mutante-selo-arvore.json --processos 3`: 16 de 16 morreram (M1 a M14, M16, M17), sem sobrevivente.
- `bin/forge-mutante tests/mutantes/v0481-f6-arvore-envio.json --processos 3`: AE-M1 a AE-M8 morreram, inclusive o AE-M6 atualizado (âncora no `if selo:`, linha 224).
- `--cobertura --base 7cc653a3...`: as linhas de guarda mudadas em `scripts/arvore-testada.py` saem como cobertas; só `.github/workflows/ci.yml` sai "não coberto" (não é Python; a fiação é guardada pelo teste de `test_suite_partes`).
- Afetados no head: `tests.test_arvore_testada`, 36 testes OK.
