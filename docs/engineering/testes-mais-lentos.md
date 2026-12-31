# Os 20 testes mais lentos da suíte

Medida de 31/12/2026 nas anotações `forge-tempos` dos logs de duas rodadas verdes de PR (52959679379 e 52972915577, Python 3.12): mediana em segundos. O CI grava o tempo por unidade (módulo, classe ou teste), como o `scripts/suite-paralela.py` as divide, e não por teste; a causa saiu de uma amostra de testes de cada unidade, rodada à parte.

| # | Unidade | s | Causa | Estado |
| --- | --- | --- | --- | --- |
| 1 | `test_fechar_automatico` | 288 | processo filho: o `bash forge-fechar` inteiro em cada teste | a fazer |
| 2 | `test_hooks` (o que sobra do módulo) | 279 | processo filho (hooks) e espera de prazo | a fazer |
| 3 | `test_forge` | 267 | processo filho (`forge-check`, parte já sem recompilar) | a fazer |
| 4 | `test_testes_tocados` | 251 | processo filho (`forge-testes`) | a fazer |
| 5 | `test_volta_por_delta` | 231 | processo filho: `forge-check` recompilado em cada chamada | feito neste PR |
| 6 | `test_catraca` | 200 | processo filho (`catraca.py` e git) | a fazer |
| 7 | `test_forge_copia_varrer` | 197 | processo filho (`python3 -I forge-copia`) | a fazer |
| 8 | `test_sempre_atual` | 192 | processo filho (git) e espera de relógio (`time.sleep`) | a fazer |
| 9 | `test_forge_copia_deps` | 187 | processo filho (`python3 -I forge-copia`) | a fazer |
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

## O que este PR acelera
O `python3 bin/forge-check` compila o script (quase 15 mil linhas) em toda chamada. Os auxiliares de `test_volta_por_delta`, `test_selo_e_entrega` e `test_etapa_do_brief` passam a usar o lançador com bytecode em cache (`tests/apoio_forge_check_rapido.py`), também com `-I`. Os módulos que herdam esses auxiliares ganham junto (entre eles `test_conferencia_dois_pedidos`, na lista por classes). Nenhum teste mudou o que verifica; o script direto segue exercido pelos demais testes. Numa chamada curta, 0,49 s viraram 0,26 s nesta máquina; o ganho no CI se lê nas anotações de tempo da rodada deste PR.
