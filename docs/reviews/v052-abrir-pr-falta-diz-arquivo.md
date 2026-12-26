---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-abrir-pr-falta-diz-arquivo
commit: 5768fca3eabb837792967d3c959d1103ba634c96
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052 E900.299, a falta do `forge-abrir-pr` diz o arquivo (PR 1789)

## Achados
- A1 (recomendado) bin/forge-abrir-pr:116 · a lista corta em 5 sem dizer que há mais: reproduzido com 5 PNG e 1 texto latin-1 no diff, a falta cita só os 5 PNG. O `conferir_conflito` do mesmo arquivo já acrescenta `(e mais N)`; usar a mesma forma.

## Parecer
Aprovado. Afrouxamento real: não.

- **A falta diz o arquivo certo, sem duplicar a leitura do diff?** Sim. A lista de nomes é a que o `main` já leu por `nomes_do_intervalo`, passada adiante; o conteúdo só é lido de novo depois que a catraca quebrou, no HEAD e no merge-base, pelo `git` do `forge-check`. O arquivo UTF-8 do mesmo diff não é citado e o apagado, que só existe no merge-base, é. O binário citado também é causa: um diff com um PNG como único conteúdo fora do UTF-8 já produz a falta.
- **O que é aceito ou recusado continua igual?** Sim. A mudança fica dentro do `except UnicodeDecodeError`, que segue devolvendo sempre uma falta, com ou sem arquivo achado; os outros caminhos de `rodar_catraca` não mudam e `tests/catraca.py` está fora do diff.
- **Outro erro de leitura segue com a mensagem de hoje?** Sim. Nome fora do UTF-8 com conteúdo legível sai com o texto anterior, sem sufixo (reproduzido); o erro de git da catraca não passa por este ramo.

Nome citado sai escapado por `mostrar`, como nas outras faltas. Tamanho: 16 linhas acrescentadas em código, um comportamento só. A forma sem arquivo achado e o corte em 5 têm teste e mutante declarado em `tests/mutantes/v052-abrir-pr-falta-diz-arquivo.json`.

Conferido aqui: a classe `FaltaForaDoUtf8` (5 testes, OK) e 4 sondas em repositório temporário (só PNG; 5 PNG e 1 latin-1; nome fora do UTF-8; nome e conteúdo fora do UTF-8), todas com código 1 e sem chamada ao `gh`. Suíte e mutação do diff: pelo CI.

- ci: 5768fca3eabb837792967d3c959d1103ba634c96 verde
