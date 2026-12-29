---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-trocas-a
commit: 9489fd588973a8a977bce98e3b35b9814fbeb24f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, as 231 trocas de texto dos testes que falham quando o trecho some (E900.792, PR 1958)

**Veredito:** aprovado, sem achado.

afrouxamento real: não. O diff só toca nove módulos de teste e o fragmento do changelog; nenhum controle, asserção ou valor esperado saiu ou mudou, e a troca nova recusa mais casos (trecho ausente ou vazio) do que a anterior.

Diff lido: ec310651ee0971145502711511a7781c49158944..9489fd588973a8a977bce98e3b35b9814fbeb24f.

Gatilhos: nenhum da lista da R-SEGURANCA; o parecer é pedido porque todo PR fora da promoção exige os três, e `tests/test_catraca.py` é teste de controle.

- ci: 9489fd588973a8a977bce98e3b35b9814fbeb24f verde

## Achados

## Sondas

## O que foi conferido
- **A prova é a mesma:** comparei a árvore sintática dos nove módulos na base e no head, desfazendo as chamadas do apoio e tirando a linha do `import`. Os nove ficam iguais à base, com 231 trocas contadas: 81 em `tests/test_catraca.py`, 24 em `tests/test_forge_dono.py`, 19 em `tests/test_selo_e_entrega.py` e 107 nos outros seis.
- **Os três testes de controle:** as entradas de recusa e as de aceite seguem as mesmas, com o mesmo veredito esperado. Onde o esperado é "sem violação", a troca sem efeito passaria em silêncio; agora derruba o teste.
- **A falha do apoio não é engolida:** nenhuma chamada está, no próprio texto, dentro de um bloco que captura erro ou espera exceção, e nenhum dos nove módulos espera erro de asserção.
- **O nome não é encoberto:** o único uso do mesmo nome é um parâmetro em `tests/test_selo_e_entrega.py:2165`, anterior a este PR; esse método não chama o apoio.
- **O apoio** (`tests/trocar_texto.py:9-15`) não muda neste diff; foi revisto no PR 1947.

## CI e testes
No head revisado, as 10 partes da suíte, a instalação, a catraca e a mutação do diff terminaram verdes; só `bateria (espera parecer)` estava pendente. Aqui rodaram `tests/test_selo_paralelo.py` (36 testes) e `tests/test_etapa_do_brief.py` (89), verdes; os outros sete módulos são prova do CI.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do diff e comparação local da árvore sintática. A varredura de segredo não está instalada aqui; uma busca pelas formas comuns de chave nas linhas novas não achou nada. As trocas que o PR deixa como estavam ficaram fora deste parecer.
