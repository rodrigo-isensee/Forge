---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-testes-lentos-placar
commit: 76f94bbab2c658f56be8d8918459409ba1d26407
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-02
---
# QA: v052, placar dos testes mais lentos (PR 2118, E900.1954)

- ci: 76f94bbab2c658f56be8d8918459409ba1d26407 verde
Lido em `gh pr checks 2118`: partes 1 a 10, `catraca`, verificações longas e mutação verdes; só o status `bateria (espera parecer)` pendente.

afrouxamento real: não. O diff tem um documento de engenharia e um fragmento de changelog; nenhum código, teste, asserção, invariante ou regra muda.

## Achados
- A1 (recomendado) docs/engineering/testes-mais-lentos.md:15 · "596 módulos fora da tabela" são 596 unidades comuns às cinco rodadas; módulos são 571. As somas e a mediana de 12% conferem com as 596 unidades: trocar a palavra.
- A2 (recomendado) docs/engineering/testes-mais-lentos.md:37 · o "perto de 15%" do review do PR 2064 é da família test_fechar* e test_mescla*, não do módulo test_fechar (também na linha 50). O review diz que o módulo sozinho não prova no CI: nomear a família.
- A3 (recomendado) docs/engineering/testes-mais-lentos.md:35 · nas linhas 35, 39 e 44, só as fatias rodadas em pool seguem no subprocesso; os casos em série vão por fork (texto do PR 2113). Dizer "as linhas em pool das fatias".

## Plano (obrigações do pedido; entrega só de documento)
Escopo: os números, a conta final e os motivos das unidades paradas. Fora: código, teste e medida local de tempo. Permissões e acessibilidade: não se aplicam.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CT-1 parte mais lenta, soma e faixa da tabela | duração dos 10 jobs de parte pela API, sete rodadas citadas | mínimo e máximo de cada rodada | passou |
| CT-2 medianas e percentuais | recálculo a partir de CT-1 | arredondamento | passou |
| CT-3 colunas "31/12" e "Hoje" das 20 unidades | linhas `forge-tempos` do registro dos 70 jobs | soma dos pedaços e maior pedaço | passou |
| CT-4 unidade 10 na rodada mais nova | registro da rodada 53281394659 | n/a | passou (21,5 s) |
| CT-5 módulos fora da tabela | soma nas seis rodadas citadas | unidades presentes nas cinco | somas passaram; o nome da contagem não (A1) |
| CT-6 conta final | 20 linhas da tabela | 10 feitas e 10 paradas, sem sobra | passou |
| CT-7 paradas contra o histórico do pedido | etapas E900.1564, 1674, 1682, 1696, 1714, 1805, 1818 e 1847; PR 2113 | piso de 15% | passou, com a ressalva A3 |
| CT-8 ganhos citados por PR | texto dos PRs, pareceres versionados e histórico | PR juntado na develop | passou, com a ressalva A2 |
| CT-9 sem mutação nem teste novo | registro do job de mutação do PR | diff sem spec | passou ("sem spec de mutação no diff") |

## Cenários e resultado real

| Rodada | Partes | Mais lenta, s | Menor, s | Soma, s | Unidades | Fora da tabela, s |
|---|---|---|---|---|---|---|
| 52959679379 | 10 | 659 | 292 | 4590 | 665 | 9176 |
| 52972915577 | 10 | 634 | 329 | 4731 | 669 | 9421 |
| 53273218932 | 10 | 560 | 330 | 4224 | 725 | 8940 |
| 53274964008 | 10 | 564 | 318 | 3969 | 725 | 8203 |
| 53274446757 | 10 | 477 | 297 | 3819 | 726 | 7782 |
| 53281394659 | 10 | 489 | 292 | 3793 | 726 | 7755 |
| 53271775263 | 10 | 535 | 292 | 3561 | 725 | 7157 |

- Medianas: parte mais lenta de 646,5 para 560 s (13%); soma de 4660,5 para 3969 s (15%); fora da tabela de 9299 para 8203 s (12%). Todas as partes concluídas com sucesso.
- As 20 linhas das colunas "31/12" e "Hoje" conferem, com os maiores pedaços das unidades 1, 2, 3, 6 e 17.
- Unidade 10: 208,1 s na mediana de "Hoje" e 21,5 s na rodada 53281394659.
- As duas rodadas de PR de "Hoje" têm a develop a58aeac4 no histórico; a rodada 53281394659 é o push na develop bc1dc22b, depois da junção do PR 2117.
- `python3 -m unittest tests.test_changelog`: 102 testes, OK. `forge-check docs --base develop`: rc=0.
- Suíte completa e mutação não rodaram nesta máquina; vale o CI do head. Vermelho antes do verde: não se aplica (nenhum teste novo).

## Sondas
- S1 · contagem dos itens fora da tabela por módulo e por unidade · espera: 596 módulos · obtido: 596 unidades e 571 módulos (A1)
- S2 · estados da tabela somados · espera: 10 feitas e 10 paradas · obtido: feitas 2, 3, 5, 7, 9, 10, 13, 14, 16 e 18; paradas 1, 4, 6, 8, 11, 12, 15, 17, 19 e 20
