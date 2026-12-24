---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-git-lido-sem-programa-da-copia
commit: 0a20ad882d541d11ae83aec133be30653bfb0ff9
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: `git_lido` sem programa da config da cópia (PR 1689, E1.3627, volta 4)

## Achados
- A5 (recomendado) bin/forge_pareceres.py:434 · segue aberto: o motivo do `fetch` se perde, e a Recusa diz só que o commit falta depois dele. O corpo do PR o deixa para fatia própria
- A9 (recomendado) bin/forge_pareceres.py:409 · a ida e volta pelo `os.fsdecode` não é exata em toda codificação: a do Big5 troca os bytes de poucos símbolos. Monte o `--config-env` em bytes (`split(b"\0")`), sem decodificar; a troca foi sondada e resolve

## Parecer
**Aprovado.** O A8 está fechado no que ele apontava: em Latin-1 o nome com acento e o nome com travessão voltam ao git com os bytes da config, e o `UnicodeEncodeError` não sobe mais.

**Por que o A9 não bloqueia.** O caso pede um locale Big5 e um nome gravado em bytes Big5 com um símbolo de código duplicado. Para esses poucos bytes o código anterior acertava e o novo erra; em troca, o novo acerta todo caractere gravado em UTF-8 que o anterior errava nesse locale. Não foi provada execução, e o critério é o mesmo que deixou o A8 como recomendado.

**Afrouxamento real: não.** O delta não tira guarda, `tests/config.json` não mudou e nenhum teste existente foi alterado.

## Revalidação
Delta lido, pelo `forge-check parecer delta`: `749a3d4ec8c83d944d8a6377935e91e6aa77fd6c..0a20ad882d541d11ae83aec133be30653bfb0ff9`.

| Pergunta do pedido | Resposta |
|---|---|
| O nome volta ao git com os mesmos bytes em qualquer codificação? | Em ASCII, UTF-8, Latin-1 e nas demais testadas, sim. Em Big5, Big5-HKSCS, CP932 e Johab, não para alguns símbolos (A9) |
| O `UnicodeEncodeError` ainda sobe? | Não: nenhuma exceção nas 28 codificações testadas |
| Algo além das duas linhas mudou? | No código, não. Fora dele: o fragmento, 2 testes com o apoio deles, 1 mutante novo e o trecho de um mutante antigo, que seguiu a linha mudada com a mesma troca |

### O que foi conferido
- Ida e volta de todo par de bytes sem NUL dentro do nome, com o decodificador do Python, em 28 codificações: 24 exatas; Big5, Big5-HKSCS, CP932 e Johab falham em alguns pares.
- Em Big5 e Big5-HKSCS, 55.168 nomes com um caractere não ASCII gravado em UTF-8: o código anterior errava todos, o novo não erra nenhum.
- O `git_lido` do head em cinco locales criados com o `localedef`: Latin-1, EUC-JP e GB18030 devolvem os bytes certos; Big5 e Big5-HKSCS trocam os do símbolo testado. Com o argumento montado em bytes, os cinco ficam certos. No código anterior, Latin-1 e EUC-JP subiam o `UnicodeEncodeError`.
- Os 2 testes novos e o `test_programas_zerados_pelo_nome`: verdes, com o git 2.53.0. O teste novo confere a codificação do processo filho, então não passa em vazio se o locale não for criado.
- CI do head (run 51483161854): suíte (10 partes), instalação e mutação verdes. No log da mutação, os 40 mutantes das quatro specs morreram, entre eles o que volta à leitura em UTF-8 fixo.

### O que não foi conferido
- O gancho da config não foi executado aqui: o git local é o 2.53.0.
- A queda dos 2 testes novos antes do conserto é relato do autor; o mutante que restaura a leitura antiga morre no CI.
- O `catraca` vermelho é da rodada 51483161748; na mais nova (51483199426) a conferência está verde e falta o rótulo do dono.

- ci: 0a20ad882d541d11ae83aec133be30653bfb0ff9 verde
