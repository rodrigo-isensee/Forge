---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-segundo-plano-pasta-de-config
commit: c000024d205152b5fbf0c0d203c055480445c7db
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049-segundo-plano-pasta-de-config

Gatilhos: hook da fábrica (controle de processo, R-TETO)

afrouxamento real: não. Motivo: em todos os casos comparados, o que a base recusava continua recusado; a única diferença para a base é uma recusa a mais, com a pasta absoluta e sem link.

Revalidação por delta (`ba5ac449a` a `c000024d2`): `hooks/segundo_plano.py`, o teste e a spec de mutação dele.

## Achados

## Sondas

## Detalhe dos achados
**A1 da rodada anterior: fechado.** `hooks/segundo_plano.py:46` devolve só a pasta de sempre quando o valor não é absoluto, antes de resolver o caminho. A sonda S1 da rodada anterior, repetida com o hook lançado como script e o diretório atual apagado, deu saída 2 com R-TETO no head, igual à base 8eb3ce531; no commit anterior à correção, deu saída 0 com dúvida `interno`.

Nenhum achado novo no delta.

## Respostas do brief
- **Recusas preservadas:** sim. Base e head comparados em 20 valores da variável (ausente, vazio, relativos, com `..`, link, absoluto válido, inexistente, raiz, longo, fora de UTF-8, com quebra de linha), com o diretório atual existente e apagado, e com o transcript na pasta de sempre e na da variável. Com o transcript na pasta de sempre, as 40 combinações recusam no head.
- **Pasta de configuração e o que o vigiado grava:** a variável só acrescenta uma pasta, nunca tira a de sempre, e o arquivo lido vem do evento, não dela. As exigências de sessão, agente, nível e link são as mesmas nas duas (`hooks/segundo_plano.py:51-66`).

## Provas
- CI do head no PR 1728: suíte (10 partes), mutação das três specs do diff, instalação e catraca verdes; nada pendente nem vermelho.
- `tests/test_hook_segundo_plano.py` rodado no clone: 45 testes verdes. O teste novo cobre a variável ausente, vazia e relativa com o diretório atual apagado, e a guarda tem mutante próprio em `tests/mutantes/v049-segundo-plano-pasta-de-config.json`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do diff e comparação local em pastas temporárias; não houve sessão real com a variável.
