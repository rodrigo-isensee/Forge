---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-movimento-topo
commit: 9861e1e93f47401fce034e302b1bffbdabc9d500
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049 (MOVIMENTO-TOPO, PR 1320, E1.967)

Diff de d818a600 a 9861e1e9: bin/forge-check (14 linhas de código, sob o teto H1), changelog.d/v049-movimento-topo.md, tests/mutantes/v049-movimento-topo.json e a classe MovimentoTopo em tests/test_sobreposicao_quadro.py.

## Sondas

## Parecer
Aprovado no head 9861e1e93f47401fce034e302b1bffbdabc9d500.

- ci: 9861e1e93f47401fce034e302b1bffbdabc9d500 verde
- CI lido: run 48057195569 (workflow CI, success) no sha revisado; o run 48059975356 do descendente 387c1df7, só pareceres, também verde.
- Faz o que o cartão pede: `--topo` vira `posicao` por cartão (bin/forge-check:6503) e a inserção usa `min(tabela[0] + 2 + topo, tabela[-1] + 1)` (bin/forge-check:6538), logo depois do cabeçalho e do separador; vários cartões entram na ordem dada antes dos que já estavam, porque cada um vai à posição seguinte à do anterior e os anteriores ficam acima do ponto de remoção (cartão repetido na chamada já é recusado, bin/forge-check:6463).
- Sem `--topo` o ramo é o de hoje (`topo is None`, fim da tabela); o histórico não recebe o parâmetro, e o teste do ataque 5 confere a mesma linha com e sem a opção.
- Quadro sem perda nem duplicata: a remoção das linhas achadas segue antes da inserção (cartão em duas seções sai de todas, ataque 6); o mesmo destino da origem sobe o cartão (ataque 7); o `min` impede passar do fim e invadir a seção seguinte (teste da posição além das linhas). Tabela ausente segue o ramo de hoje que cria cabeçalho, separador e linha (ataque 3); tabela só com cabeçalho e separador cai no `min` e dá o mesmo lugar do fim.
- Nada afrouxa: nenhuma guarda existente mudou de sentido; o mutante AE8 de tests/mutantes/v0481-ae2-quadro-anda.json segue no lugar e morre em bin/forge-check:6537.
- Mutantes de tests/mutantes/v049-movimento-topo.json, rodados por mim (1 processo): os quatro morreram (guardas em bin/forge-check:6503 e 6538). `forge-mutante --cobertura --base d818a600` dá as duas linhas de guarda cobertas, rc=0.
- Testes afetados: `python3 -m unittest tests.test_sobreposicao_quadro.MovimentoTopo tests.test_sobreposicao_quadro.MovimentoVarios`, 19 testes, OK. Os testes rodam o binário por subprocesso com ambiente limpo e Python isolado (herdados de MovimentoVarios) ou a função sem IO; nenhum lê o texto da fonte.
- Commits: três, Conventional Commits em português, um comportamento; fragmento de changelog presente.
