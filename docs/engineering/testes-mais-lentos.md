# Os 20 testes mais lentos da suíte

Placar de 02/01/2027 (cartão TESTES-20-MAIS-LENTOS): **10 feitas, 10 paradas, 0 em PR, 0 a fazer**.

## A métrica do cartão

Duração dos 10 jobs `suíte (python 3.12, parte N/10)`, do início ao fim do job (com o preparo).

| Medida | 31/12 (52959679379 e 52972915577) | Hoje (53273218932, 53274964008 e 53274446757) | Mediana | Com o PR 2117 (53281394659) |
| --- | --- | --- | --- | --- |
| Parte mais lenta, s | 659 e 634 | 560, 564 e 477 | 647 para 560 (13% a menos) | 489 |
| Soma das 10 partes, s | 4590 e 4731 | 4224, 3969 e 3819 | 4661 para 3969 (15% a menos) | 3793 |
| Faixa das partes, s | 292 a 659 e 329 a 634 | 330 a 560, 318 a 564 e 297 a 477 | | 292 a 489 |

**A máquina do CI varia e o ganho não se isola.** As 596 unidades fora da tabela (de 571 módulos), presentes nas cinco rodadas da tabela, somam 9176 e 9421 s em 31/12 e 8940, 8203 e 7782 s hoje (mediana 12% menor); numa sexta rodada (53271775263) somam 7157 s. Parte delas também ganhou com os cortes (apoios em comum), então a queda de 15% na soma não se atribui toda ao trabalho nem toda à máquina. A suíte também cresceu (de 665 e 669 para 725 e 726 unidades), e 23 das 60 a mais vêm da divisão de módulos nos pesos.

A rodada 53281394659 é o push na `develop` (bc1dc22b) já com o PR 2117. É uma rodada só: não entra nas medianas, e a diferença para as de antes não se atribui ao PR.

## Placar por unidade

Medianas em segundos das anotações `forge-tempos` (onde o GitHub não as tinha, as mesmas linhas no registro do job): "31/12" nas duas rodadas de 31/12, "hoje" nas três de hoje. Hoje são uma rodada de push na `develop` (a58aeac4) e duas de PR com ela dentro (PRs 2116 e 2115, com o diff deles). Nas unidades divididas depois de 31/12, o número é a soma dos pedaços, com o maior pedaço entre parênteses. O "ganho medido" é o da etapa, em processador (CPU) salvo aviso; a coluna do CI varia com a máquina e não o substitui.

| # | Unidade | 31/12 | Hoje | Estado | PR ou etapa, e ganho medido |
| --- | --- | --- | --- | --- | --- |
| 1 | `test_fechar_automatico` | 288 | 241 (147) | parada | E900.1818: uns 10% estimados. Antes disso, o PR 2064 já o tinha tocado (343 para 299 s no CI, uma rodada de cada) |
| 2 | `test_hooks` (o resto do módulo) | 1138 (279) | 1002 (192) | feita | PR 2113: 29% (721,7 para 515,3 s) |
| 3 | `test_forge` | 659 (267) | 541 (139) | feita | PR 2107: 21% (372,9 para 295,4 s) |
| 4 | `test_testes_tocados` | 251 | 224 | parada | E900.1847: 10,4% |
| 5 | `test_volta_por_delta` | 231 | 48 | feita | PR 2046 (corte 1) e PR 2088 (corte 4: 27%) |
| 6 | `test_catraca` | 310 (200) | 338 (222) | parada | E900.1564: 6,5%; E900.1714: 7,0% |
| 7 | `test_forge_copia_varrer` | 197 | 250 | feita | PR 2060 (corte 3); **ganho não confirmado no CI** (136 s na rodada do PR, 250 s hoje) |
| 8 | `test_sempre_atual` | 192 | 268 | parada | E900.1674: 3,2% |
| 9 | `test_forge_copia_deps` | 187 | 70 | feita | PR 2060 (corte 3): de 187 s para 172 s na rodada do PR; 70 s hoje, sem a causa toda isolada |
| 10 | `test_hooks...test_donos_dos_heredocs_iguais_aos_da_base` | 186 | 208 | feita | PR 2117: 82% (87,61 para 15,58 s de CPU, nas mesmas 4431 linhas); 21,5 s na rodada 53281394659 da `develop` (a coluna "Hoje" é de antes da junção) |
| 11 | `test_hooks...test_fixtures_fatia_1` | 173 | 180 | parada | o code review do PR 2113 pediu que as linhas em pool das fatias sigam no subprocesso real, que é quem acusa import esquecido; acelerar tiraria prova |
| 12 | `test_promover_homolog` | 172 | 133 | parada | E900.1682: ganho previsto perto do piso de 15%; a medição foi recusada (R-VERIFY) e não foi refeita |
| 13 | `test_fechar` | 170 | 177 | feita | PR 2064: perto de 15% no CI pela conta do review, na família `test_fechar*` e `test_mescla*` somada (o módulo sozinho não prova); as medianas de hoje não o mostram |
| 14 | `test_conformidade_verde` | 158 | 135 | feita | PR 2099: 34% a 37% (42% no relógio) |
| 15 | `test_hooks...test_fixtures_fatia_4` | 156 | 190 | parada | o code review do PR 2113 pediu que as linhas em pool das fatias sigam no subprocesso real, que é quem acusa import esquecido; acelerar tiraria prova |
| 16 | `test_fechar_base_andou` | 155 | 71 | feita | PR 2100: 16,8% (22% no relógio) |
| 17 | `test_hooks_volta_propriedades` | 223 (153) | 238 (136) | parada | E900.1805: 10,1%; cerca de 80% do tempo são testes de orçamento, que gastam CPU de propósito |
| 18 | `test_fechar_diz_o_que_houve` | 151 | 94 | feita | PR 2091: 15% a 22% |
| 19 | `test_fechar_limpar_clone` | 148 | 78 | parada | E900.1696: 10,3%; a queda no CI não teve a causa isolada |
| 20 | `test_hooks...test_fixtures_fatia_2` | 139 | 110 | parada | o code review do PR 2113 pediu que as linhas em pool das fatias sigam no subprocesso real, que é quem acusa import esquecido; acelerar tiraria prova |

