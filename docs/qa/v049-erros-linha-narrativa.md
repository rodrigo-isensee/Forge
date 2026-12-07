---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-erros-linha-narrativa
commit: d986de19e97ac5307692d98aaffc878c98556d48
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049-erros-linha-narrativa

- ci: d986de19e97ac5307692d98aaffc878c98556d48 verde via fd5c7cce24ace7d9b1df0a81c3d5493aed1df66e (o diff dele só em docs/reviews/); `gh pr checks 1300` no descendente: tudo pass, fora `bateria (espera parecer)` pendente, que espera este parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.860 marca no meio da frase não conta | test_marca_no_meio_da_frase_nao_conta | ERRO-, ERRO DE, CONGELAMENTO e ESCAPE fora da abertura do texto | passou; cai na base 399f3d81 |
| E1.860 ERRO-JARVIS: texto livre e forma completa seguem contando | test_erro_jarvis_em_texto_livre_conta_sem_classe_e_o_completo_mantem_a_classe | marca logo depois da hora | passou (guarda de regressão, passa na base) |
| M8 do v048 realinhado | v048-forge-erros M8 | condição da marca | morre sem a condição: dois testes caem, incluindo o apontado |

## Cenários e resultado real
- Vermelho: `bin/forge-testes --vermelho 399f3d81 --modulos test_forge_erros` (51 testes, H=ok): `contagem: não prova (passa na base)=50; prova (asserção)=1`; o que prova é test_marca_no_meio_da_frase_nao_conta.
- Mutante M1 (v049) à mão, em cópia no scratchpad (match trocado por `search(linha)`): `FAIL: test_marca_no_meio_da_frase_nao_conta`, 1 falha em 51. Controle sem mutação: 51 OK.
- Mutante M8 (v048) à mão: remover a condição derruba 2 testes, incluindo o apontado.
- `bin/forge-mutante` não rodou: o semáforo da máquina recusou (load1/nproc 1.00 acima do teto 0.75). A prova foi manual, com o mesmo `de`/`para` da spec.
- Linha de guarda mudada no diff: uma (a condição do `match`), coberta por M1.
