---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-hook-portao-pelo-resultado
commit: 0b78e9a5a963832e030ebb23c34a99c48306c687
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, as três leituras da trava com a quebra CRLF (E900.1188, PR 2018)

**Veredito:** aprovado, sem achado. Revalidação só do que mudou desde o parecer anterior.

afrouxamento real: não. A leitura com a quebra simples se soma à do texto como está, e basta uma recusar. Em 20 mil edições sorteadas, nenhuma recusa de antes sumiu nas três conferências.

Gatilhos: controles do Forge (`hooks/conformidade.py`).

- ci: 0b78e9a5a963832e030ebb23c34a99c48306c687 verde

## Achados

## Sondas

## Detalhe dos achados
**A1 (recomendado, rodada anterior): fechado nas duas leituras.**
- **Linha protegida:** `hooks/conformidade.py:1960` confere cada edição no texto do arquivo e nele com a quebra simples.
- **Decisão:** `hooks/conformidade.py:2065` faz o mesmo no Edit e no MultiEdit. O Write segue conferido só no texto do arquivo, como antes.
- **Linha de portão:** `hooks/conformidade.py:1866` só trocou a expressão pela função comum, com o mesmo resultado.
- **Testes:** `test_pedido_com_quebra_dupla_recusa` em `tests/test_edicao_texto_vazio.py` e em `tests/test_decisao_por_juncao.py`, com os casos que seguem livres ao lado.

## O que foi conferido
- **Delta lido:** de 6f4ffe2d71005a436f1bcd208fd201476a9afdec ao head revisado. No domínio, `hooks/conformidade.py` e `docs/hooks.md`, que descreve o que o código faz.
- **Sorteio, antes e depois do acerto:** um terço dos pedidos de mentira com quebra simples, um terço com CRLF e um terço com as duas. Nenhuma recusa perdida. Toda edição que, pelo modelo do editor no próprio hook, tira linha protegida ou forma decisão ou linha de portão foi recusada; antes, parte delas passava com CRLF.
- **Quebra misturada:** falha para o lado certo. No sorteio, recusa tudo o que o mesmo pedido de quebra simples recusa. No hook inteiro, com as quebras alternadas nas duas ordens, as 4 edições proibidas foram recusadas e as 4 comuns passaram.
- **Recusa a mais:** onde o pedido com CRLF ou misturado recusa e o de quebra simples não, a recusa já existia antes do acerto. Ele não criou nenhuma desse tipo.
- **Custo:** 300 edições sobre um pedido de 240 mil bytes, nas duas guardas mudadas, levaram 0,63 s com CRLF e 0,47 s com quebra simples.

## CI e testes
No head revisado, as 10 partes da suíte, a instalação, a conferência da catraca e as cinco specs de mutação do diff terminaram verdes; só `catraca (espera rótulo)` estava pendente. Aqui rodou `tests/test_portao_pelo_resultado.py` (4 testes, verdes), além do sorteio e das sondas locais.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas locais com texto de mentira. O comportamento do editor com CRLF vem do código e dos testes do autor; não o medi no editor. Não rodei varredura de segredo nem análise estática.