## Fecho do cartão

- **Conta final:** dos 20, 10 feitas e 10 paradas; nenhuma em PR nem a fazer.
- **Ressalva da unidade 7:** fica como feita, mas o ganho não está confirmado no CI (136 s na rodada do PR 2060, 250 s na mediana de 02/01).
- **Ressalva da unidade 13:** fica como feita (perto de 15% no CI pela conta do review do PR 2064, na família `test_fechar*` e `test_mescla*`), mas as medianas de 02/01 não mostram o ganho.
- **Passo seguinte:** os pesos das partes foram refeitos em 02/01 (seção abaixo); falta medir no CI.

## Pesos de 02/01: quatro unidades divididas por classe

`tests/pesos-d4.json` foi refeito com `scripts/pesos-do-ci.py`. Quatro unidades passaram de 225 s e foram divididas por classe nos pesos, sem mudar teste. O peso de cada pedaço é o medido no CI repartido pela proporção do tempo de cada classe numa rodada local; a soma dos pedaços é o medido.

| Unidade | Antes, s | Classes em unidade própria (peso, s) | O que sobra, s |
| --- | --- | --- | --- |
| `test_catraca` | 282,1 | `TestesAfrouxados` 25,2; `Protegidos` 19,3; `PoliticaDeConformidade` 17,7; `ListaFechadaSoDiminui` 14,2; `MutanteRemovido` 12,3; `AceitePedeRotulo` 12,0 | 181,4 |
| `test_forge_copia_varrer` | 246,6 | `Apagar` 45,8; `Entregues` 40,7 | 160,1 |
| `test_hooks` | 237,3 | `Hooks` (os testes sem chave própria) 182,1 | 55,2 |
| `test_testes_tocados` | 228,6 | `Vermelho` 59,1; `MapaCobreImportacaoEVarredura` 45,4 | 124,1 |

Em `test_catraca`, `Pareceres` e `ParecerReprovadoBarraSempre` ficam no módulo: como segunda unidade do mesmo processo, no CI, elas reprovam (o `tearDownModule` devolve `GITHUB_ACTIONS` ao ambiente).

Previsto por simulação, em 10 partes, sem o preparo do job. Não é medida do CI.

| Rodada | Parte mais lenta, s (pesos anteriores e estes) | Soma das partes, s | Faixa das partes, s |
| --- | --- | --- | --- |
| 53281394659 | 457 e 317 | 3562 e 3167 | 273 a 457 e 317 a 317 |
| 53273218932 | 533 e 426 | 4038 e 3979 | 313 a 533 e 375 a 426 |

A rodada 53281394659 sai com partes iguais: é um ajuste à própria medida, e a 53273218932 é a referência mais próxima do que esperar.

## Causa e medida de 31/12

