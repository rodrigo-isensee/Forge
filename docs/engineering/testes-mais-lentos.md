# Os 20 testes mais lentos da suíte

Medida de 31/12/2026 nas anotações `forge-tempos` dos logs de duas rodadas verdes de PR (52959679379 e 52972915577, Python 3.12): mediana em segundos. O CI grava o tempo por unidade (módulo, classe ou teste), como o `scripts/suite-paralela.py` as divide, e não por teste; a causa saiu de uma amostra de testes de cada unidade, rodada à parte.

| # | Unidade | s | Causa | Estado |
| --- | --- | --- | --- | --- |
| 1 | `test_fechar_automatico` | 288 | processo filho: o `bash forge-fechar` inteiro em cada teste | a fazer |
| 2 | `test_hooks` (o que sobra do módulo) | 279 | processo filho (hooks) e espera de prazo | a fazer |
| 3 | `test_forge` | 267 | processo filho (`forge-check`, parte já sem recompilar) | a fazer |
| 4 | `test_testes_tocados` | 251 | processo filho (`forge-testes`) | a fazer |
| 5 | `test_volta_por_delta` | 231 | processo filho: `forge-check` recompilado em cada chamada | feito (corte 4: `fork`) |
| 6 | `test_catraca` | 200 | processo filho (`catraca.py` e git) | a fazer |
| 7 | `test_forge_copia_varrer` | 197 | processo filho (`python3 -I forge-copia`) | feito no corte 3 |
| 8 | `test_sempre_atual` | 192 | processo filho (git) e espera de relógio (`time.sleep`) | a fazer |
| 9 | `test_forge_copia_deps` | 187 | processo filho (`python3 -I forge-copia`) | feito no corte 3 |
| 10 | `test_hooks...test_donos_dos_heredocs_iguais_aos_da_base` | 186 | laço: mais de 4200 linhas contra o oráculo quadrático | a fazer |
| 11 | `test_hooks...test_fixtures_fatia_1` | 173 | laço de fixtures em lote, processo filho | a fazer |
| 12 | `test_promover_homolog` | 172 | processo filho (`promover-homolog.py`) | a fazer |
| 13 | `test_fechar` | 170 | processo filho (`bash forge-fechar`) | a fazer |
| 14 | `test_conformidade_verde` | 158 | processo filho (`python3 -I` dos hooks) | a fazer |
| 15 | `test_hooks...test_fixtures_fatia_4` | 156 | laço de fixtures em lote, processo filho | a fazer |
| 16 | `test_fechar_base_andou` | 155 | processo filho (`bash forge-fechar`) | a fazer |
| 17 | `test_hooks_volta_propriedades` | 153 | processo filho (`python3 -c` e bash) | a fazer |
| 18 | `test_fechar_diz_o_que_houve` | 151 | processo filho (`bash forge-fechar`) | a fazer |
| 19 | `test_fechar_limpar_clone` | 148 | processo filho (`bash forge-fechar`) | a fazer |
| 20 | `test_hooks...test_fixtures_fatia_2` | 139 | laço de fixtures em lote, processo filho | a fazer |

Montar o repositório de teste pesa pouco (0,4 a 2 s do `setUp`, contra 5 a 26 s por teste no `forge-fechar`): o tempo está no programa testado.

## Corte 1: o forge-check em cache
O `python3 bin/forge-check` compila o script (quase 15 mil linhas) em toda chamada. Os auxiliares de `test_volta_por_delta` (até o corte 4), `test_selo_e_entrega` e `test_etapa_do_brief` passam a usar o lançador com bytecode em cache (`tests/apoio_forge_check_rapido.py`), também com `-I`. Os módulos que herdam esses auxiliares ganham junto (entre eles `test_conferencia_dois_pedidos`, na lista por classes). Nenhum teste mudou o que verifica; o script direto segue exercido pelos demais testes. Numa chamada curta, 0,49 s viraram 0,26 s nesta máquina; o ganho no CI se lê nas anotações de tempo da rodada deste PR.

## Corte 2: a divisão das partes (31/12/2026)
A tabela acima é a medida anterior a este corte. `tests/pesos-d4.json` foi refeito com `scripts/pesos-do-ci.py` (20 execuções da `develop`, 11 conjuntos completos de pernas): de 521 para 695 unidades com peso. Três unidades passaram de 225 s, o limite de `tests/test_pesos_teto.py`, e foram divididas por chave nos pesos, sem mudar teste: `test_fechar_automatico` (12 testes em unidades próprias), o que sobra de `test_forge` (3 classes) e o que sobra de `test_hooks` (8 testes). O peso de cada pedaço é o medido no CI repartido pela proporção de uma rodada local; a próxima regeneração o troca pelo medido.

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

O próximo corte é `test_catraca`, a maior unidade que resta (224 s na média, 260 s numa rodada), a 1 s do limite de 225 s.

## Corte 3: os dois módulos do forge-copia
O filho deixa de recompilar o `forge-copia` a cada chamada (`tests/apoio_forge_copia_rapido.py`: bytecode em pasta temporária, só para o script de bytes iguais) e o preparo da espera roda uma vez por classe, devolvido no mesmo caminho a cada teste. Mesmos testes e asserções. Antes, nas anotações do CI: 197 s (`test_forge_copia_varrer`) e 187 s (`test_forge_copia_deps`); o depois se lê nas anotações de tempo da rodada deste PR.

## Corte 4: a volta por delta num fork
O auxiliar de `test_volta_por_delta` roda o `forge-check` num `fork` do processo do teste (`tests/apoio_forge_check_fork.py`): sem a partida do interpretador, as importações e as expressões regulares em cada chamada. Mesmos 118 testes e asserções. Medido em quatro rodadas alternadas, base e mudança, numa máquina de 4 CPUs estrangulada: 65,0 s de CPU dos processos filhos antes e 47,3 s depois, 27% menos. O tempo de parede variou demais com a carga para servir sozinho, e a rodada de CI comparada (59,0 s contra 60,9 s, numa parte só) não confirma nem nega o ganho. O ajuste posterior do filho (partir sem módulo nem `sys.path` do pai e rodar a limpeza do script) não mudou a CPU além da variação entre rodadas: 42,2 s antes e 42,7 s depois, em duas rodadas de cada.
