---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-promover-frontmatter
commit: 87dff68494901e8813c1708f3c5c03a0791be3ca
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, cabeçalho do parecer na promoção (E900.926, PR 1982)

**Veredito:** aprovado, sem achado no diff. O `aprovado` com cabeçalho malformado agora interrompe a promoção.

afrouxamento real: não. Comparado com a develop, o diff só acrescenta duas recusas em `scripts/promover-homolog.py` (linhas 119 e 183); nenhuma condição que recusava passou a aceitar, e nenhuma asserção ou caso de teste saiu.

Gatilhos: nenhum da lista da R-SEGURANCA.

- ci: 87dff68494901e8813c1708f3c5c03a0791be3ca verde

## Achados

## Sondas

## Respostas do brief
- **As duas leituras concordam nos casos malformados?** Sim, no que o diff confere. Em 4.288.544 textos gerados (13 formas de linha, combinadas com LF, CRLF, linha em branco e 9 outros separadores), nenhum foi aceito pela promoção e recusado pelo `ler_frontmatter` do `bin/forge-check`, com o texto cru ou com o fim de linha normalizado. Onde diferem, a promoção é a mais estrita: ela recusa o CR solto que a leitura normalizada aceita.
- **Sobra algum caso?** Um, anterior a este diff e fora dele: a triagem do que é documento livre, que roda antes desta conferência e que o PR não toca. O detalhe vai no relatório, para virar cartão.
- **A mudança só aperta?** Sim. A conferência nova (`scripts/promover-homolog.py:183`) só é alcançada por parecer que antes passava, e só acrescenta problema. A exigência na primeira linha (`scripts/promover-homolog.py:119`) só devolve recusa, também no ramo do documento anterior ao contrato.
- **Recusa parecer legítimo?** Não no que existe: dos 4.581 arquivos das pastas de parecer no head, 4.573 são `aprovado` e nenhum passa a ser recusado. CRLF e linha em branco no cabeçalho seguem aceitos, com teste.

## CI e testes
No head revisado, as 10 partes da suíte, a instalação e a mutação da spec do diff terminaram verdes. Aqui rodou só `tests/test_promover_homolog.py`: 92 testes, verdes. As sondas chamaram só as funções de leitura, em repositório descartável; a promoção não foi executada.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código, comparação gerada entre os dois leitores e sondas locais.
