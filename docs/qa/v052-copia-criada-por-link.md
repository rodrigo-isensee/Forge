---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-copia-criada-por-link
commit: a9254f1e1dfd4c5c698385787e988a1c64db4c37
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, etapa E900.1050 (PR 1992), revalidação do delta

Aprovado. Os dois achados da rodada anterior (head `ec5c5d51b`) estão resolvidos: a correção pedida pela recusa agora resolve com o mesmo brief, no disparo e na retomada; e a cópia cujos objetos não se conseguem examinar passou a ser recusada.

- ci: a9254f1e1dfd4c5c698385787e988a1c64db4c37 verde
<!-- gh pr checks 1992: suíte 10/10, mutação das duas specs do diff, catraca e instalação com pass; pendente só bateria (espera parecer). -->

afrouxamento real: não. Nas formas comparadas entre a base, o head anterior e o head novo, nada recusado antes passa a ser aceito; o head novo só recusa a mais. Nos testes, o delta acrescenta casos e atualiza o trecho de uma spec e a lista do mapa de testes.

## Critério → teste → resultado

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: cada forma de emprestar objetos é recusada | CT-01, CT-02, testes do autor | pasta por link, alternates | passou |
| CA-2: clone comum, worktree e alternates que não empresta são aceitos | CT-08 | hardlinks, arquivo vazio, comentário | passou |
| CA-3: mesmo resultado no disparo e na retomada | CT-01 a CT-08 | os dois eventos do hook | passou |
| CA-4: a correção pedida pela recusa resolve, com o mesmo brief | CT-09 | cópia recusada ainda ao lado | passou |
| CA-5: o que não se consegue examinar é recusado | CT-04 a CT-07, CT-11 | byte NUL, leitura que falha, fundura, tamanho do caminho | passou |
| CA-6: a pasta de objetos que some durante a leitura não recusa | CT-10 | criação e remoção em paralelo | passou |
| CA-7: a mensagem sai inteira no limite do hook | CT-12 | caminho e branch no maior tamanho | passou |

## Cenários e resultado real

Base `d3521e273`, head anterior `ec5c5d51b` e head `a9254f1e1`, em projetos descartáveis. Cada célula traz o código de saída do hook (0 aceita, 2 recusa), igual no disparo e na retomada.

| CT | Forma | Base | Anterior | Head |
|---|---|---|---|---|
| 01 | pasta de objetos por link; `clone --shared` | 0 | 2 | 2 |
| 02 | alternates não UTF-8, FIFO, linha longa demais, link em ciclo citado | 0 | 2 | 2 |
| 03 | byte NUL numa linha posterior do alternates | 0 | 2 | 2 |
| 04 | byte NUL no fim, no meio, ou sozinho | 0 | 0 | 2 |
| 05 | alternates que é pasta; `info` que é arquivo | 0 | 0 | 2 |
| 06 | pastas fundas demais dentro dos objetos | 0 | 0 | 2 |
| 07 | caminho de objeto acima do tamanho máximo do sistema | 0 | 0 | 2 |
| 08 | clone `--no-hardlinks`, clone com hardlinks, worktree, alternates vazio, byte NUL em comentário | 0 | 0 | 0 |

- CT-09: em 15 formas recusadas no brief com a cópia "já criada", a cópia foi renomeada e outra criada no mesmo caminho por `forge-copia clone`; o brief ficou idêntico, o disparo e a retomada passaram a dar 0 e a cópia recusada ficou guardada. No brief com a cópia "(novo)", a retomada passou a dar 0 em 3 formas. O comando precisa dos argumentos de sempre (`--branch`, `--papel`, `--origem`): sem `--origem`, a ferramenta recusa e diz o que falta.
- CT-10: enquanto outra linha de execução criava e apagava pastas de objetos, 6911 leituras sem recusa e sem erro; com `git commit` e `git gc --prune=now` em paralelo na própria cópia, 11818 leituras sem recusa e sem erro.
- CT-11, simulado no processo: leitura negada numa subpasta e pasta trocada por arquivo entre listar e ler dão recusa, com o erro registrado. A leitura negada não se reproduz no disco como root.
- CT-12: a maior mensagem de cada recusa tem 193 e 194 caracteres, dentro do limite de 200.

## Testes do autor

`python3 -m unittest tests.test_agentes_copia_por_link` no head: 20 testes, OK. Rodada como root.

```
vermelho: base=ec5c5d51b5cb head=a9254f1e1dfd módulos=test_agentes_copia_por_link (restrito por --modulos)
revertidos à base: changelog.d/v052-copia-criada-por-link.md, docs/qa/v052-copia-criada-por-link.md, docs/reviews/v052-copia-criada-por-link.md, docs/security/v052-copia-criada-por-link.md, hooks/agentes.py
contagem: não prova (passa na base)=12; prova (API ausente)=2; prova (asserção)=6
```

Entre as provas por asserção estão as dos dois achados anteriores: a correção que resolve com o mesmo brief e os objetos que não se examinam.

## Mutação

Não rodada localmente, por decisão do brief: vale a do CI (`mutação (specs do diff)`, pass nas duas specs). `bin/forge-mutante --cobertura --base ec5c5d51b`: a linha de condição que a ferramenta lista no delta de `hooks/agentes.py` tem mutante declarado.

## Fora do escopo desta passada

Acessibilidade e E2E: n/a, sem tela. O `forge-copia limpar` sobre a cópia renomeada não foi exercitado.
