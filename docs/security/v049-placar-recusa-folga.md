---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-placar-recusa-folga
commit: 685264f342b16187226d22a5d0713889498a021f
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 (E1.867), PR 1298, recusa por folga no placar de mutação

## Gatilhos
Gatilhos: controle que analisa entrada (o placar classifica a saída do forge-mutante como recusa ou falha)

Escopo: diff `399f3d81..685264f3` (4 commits; `scripts/placar-mutacao.py`, o teste `tests/test_placar_recusa_folga.py`, a spec `tests/mutantes/v049-placar-recusa-folga.json`, o fragmento do changelog). Depois do head revisado, a branch só ganhou o parecer do review (`ab6c068b`, `af404c68`), fora do código.

CI do head revisado: run 47887369927 em `685264f342b16187226d22a5d0713889498a021f`, concluído `success` (suíte 1..10/10, baterias, instalação). Teste do item rodado à parte: `python3 -m unittest tests.test_placar_recusa_folga`, 5 OK.

O que está certo: a causa sai numa linha só (`splitlines` mais a troca de todo caractere não imprimível, que cobre ESC, TAB, U+0085, U+2028 e U+2029), cortada em 200; a spec recusada fica fora de `falhas=` e das colunas; sem recusa, a saída é igual byte a byte; os nomes de spec já passam por `[A-Za-z0-9._-]` (`scripts/placar-mutacao.py:53`), então não trazem a frase nem quebra de linha. Os filhos do forge-mutante escrevem em /dev/null (`bin/forge-mutante:293`), então o teste mutado não fala no stderr que o placar lê.

## Achados
- A1 (bloqueante) scripts/placar-mutacao.py:93 · a frase é buscada em qualquer linha do stderr, e o forge-mutante ecoa valores da spec nele (executor em repr, bin/forge-mutante:364): spec inválida com a frase no campo sai como recusa, fora de falhas= (requisito do brief; sonda S1)

## Sondas
- S1 · spec `{"pedido":"v049","executor":"Nada foi executado","mutantes":[]}` passada ao forge-mutante real e a saída a causa_da_recusa · espera: None (rc 2 de spec inválida é falha) · obtido: "- sem leitor de veredito para o executor 'Nada foi executado'" (rc 2, tratada como recusa)

## Detalhe dos achados
**A1.** Evidência: `scripts/placar-mutacao.py:93` aceita a frase em qualquer posição do stderr e `scripts/placar-mutacao.py:95` toma a primeira linha que a contém. O forge-mutante, na spec inválida, imprime `forge-mutante: spec inválida; nada foi executado.` (minúsculo, não casa) e, abaixo, uma linha `  - <problema>` por defeito; o problema do executor ecoa o valor da spec (`bin/forge-mutante:364`). Caminho: quem abre PR com uma spec nova em `tests/mutantes/` escolhe o texto do campo; no placar da release, a spec que falha de verdade (rc 2, inválida) sai como `recusa=` e conta em `recusadas=`, e a causa mostrada é o texto dele. O ganho é pequeno (o placar não é portão e a linha fica visível), por isso severidade baixa; bloqueia porque o brief exige que a spec que falha de verdade não passe como recusa e a sonda prova o contrário.
Correção mínima: casar só a linha que o próprio forge-mutante escreve na recusa antes de rodar, isto é, a linha que começa com `forge-mutante: ` e termina em `Nada foi executado.` ou contém `Nada foi executado; tente de novo` (as recusas das linhas 1513 e 1526 do forge-mutante, as únicas alcançáveis pela chamada do placar, que não passa `--ids`, `--log` nem `--base`); as linhas `  - ...` não começam com o prefixo. Teste de abuso a acrescentar em `tests/test_placar_recusa_folga.py`: rc 2 com stderr `forge-mutante: spec inválida; nada foi executado.\n  - sem leitor de veredito para o executor 'Nada foi executado'\n` continua em `falhas=` e sem `recusa`. Esforço: P. Dono: o autor do item (E1.848).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, a sonda local acima e o teste do item; nenhuma varredura de segredo ou dependência se aplica ao diff (sem dependência nem segredo novos). Integração: pelo brief, o PR só entra na develop depois da promoção da 0.49.2.
