---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-arquivar-provas-protecao
commit: 88493b2d2630a1270d3d0c6f2fcfc5494d87f01a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: v052, a guarda da parte arquivada do registro (E900.1399, PR 2025, volta 1)

## Sondas

## Parecer
**Aprovado.** Os dois achados do review anterior fecharam, e a conta das linhas protegidas passou a existir num lugar só. Nenhum achado novo.

afrouxamento real: não. Contra a `develop`, toda linha que a guarda contava continua contada com a mesma chave; a volta só acrescenta uma segunda leitura e a forma da referência. Uma diferença que recusava antes ainda recusa.

O rótulo é pedido porque o PR muda um arquivo de controle, não porque afrouxe.

- ci: 88493b2d2630a1270d3d0c6f2fcfc5494d87f01a verde

### Delta lido
De ed7a5c10146b5ee7b5d2daa72f5aefa6b4ab5f9b até o commit revisado, pelo `forge-check parecer delta`: `hooks/conformidade.py`, `docs/hooks.md`, `tests/test_partes_protegidas.py` e três specs de mutação. O que veio da `develop` ficou fora.

### Achados do review anterior
| Achado | Situação | Como fechou |
|---|---|---|
| A1, `hooks/conformidade.py:1848`, outros separadores de linha | fechado | a segunda leitura junta com LF o `splitlines()` do texto, a quebra dos leitores; o teste gera um caso por separador, no pedido e na parte, para escrever e para tirar |
| A2, `hooks/conformidade.py:65`, pedido CRLF com a referência | fechado | a forma da referência para antes do CR ou do LF; o teste passa a escrita idêntica e a que só anota, e recusa a referência forjada |

### A conta num lugar só
- `linhas_da_forma` é a única função que conta as linhas de uma forma. `linhas_de_portao` (linha acrescentada) e `linhas_protegidas` (linha tirada) só a chamam, cada uma com a sua forma.
- A busca no hook não acha outra contagem dessas duas formas. A decisão do dono segue com o predicado próprio, que já lia pelo `splitlines()` e não mudou.
- O `arquivar-historico` do `forge-check` usa a forma protegida do hook para saber o que fica no pedido. A mudança só alcança ali o fim da linha de referência, que continua coberta.

### Por que nenhuma recusa da `develop` some
- **Primeira leitura:** é a da `develop`, sobre o texto como está. A forma nova entra como alternativa no fim da expressão, então não toma o lugar das antigas.
- **Segunda leitura:** tem chave própria. Uma linha que some numa leitura não é compensada pela que nasce na outra.
- **Contra o envio anterior:** a referência deixou de incluir o CR do fim. É a correção do A2: some só a recusa por diferença de CR no fim da linha. Conteúdo depois de um CR no meio continua visto pela segunda leitura.

### Testes e mutantes
- `tests/test_partes_protegidas.py` e `tests/test_portao_pelo_resultado.py`: 16 testes verdes aqui.
- As duas guardas novas têm mutante declarado (M1278A e M1278B), e os da leitura anterior acompanham o texto novo. As oito specs do diff estão verdes no CI; não as rodei aqui.
- A isenção declarada na spec é correta: a condição mudou de função, e dois mutantes a provam no lugar novo.
- Tamanho: 73 linhas de código num arquivo, dentro do teto.

### Limite desta revisão
Uma comparação sorteada entre a `develop`, o envio anterior e este head foi preparada e não rodou: o hook recusou o comando, e não a refiz por outro caminho. A conclusão sobre afrouxamento vem da leitura acima e dos testes; os números sorteados do texto do PR são do autor, não conferidos aqui.
