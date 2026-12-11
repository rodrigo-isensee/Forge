---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-h10-partes-em-comum
commit: 8e5c36048e9eb858a8ce2d52a0bbc51b673294c5
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-11
---
# Review: v049 (E1.1545, PR 1401, partes_com_arquivo_em_comum do H10)

Etapa E1.1550, revalidação. Delta lido (`forge-check parecer delta`, 77648d41..8e5c3604): `bin/forge_tamanho.py` (+3 -2, `itens_da_linha`), `tests/test_forge_tamanho.py` (`./` no subTest e `test_raiz_em_duas_partes_recusa_como_pasta`), `tests/mutantes/v049-h10-partes-em-comum.json` (M1 com o trecho novo, M7 novo).

## Achados
- A2 (bloqueante) bin/forge_tamanho.py:207 · a guarda `item.removeprefix("./") or "./"` tem dois operandos sem mutante (`--cobertura --base 34899e71`: `sem mutante` em `item.removeprefix('./')` e `'./'`); é o R-QA que deixa `catraca (conferência)` vermelha, e o rótulo não o cobre.

## Verificações
- A1 resolvido: as sondas S1 e S2 rerrodadas em 8e5c3604 dão `P5: ./ é glob ou pasta` e, com duas partes, o mesmo erro em P5 e P6; `././` também recusa. O teste de `./` vem no 1e0c7dd0, antes da correção.
- `.` sozinho (`P5: "bin/z.py ."` dá `([], [])`): some no corte da pontuação do fim, caminho diferente do `removeprefix` do A1; já é cartão nas ideias, não bloqueia aqui.
- ci: 8e5c36048e9eb858a8ce2d52a0bbc51b673294c5 vermelho (`gh pr checks 1401`: suíte 1/10 a 10/10, instalação, verificações longas, passos e árvore já provada verdes; `catraca (conferência)` em failure, run 48769870439, por R-QA em bin/forge_tamanho.py:207 (A2) e por R-CONFORMIDADE, esta à espera do rótulo do dono).
- testes do item: `python3 -m unittest tests.test_forge_tamanho.PartesEmComum`: 8 testes, OK.
- mutantes M1 e M7: `bin/forge-mutante tests/mutantes/v049-h10-partes-em-comum.json --ids M1,M7 --processos 1` recusou por carga em todas as tentativas, das 08:05 às 08:28 (-03:00) (`o semáforo da máquina saiu 3 ... Nada foi executado`; `forge-pesado status`: ocupada por `.githooks/pre-push --suite` de outro agente). Não contornei; rodam na volta, com os mutantes novos do A2.
- suíte inteira não rerrodada (G3).

## Parecer
Reprovado por A2. A correção do A1 está certa e mínima: o item que o `./` esvazia volta como `./` e cai na recusa de pasta, sem descarte silencioso. Falta a cobertura de mutante da expressão nova: um mutante por operando do `or` (por exemplo, `"./"` trocado por `""`, que o teste de `./` mata, e `item.removeprefix("./")` trocado por `item`, que o teste de `./bin/p2.py` na linha 632 mata), e a conferência fica só à espera do rótulo. Na volta, só o delta.
