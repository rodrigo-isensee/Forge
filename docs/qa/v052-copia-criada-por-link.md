---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-copia-criada-por-link
commit: ec5c5d51b5cbf03146f663206513b5722502d340
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 1
data: 2026-12-30
---
# QA: v052, etapa E900.1010 (PR 1992)

Aprovado: o hook recusa a cópia que lê objetos do git de outra pasta, no disparo e na retomada, e segue aceitando o clone comum, a worktree e a cópia que usa a base do `forge-copia`. Ficam um defeito médio (a saída indicada pela recusa não resolve sozinha) e um baixo, ambos para cartão.

- ci: ec5c5d51b5cbf03146f663206513b5722502d340 verde
<!-- gh pr checks 1992: suíte 10/10, mutação das duas specs do diff, catraca e instalação com pass; pendente só bateria (espera parecer). -->

afrouxamento real: não. O diff só acrescenta uma recusa em `hooks/agentes.py`; teste e specs são arquivos novos; a catraca passou. Nas formas sondadas, nada recusado na base passa a ser aceito no head.

## Achados

- A1 (recomendado) hooks/agentes.py:1054 · a saída indicada não resolve sozinha: criada outra cópia com forge-copia clone, o brief gerar volta a nomear a recusada como já criada, e o disparo recusa de novo. Só passou com o caminho trocado à mão no brief.
- A2 (recomendado) hooks/agentes.py:1037 · alternates com byte NUL no fim do caminho: realpath levanta ValueError, o hook libera, e o git lê os objetos da outra cópia. Só ocorre com o arquivo alterado de propósito; a base também aceita.

## Critério → teste → resultado

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: cada forma de emprestar objetos é recusada | CT-01 a CT-07 | link no topo, em pasta e em arquivo; alternates | passou |
| CA-2: clone comum, worktree e base da ferramenta aceitos | CT-08 a CT-12 | hardlinks, alternates para a base | passou |
| CA-3: mesmo resultado no disparo e na retomada | CT-01 a CT-12 | os dois eventos do hook | passou |
| CA-4: a correção pedida pela recusa resolve | CT-13 | cópia recusada ainda presente | falhou (A1) |
| CA-5: só conta como criada a cópia com objetos próprios ou da base | CT-14 | byte NUL no alternates | falhou (A2) |

## Cenários e resultado real

Base `d3521e273` e head `ec5c5d51b`, lado a lado, em projetos descartáveis. Cada número é o código de saída do hook (0 aceita, 2 recusa), no disparo e na retomada.

| CT | Forma | Base | Head |
|---|---|---|---|
| 01 | `.git/objects` por link | 0 e 0 | 2 e 2 |
| 02 | `objects/pack` por link | 0 e 0 | 2 e 2 |
| 03 | objeto solto por link | 0 e 0 | 2 e 2 |
| 04 | `clone --shared` | 0 e 0 | 2 e 2 |
| 05 | `clone --reference` de outra cópia | 0 e 0 | 2 e 2 |
| 06 | base da ferramenta e outra cópia no mesmo alternates | 0 e 0 | 2 e 2 |
| 07 | alternates entre aspas | 0 e 0 | 2 e 2 |
| 08 | clone `--no-hardlinks` | 0 e 0 | 0 e 0 |
| 09 | clone local com hardlinks | 0 e 0 | 0 e 0 |
| 10 | worktree | 0 e 0 | 0 e 0 |
| 11 | alternates para a base da ferramenta | 0 e 0 | 0 e 0 |
| 12 | alternates que passa por um link e chega à base (o git lê da base) | 0 e 0 | 0 e 0 |

- CT-11 em cópias reais: `objetos_de_fora` do head, só leitura, sobre as cópias de trabalho da máquina: 341 com alternates, 13 clones e 2 worktrees, nenhuma recusada. A cópia desta revisão, feita por `forge-copia clone`, lê da base e é aceita.
- CT-13 (A1), em projeto descartável, com a cópia do brief feita por `clone --shared`:
  1. disparo: saída 2, com `R-BRIEF: rode forge-check brief gerar --volta, sem retomar: a cópia ... usa objetos de outra pasta; crie outra com forge-copia clone`;
  2. `forge-check brief gerar --volta`: rc 1, sem parecer na ref, nada gerado;
  3. `forge-copia clone` de `p1-tech-lead-2`: rc 0;
  4. `forge-check brief gerar` depois disso: rc 0, com a linha `cópia só sua (já criada)` apontando a `p1-tech-lead` recusada e `sem criar outra`;
  5. caminho trocado à mão para a `-2` e brief selado de novo: disparo 0.
- CT-13, visto no código e não reproduzido: `gerar_volta`, em `bin/forge-check`, copia a seção `## Ler` do brief anterior, onde fica a linha da cópia; `copia_ja_criada` não olha a origem dos objetos.
- CT-13, não verificado: a saída por `forge-copia limpar` da cópia recusada; no descartável ele parou antes, sem ler os PRs da branch.
- Sugestão para o cartão de A1: a mensagem ou o `brief gerar` deixar de apontar a cópia recusada.
- CT-14 (A2): `objetos_de_fora` sai com `ValueError: lstat: embedded null character in path`; o hook dá saída 0 no disparo e na retomada; apagados os objetos da outra cópia, `git cat-file -p HEAD` na cópia sai com rc 128. Com o NUL numa linha posterior, o head recusa.

## Testes do autor

`python3 -m unittest tests.test_agentes_copia_por_link` no head: 16 testes, OK. Rodada como root.

```
vermelho: base=d3521e273d60 head=ec5c5d51b5cb módulos=test_agentes_copia_por_link (restrito por --modulos)
revertidos à base: changelog.d/v052-copia-criada-por-link.md, hooks/agentes.py
contagem: não prova (passa na base)=3; prova (API ausente)=9; prova (asserção)=4
```

As quatro provas por asserção são as recusas novas. As três que passam na base guardam o que já valia: clone comum, base da ferramenta e `.git` por link.

## Mutação

Não rodada localmente, por decisão do brief: vale a do CI (`mutação (specs do diff)`, pass nas duas specs). `bin/forge-mutante --cobertura --base d3521e273`: as oito linhas de condição que a ferramenta lista em `hooks/agentes.py` têm mutante declarado.

## Fora do escopo desta passada

Acessibilidade e E2E: n/a, sem tela. Arquivo de bug e linha em achados recorrentes não gravados: o brief limita esta etapa ao parecer.
