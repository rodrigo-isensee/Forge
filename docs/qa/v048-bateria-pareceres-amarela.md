---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-bateria-pareceres-amarela
commit: 113d6e7903145af2651ef9d5f9f7106ca554a73f
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: v048 espera amarela da bateria (pareceres), E14.2, delta da volta 2 (35ea8912..113d6e79)

Obrigação: fechar o A1 do QA e o A2 do review (a 2ª metade da condição de tests/catraca.py:2138, `mudou depois do parecer`, tem teste), realinhar as specs M26/M27 (v0481-espera-amarela-5) e M1 (v0481-espera-amarela) à fonte, e a sonda S1 com sha40.

- ci: 113d6e7903145af2651ef9d5f9f7106ca554a73f verde

CI do head (`gh pr checks 971`): `suíte (python 3.12, parte 1/5)` a `5/5`, `bateria (python 3.14)`, `bateria (passos)`, `bateria (verificações longas)`, `instalação (python 3.14)`, `árvore já provada na develop` e `cancela runs obsoletos do PR` passaram; `bateria (pareceres)`, `catraca` e `catraca (conferência)` ficam fora, esperam parecer ou rótulo (G3). A parte 4/5, vermelha antes, passou.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `não comparei` segue defeito (A1 do QA, A2 do review) | `test_reprovado_com_base_trazida_e_comparacao_que_falha_nao_e_espera` | `veredito[1]` sem "mudou depois do parecer" | passou; cai sem a 2ª metade da condição (M9 morreu) |
| commit só de parecer com sha40 é defeito (S1) | `test_reprovado_de_commit_so_de_parecer_com_sha40_sai_1` | sha completo de 40 caracteres | passou |
| specs realinhadas à fonte (A1 review, A2 segurança) | M26, M27 (`v0481-espera-amarela-5`), M1 (`v0481-espera-amarela`) | `de` bate com a fonte e o mutante morre | passaram |

## Vermelho antes do verde
O teste do motivo `não comparei` guarda um comportamento que a base do delta (35ea8912) já tinha, sem teste: contra 35ea8912 ele passa (`bin/forge-testes --vermelho 35ea8912 --modulos test_catraca` sai "nenhum teste prova a mudança", 452 "passa na base"). A prova de que o teste falha é o mutante M9, que tira a 2ª metade da condição e o faz cair (abaixo). Os testes do S1 também guardam comportamento existente.

## Mutantes
`bin/forge-mutante tests/mutantes/v048-bateria-pareceres-amarela.json` (rev=113d6e790314, saída 0; a spec não tem M4; M9 é o novo):
```
M1 · morreu · tests/catraca.py:2104
M2 · morreu · tests/catraca.py:2138
M3 · morreu · tests/catraca.py:2187
M5 · morreu · tests/catraca.py:2135
M6 · morreu · tests/catraca.py:2164
M7 · morreu · tests/catraca.py:2148
M8 · morreu · tests/catraca.py:2172
M9 · morreu · tests/catraca.py:2138
```
`bin/forge-mutante tests/mutantes/v0481-espera-amarela-5.json tests/mutantes/v0481-espera-amarela.json` (rev=113d6e790314, saída 0): M26, M27, M28, M29, M30 do `-5` e M1 a M8 do outro, todos `morreu`. Os `de` realinhados casam com a fonte.
O Q1 da volta 1 (sem a 2ª metade da condição) é agora o M9, morto.

`python3 -m unittest tests.test_catraca.EsperaNaoEVermelho`: 28 testes, OK.