Na medida de 31/12, o tempo estava no programa testado, não na montagem do repositório de teste (0,4 a 2 s do `setUp`, contra 5 a 26 s por teste no `forge-fechar`): processos filhos na maior parte das unidades, laço nas unidades 10, 11, 15 e 20 e espera de relógio nas unidades 2 e 8. O CI grava o tempo por unidade (módulo, classe ou teste), como o `scripts/suite-paralela.py` as divide, e não por teste.

## Corte 1: o forge-check em cache
O `python3 bin/forge-check` compila o script (quase 15 mil linhas) em toda chamada. Os auxiliares de `test_volta_por_delta` (até o corte 4), `test_selo_e_entrega` e `test_etapa_do_brief` passam a usar o lançador com bytecode em cache (`tests/apoio_forge_check_rapido.py`), também com `-I`. Os módulos que herdam esses auxiliares ganham junto (entre eles `test_conferencia_dois_pedidos`, na lista por classes). Nenhum teste mudou o que verifica; o script direto segue exercido pelos demais testes. Numa chamada curta, 0,49 s viraram 0,26 s nesta máquina; o ganho no CI se lê nas anotações de tempo da rodada deste PR.

## Corte 2: a divisão das partes (31/12/2026)
A coluna 31/12 da tabela acima é a medida anterior a este corte. `tests/pesos-d4.json` foi refeito com `scripts/pesos-do-ci.py` (20 execuções da `develop`, 11 conjuntos completos de pernas): de 521 para 695 unidades com peso. Três unidades passaram de 225 s, o limite de `tests/test_pesos_teto.py`, e foram divididas por chave nos pesos, sem mudar teste: `test_fechar_automatico` (12 testes em unidades próprias), o que sobra de `test_forge` (3 classes) e o que sobra de `test_hooks` (8 testes). O peso de cada pedaço é o medido no CI repartido pela proporção de uma rodada local; a próxima regeneração o troca pelo medido.

Simulação do processo mais lento da rodada, em segundos, com a árvore de hoje e os tempos por unidade de três rodadas verdes (sem o preparo do job):

| Rodada | PR, 10 partes: antes e depois | Diário, 5 partes: antes e depois |
| --- | --- | --- |
| 52984781999 | 832 e 425 | 932 e 778 |
| 52997920104 | 610 e 396 | 794 e 684 |
| 52996208234 | 699 e 420 | 888 e 784 |

Processo mais lento de cada parte na rodada 52984781999:
- PR, antes: 832, 463, 399, 395, 374, 296, 312, 438, 315 e 410; depois: 381, 425, 375, 339, 342, 361, 324, 390, 407 e 362.
- Diário, antes: 932, 810, 823, 689 e 740; depois: 727, 778, 750, 686 e 717.

A folga do Diário contra o prazo de 1020 s é menor que a do PR: a máquina varia entre rodadas, e a soma da suíte dividida por 5 partes de 4 processos já passa de 620 s. Medido no CI, numa rodada só: a parte mais lenta foi de 682 s (PR 2046, run 52984781999) para 484 s (run 53009707997).

Depois deste corte, a maior unidade que restava era `test_catraca`; os dois cortes tentados nela pararam abaixo de 15% (placar acima).

## Corte 3: os dois módulos do forge-copia
O filho deixa de recompilar o `forge-copia` a cada chamada (`tests/apoio_forge_copia_rapido.py`: bytecode em pasta temporária, só para o script de bytes iguais) e o preparo da espera roda uma vez por classe, devolvido no mesmo caminho a cada teste. Mesmos testes e asserções. Antes, nas anotações do CI: 197 s (`test_forge_copia_varrer`) e 187 s (`test_forge_copia_deps`); o depois se lê nas anotações de tempo da rodada deste PR.

## Corte 4: a volta por delta num fork
O auxiliar de `test_volta_por_delta` roda o `forge-check` num `fork` do processo do teste (`tests/apoio_forge_check_fork.py`): sem a partida do interpretador, as importações e as expressões regulares em cada chamada. Mesmos 118 testes e asserções. Medido em quatro rodadas alternadas, base e mudança, numa máquina de 4 CPUs estrangulada: 65,0 s de CPU dos processos filhos antes e 47,3 s depois, 27% menos. O tempo de parede variou demais com a carga para servir sozinho, e a rodada de CI comparada (59,0 s contra 60,9 s, numa parte só) não confirma nem nega o ganho. O ajuste posterior do filho (partir sem módulo nem `sys.path` do pai e rodar a limpeza do script) não mudou a CPU além da variação entre rodadas: 42,2 s antes e 42,7 s depois, em duas rodadas de cada.
