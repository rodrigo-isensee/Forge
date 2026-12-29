---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-copia-base-em-uso
commit: 1e9124a9a1797ba5945e9f8152f3890e9cbd8d22
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, E900.834 (PR 1961, revalidação)

**Veredito:** aprovado, sem achado aberto. A1, A2 e A3 estão resolvidos, e nenhum caso que o `--desligar` recusava passou a apagar a base.

Gatilhos: nenhum da lista da R-SEGURANCA.

afrouxamento real: não. A recusa continua antes do único trecho que apaga, com a mesma decisão nos mesmos casos; mudam o jeito de percorrer as pastas e o texto da recusa. Nenhuma guarda, trava ou asserção de teste sai, e os mutantes que mudaram seguem o código novo na mesma guarda.

- ci: 1e9124a9a1797ba5945e9f8152f3890e9cbd8d22 verde

Delta lido: `9a2dba11d..1e9124a9a`; no domínio, só `bin/forge-copia`. Lidos também o teste e as três specs de mutação do PR.

## Achados

## Sondas

## Detalhe dos achados
- **A1: resolvido** (`bin/forge-copia:2757-2780`). Cada pasta é lida uma vez na procura toda. Com cópias que se citam entre si, 8 dão 9 leituras (eram 109610) e 60 dão 61, em menos de 0,1 s. A corrente em linha com 1500 pastas também termina, em cerca de 4 s, e acha a base no fim dela; antes saía por erro de recursão.
- **A2: resolvido** (`bin/forge-copia:2793` e `:2802`). O nome com quebra de linha, retorno de carro, código de terminal e separador de linha Unicode, com FIFO no alternates ou com o `.git` fora da forma, sai numa linha só e sem caractere de controle. No código anterior, usado de controle, a mesma sonda dá quatro linhas.
- **A3: resolvido** (`bin/forge-copia:2740`). A receita diz para rodar os comandos `git -C` dentro do sandbox, nunca no terminal de fora, e diz por quê.

## O que foi conferido
- **A memória entre cópias não esconde dependente:** ela guarda só o que cada pasta cita, não a conclusão (`bin/forge-copia:2775-2776`), e a leitura que falha não é guardada: o erro sobe de novo em cada cópia que passa por ali, e todas contam como dependentes.
- **Antes e agora, lado a lado:** 1500 arranjos ao acaso de 1 a 5 cópias, com ciclo, caminho relativo, linha vazia, comentário, aspas, byte nulo, byte fora de UTF-8, pasta ausente e a própria base. Em 870 havia dependente; a lista das cópias que seguram a base foi igual nos 1500.
- **Base já ausente:** a recusa continua, e só o texto muda (`bin/forge-copia:2732`).

## CI e testes
No head revisado, a suíte em 10 partes, a instalação, a catraca e as três specs de mutação do diff estão verdes; só o check que espera o parecer está pendente. Aqui rodaram só `tests/test_copia_base_em_uso.py` (16 testes, OK) e as sondas acima, com a pasta das cópias, a pasta de estado e a base descartáveis, fixadas antes de carregar o código: a pasta real das cópias não foi lida.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas locais.
