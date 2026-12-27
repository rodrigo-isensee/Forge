---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-prova-arquivo-forma
commit: e67fa1efbeda030eaadf494a3270845b3f2639d2
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-27
---
# Review: v049, prova de arquivo fora da forma (E1.4079, PR 1829)

Revalidação. Lido só o delta de 6af5c0da6b4345f75fcef5aa83acf4740bf09970 até o `commit:`: `bin/forge-check`, o fragmento do changelog, as duas specs de mutação e o teste. Revisor sem autoria no código.

## Achados
- A2 (bloqueante) bin/forge-check:13488 · a entrega passa a pular, calada, a linha com prova tipada que não começa pelo rótulo; o selo já a pulava. Prova falsa que antes reprovava na entrega agora cumpre, sem recusa no selo. Reproduzido nas duas versões. O selo deve recusar essa linha.

## Sondas

## Parecer
Reprovado, por um defeito provado no delta. O detalhe da reprodução foi só no relatório a quem coordena.

1. **Afrouxa controle? Sim (A2).** Igualar as duas pontas é certo, mas o delta igualou pela mais frouxa: a linha que o selo ignora deixou de ser conferida também na entrega, em qualquer tipo de prova, e nada avisa. É o mesmo falso verde que o PR corrige. Nos 16181 briefs gravados não há linha assim, o que mede a frequência e não fecha a passagem.
2. **Correção sugerida.** O selo reprova a linha do `Pronto quando` que traz prova com tipo fora do início e ensina a forma; a entrega também a reprova, para o brief já selado. As duas pontas seguem iguais, agora pela mais estrita. O teste `test_selo_e_entrega_leem_as_mesmas_linhas` hoje prende o comportamento frouxo e muda junto, com o mutante do ramo novo. O corpo do PR e o fragmento, que descrevem o texto corrido como não conferido, acompanham.
3. **O A1 do parecer anterior sai.** O texto da regra está no teto de tamanho medido (`tests/fixtures/metricas-texto.json`), e a recusa do selo e a da entrega ensinam a forma certa. Não é pendência.
4. **O resto do delta está certo.** O caminho que sempre existe e o segundo comando na mesma prova passam a reprovar nas duas pontas, pela mesma função. Nas 7047 provas `arquivo` gravadas, nenhuma muda de veredito entre as duas versões.
5. **Testes.** `python3 -m unittest tests.test_prova_arquivo_forma`: 10 testes, OK. Os dois checks de mutação do diff, um por spec, estão verdes no CI; o registro deles não foi lido aqui.

CI do PR lido com `gh pr checks 1829`: verde fora os checks que esperam o parecer ou o rótulo. Ele não alcança o A2, porque o teste do delta espera esse comportamento.

- ci: e67fa1efbeda030eaadf494a3270845b3f2639d2 verde
