---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-catraca-promocao-api-falha
commit: 2adb607a1c204d99e9eace0b90316731cddd9f1a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 catraca, falha da API na promoção (E14.752, etapa E14.766)

- ci: 2adb607a1c204d99e9eace0b90316731cddd9f1a verde

## Achados
- A1 (recomendado) tests/test_catraca.py:3716 · Falta teste de dois candidatos: um com a API sem resposta e outro que libera tudo deve seguir liberando (liberado vence falhas em catraca.py:2373); hoje só o código garante, nenhum teste.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E14.752: PR candidato, eventos ou execuções sem resposta na promoção com afrouxa-regra dão rc 1 com a consulta nomeada | tests.test_catraca.RotuloDePrMesclado.test_promocao_com_a_api_falhando_no_candidato_e_vermelho_nao_espera (3 subtestes) | cada uma das 3 consultas; rc 1 e não rc 3 | passou |
| E14.752: API respondendo e sem rótulo segue em espera (controle) | tests.test_catraca.RotuloDePrMesclado.test_promocao_com_a_api_respondendo_e_sem_rotulo_espera | rc 3 e sem "não respondeu" | passou |

## Cenários e resultado real
- Diff: tests/catraca.py (falha_da_api e repasse de falhas por 2 funções), test_catraca.py (+2 testes), spec de mutantes, fragmento de changelog. tests/catraca.py é protegido: o rótulo afrouxa-regra é do time depois das três revisões (a catraca fica vermelha até lá, esperado).
- Vermelho (cópia própria, bin/forge-testes --vermelho c7616aea --modulos test_catraca): `vermelho: base=c7616aeafb94 head=2adb607a1c20`; teste de falha da API `H=ok · B=falha · prova (asserção)`; o controle do rótulo passa na base (esperado); contagem: não prova=477, prova (asserção)=1; rc 0.
- Mutantes (bin/forge-mutante tests/mutantes/v048-catraca-promocao-api-falha.json): CPAF1 a CPAF5 `morreu`, rc 0. Conferi a lista contra o diff: as 5 linhas de guarda mudadas têm mutante.
- Quando a API cai, falhas só pesa sem liberado; conferido no código (catraca.py:2373-2376), sem teste (A1).
- CI do head (gh pr checks 1060): tudo verde, inclusive suíte 1 a 5 e catraca; só "bateria (espera parecer)" pendente, que espera este parecer.
