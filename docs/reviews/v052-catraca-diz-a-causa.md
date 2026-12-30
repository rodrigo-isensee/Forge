---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-catraca-diz-a-causa
commit: 61c949db722c2e1681f1eb2612ba1d1893133c1b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, a catraca diz a causa da recusa (E900.931, PR 1983)

Lido: `c21712d9345f7c7fbe82cdf48d26b31984b73ab2..61c949db722c2e1681f1eb2612ba1d1893133c1b`, um commit, quatro arquivos.

## Achados
- A1 (recomendado) tests/catraca.py:192 · Se o byte inválido só existe na base (reproduzido com tests/test_x.py), o PR que já salvou o arquivo em UTF-8 segue recusado e lê "salve o arquivo em UTF-8 e envie de novo", que não resolve. A recusa já existia; falta o texto dizer a quem recorrer nesse caso.

## Parecer
**Aprovado**, com uma recomendação que não bloqueia.

afrouxamento real: não. Nenhum controle fica mais fraco: a lista de protegidos, as regras, a condição do rótulo e a da espera não mudam. As duas mudanças só escrevem texto em caminhos que já terminavam em rc 1.

- ci: 61c949db722c2e1681f1eb2612ba1d1893133c1b verde

Run 52635747059: as 10 partes da suíte, a instalação e a mutação da spec do diff verdes. A suíte e a mutação não foram refeitas aqui.

### Por que o que é barrado não muda
- O aviso da regra fora do título só nasce se há violação liberável com ID não declarado. A linha seguinte do código, igual à da base, põe essa mesma violação entre as que o rótulo não libera; por isso o aviso nunca sai junto de uma liberação ou de uma espera.
- O código de saída é calculado só pelas violações, sem os avisos.
- No arquivo fora do UTF-8, `ler` relança a mesma exceção com o nome do arquivo, e só a linha de comando a traduz, em rc 1, o mesmo que a exceção dava. O `bin/forge-abrir-pr`, que importa o `main`, segue recebendo a exceção.
- A catraca da base e a do head foram rodadas nos mesmos repositórios descartáveis, em cinco casos: custo junto de neutralidade, protegido com a marca de outra regra, protegido sem marca, mudança comum e regra consertada. O rc foi igual nos cinco, nenhuma linha sumiu, e a linha nova só apareceu nos dois primeiros.

### A mensagem
- As duas usam o formato das outras violações: o que houve, por quê e o que corrigir. A do UTF-8 traz o nome do arquivo, neutralizado, e não mostra o conteúdo; a do título não repete o título.
- Sem nada a declarar, o aviso não aparece: conferido na sonda da mudança comum e em `test_regra_declarada_nao_ganha_aviso`.
- A marca sugerida exclui as violações de custo e as que o rótulo não libera. Na sonda com custo e neutralidade juntos, ela trouxe só `R-NEUTRO`.
- A marca traz também as regras já declaradas entre as violadas, porque pôr só a que falta deixaria de declarar as outras. O teste põe no título o texto sugerido e confere que o rótulo libera.

### Testes e tamanho
- `tests.test_catraca_mensagens` rodado aqui no head: 9 testes, `OK`. Cada caso de recusa confere também o código de saída.
- A spec tem 11 mutantes, com teste de comportamento para cada guarda nova.
- São 38 linhas novas em `tests/catraca.py`, dentro do teto. O fragmento e o corpo do PR descrevem o diff, e o corpo já declara o limite do achado A1.
