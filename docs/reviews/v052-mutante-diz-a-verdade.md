---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-diz-a-verdade
commit: a774c4fdf17c13c344d3a2e069073b2339a3721c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, PR 1989, volta 1 (E900.992)

## Sondas
- S1 · --base, duas trocas, testes [do diff, de fora]; o do diff só passa com o módulo de fora carregado e não lê o arquivo mutado · espera: controle vermelho, rc 2 · obtido: controle vermelho, rc 2 (agora teste do PR, rodado aqui)

## Parecer
Aprovado, sem achado novo. Delta lido: `7c3230e41..a774c4fdf`, no domínio do review (`bin/forge-mutante`, changelog, quatro specs de mutantes e o arquivo de teste).

afrouxamento real: não. O motivo do "sim" anterior era o A1, que está fechado. No mutante de várias trocas com `--base`, o controle e cada par sozinho rodam agora o conjunto que a base já rodava (o do diff) e mais o da spec inteira; os dois precisam passar. É a exigência da base somada a outra. O mutante de uma troca só e a rodada sem corte têm um conjunto único e não mudam.

### Achados da rodada anterior
- **A1: fechado.** O controle roda primeiro os testes que decidem a morte e para no primeiro conjunto que não passa, então o verde de um não cobre o vermelho do outro. O resultado guardado é o de cada conjunto. A sonda anterior virou teste e dá `controle vermelho`, rc 2.
- **A2: retirado; concordo com o autor.** Deixar de pedir a isenta a mais aceitaria um diff que hoje é recusado, e isso seria afrouxar um controle por conveniência. O erro é só para o lado estrito, e quem o encontra tem saída: declarar a isenta com o motivo.

### O que o brief pediu para conferir
- **Par que morre sozinho:** é conferido nos dois conjuntos. Há teste para o par que só o teste de fora mata e para o que só o do diff mata, cada um com mutante declarado. O caso legítimo, em que só as trocas juntas matam, segue verde.
- **As duas specs antigas realinhadas:** provam o mesmo. Em `lote-unico-032-l33.json`, o trecho ganhou a linha seguinte porque a condição passou a aparecer duas vezes; a troca ainda desliga a parada com o controle vermelho. Em `v0480-mutante-varias-trocas-2.json`, só o recuo mudou. Guarda, efeito e teste são os mesmos, e as duas passam na mutação do CI.
- **O teste do sinal:** segue vermelho sem o conserto. O mutante declarado para a conta de prontos inverte exatamente a ordem consertada e morre por esse teste no CI deste head. O sinal agora sai da thread principal, com o primeiro mutante pronto e o segundo em curso, o que tira a dependência do instante de entrega.

### O que rodei e o que não rodei
- `python3 -m unittest tests.test_mutante_diz_a_verdade`: 21 testes, OK.
- Suíte e mutação: não rodei aqui; cito os checks do CI no head, verdes, incluídas as sete specs do diff.

- ci: a774c4fdf17c13c344d3a2e069073b2339a3721c verde
