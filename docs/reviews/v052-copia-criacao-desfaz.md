---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-copia-criacao-desfaz
commit: 0463cbc284cde191867a02c1a6d3468ca0a8158e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, etapa E900.1239 (PR 2010, volta 3)

Delta lido, por `forge-check parecer delta`: de `c8f3ae82c112a1e9c0d1db3ff873cdadc7b56852` a `0463cbc284cde191867a02c1a6d3468ca0a8158e`, 5 arquivos (`bin/forge-copia`, três specs de mutantes e `tests/test_copia_criacao_desfaz.py`). O parecer anterior, aprovado, está no commit `0df35041b`.

## Achados
- A3 (recomendado) bin/forge-copia:379 · continua dos pareceres anteriores e não barra: destino com pastas intermediárias que não existiam; a parada tira só a última, e as de cima ficam, vazias. O corpo do PR declara isso; fica para a E900.1030.
- A5 (recomendado) bin/forge-copia:235 · do git 2.54 em diante, o hook declarado na config (`hook.<nome>.command`) para o post-checkout deixa de rodar na criação por worktree; só o arquivo da pasta de hooks roda. O corpo do PR declara isso; fica para a E900.1030.

## Parecer
Aprovado. O A4 fechou, e o delta não trouxe bloqueante.

afrouxamento real: não. Nenhuma recusa nem conferência ficou mais fraca. O hook do projeto volta a ser o de quem chamou, com o mesmo que recebia na `develop`, e o que reprova segue barrando a criação. O A5 só alcança um git mais novo que o usado aqui (2.53.0), e a fábrica não declara hook pela config.

**O A4.** Rodei a mesma criação com o `git worktree add` puro, com a ferramenta da `develop` e com a deste head, em repositório de mentira, com `core.hooksPath` na pasta relativa `.githooks` e um hook diferente em quem chama e na branch nova. Comparei o hook que rodou, os argumentos, a pasta, os arquivos, as variáveis `GIT_*`, o `HEAD` e o `git status` vistos por ele, e o índice da cópia:

| Chamada feita de | Hook que rodou nos três | Resultado |
|---|---|---|
| raiz do repositório | o de quem chamou | igual |
| subpasta | o de quem chamou | igual |
| outra worktree, com hook próprio | o dela | igual |
| repositório com checkout esparso | o de quem chamou | igual |
| repositório sem o arquivo do hook | nenhum | igual |

Com o hook que reprova, a `develop` sai 1 e deixa a pasta; este head sai 1 e não deixa nada, como o corpo do PR declara.

**A troca de `switch` por `read-tree` no teste existente.** Prova o mesmo momento e não enfraquece: o falso do git prende a criação depois que o comando que grava os arquivos terminou, e esse comando agora é o `read-tree`. As afirmações do teste não mudaram, e ele exige que o ponto seja alcançado: com o nome antigo, falharia em vez de passar sem provar. O `switch` continua no teste do clone, que ainda o usa. A parada durante o hook, momento novo, tem teste próprio.

**Os limites do corpo do PR** são aceitáveis: nenhum apaga o que não é desta chamada sem que o corpo o diga, e cada um diz o que sobra.

**Tamanho.** 140 adições e 10 remoções em `bin/forge-copia`: 150 linhas, no teto.

**Develop de hoje.** Trazer `8a868fa30419639c5442d002aaf29ddb0b61013c` não dá conflito (`git merge-tree`), e o que entrou nela não toca os arquivos da cópia.

**Provas**
- `python3 -m unittest -q tests.test_copia_criacao_desfaz`: 45 testes, OK.
- `python3 -m unittest -q tests.test_forge_copia.Worktree`: 5 testes, OK.
- CI deste head: suíte, instalação, mutação das specs do diff e catraca verdes; pendente só a bateria, que espera o parecer.
- Não rodado aqui: a suíte inteira e a mutação; valem as do CI.

- ci: 0463cbc284cde191867a02c1a6d3468ca0a8158e verde
