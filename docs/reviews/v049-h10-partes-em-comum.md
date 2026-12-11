---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-h10-partes-em-comum
commit: 6f6badf74e5a9f010d3ed86796d102f582515cba
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-11
---
# Review: v049 (E1.1545, PR 1401, partes_com_arquivo_em_comum do H10)

Etapa E1.1550, revalidação. Delta lido (`forge-check parecer delta`, 8e5c3604..6f6badf7): só `tests/mutantes/v049-h10-partes-em-comum.json` (M7 com o trecho reduzido ao operando `"./"` trocado por `""`; M8 novo, `item.removeprefix("./")` trocado por `item`). Sem mudança de código.

## Verificações
- A2 resolvido: `bin/forge-mutante --cobertura --base 34899e71` no 6f6badf7 dá `coberta` em todas as guardas do diff, e bin/forge_tamanho.py:207 tem M1, M7 e M8 (um por operando).
- mutantes M1 a M8: `bin/forge-mutante tests/mutantes/v049-h10-partes-em-comum.json --processos 1` recusou por carga (`semáforo da máquina saiu 3`, load1/nproc 1.00 no teto 0.75; nada executado). Matei à mão, numa cópia descartável do 6f6badf7: cada troca `de` por `para` aplicada sozinha, só os `testes` declarados, ambiente limpo (`python3 -E -s -m unittest`): os 8 morrem por falha de asserção (`FAILED (failures=n)`), e `tests.test_forge_tamanho.PartesEmComum` sem mutante passa (`OK`).
- ci: 6f6badf74e5a9f010d3ed86796d102f582515cba verde (`gh pr checks 1401`, run 48813946043 `completed success`: suíte 1/10 a 10/10, instalação, verificações longas, passos, árvore já provada e `catraca (conferência)` verdes).
- suíte inteira não rerrodada (G3).

## Parecer
Aprovado. O A1 (o `./` que esvazia o item volta como pasta e recusa) já estava certo no 8e5c3604; o A2 fecha com um mutante por operando da expressão nova, os dois mortos pelos testes que o parecer anterior apontou. Merge na develop só depois da promoção da 0.49.6.
