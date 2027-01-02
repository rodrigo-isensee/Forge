---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-doc-guarda-de-versao
commit: 024b96d3c15f2f97f38b27ac1bfa6cf9296568cf
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052, o manual diz onde a guarda de versão procura a prova (E900.1840, PR 2105)

## Achados
- A1 (recomendado) docs/hooks.md:21 · "vale o resultado mais grave" não diz a ordem. Pelo código (`GRAVIDADE_DO_CACHE`): em dia, versão não conferida, uma correção abaixo, atrasada. Sem ela, o leitor pode supor que o cache ilegível é o pior caso. Basta um parêntese com a ordem.
- A2 (recomendado) docs/hooks.md:21 · Lacuna anterior ao PR: o trecho diz que o cache `defasado` para esta versão termina com erro, mas uma só versão de correção abaixo passa com aviso (estado `correcao` de `ler_o_cache`). Dizer a exceção no mesmo trecho.

## Sondas

## Parecer
**Aprovado.** As frases novas dizem o que o código da develop faz. Os dois achados são de completude do texto e não pedem commit novo neste PR.

afrouxamento real: não. O diff só tem o manual e o fragmento do changelog; nenhum código, teste, regra ou trecho protegido muda, e a frase nova descreve uma procura que já existe.

- ci: 024b96d3c15f2f97f38b27ac1bfa6cf9296568cf verde

Run 53252241787, com as 10 partes da suíte e a instalação verdes; a catraca também.

### Cada frase contra o código
Conferência por leitura de `bin/forge-check`, igual no head e na develop; nada foi executado.

| O que o texto diz | O que o código faz | Confere |
|---|---|---|
| procura também nas cópias de estado, e não só ao lado do `.forge/versao` | `comparar_com_o_cache_do_projeto` junta `copias_de_estado(raiz)` e a pasta com o marcador | sim |
| na cópia principal do repositório | `raiz_principal(raiz)` está sempre na lista | sim |
| no clone em `<P>/.forge/wt/<x>`, com o `.forge/versao` ou o cache em `<P>`, na cópia principal de `<P>` | a mesma condição em `copias_de_estado`; soma `raiz_principal` de `<P>` | sim |
| soma-se a primeira pasta com `.forge/versao`, da raiz conferida para cima | `next(...)` sobre `raiz` e `raiz.parents`: para no primeiro marcador | sim |
| com mais de um cache, vale o resultado mais grave | `max` pela posição em `GRAVIDADE_DO_CACHE` | sim |

**Ordem de procura.** O código põe a cópia principal de `<P>` na frente da do repositório; o texto lista na ordem inversa, sem afirmar precedência. Não é erro: todos os caches existentes são lidos e o mais grave vale em qualquer ordem. A ordem só escolhe o texto do aviso quando dois empatam.

**Caso omitido.** Se o git de `<P>` não se lê, vale a própria `<P>`. É detalhe de falha, que o manual pode deixar para o código.

### Clareza e changelog
O texto se entende só pelo manual: "cópias de estado" é termo interno, mas a frase o explica logo depois dos dois-pontos. A inserção está no lugar certo, após a frase dos projetos e antes da do Forge. O parágrafo já era longo demais antes do PR.

O fragmento diz o mesmo, resumido: procura também nas cópias de estado e vale o mais grave. Não lista as pastas, o que é adequado a um changelog, e não contradiz o manual.
