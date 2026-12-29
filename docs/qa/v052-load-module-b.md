---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-load-module-b
commit: 355eca73abae308e690a8918c378fdf122de4cd2
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, mais 18 módulos de teste sem o load_module() (E900.842, PR 1968)

Aprovado. Os 18 módulos têm os mesmos testes na base e no head, carregam a ferramenta pelo apoio com os mesmos nomes de módulo, inclusive nos programas filhos, e nenhuma asserção mudou.

afrouxamento real: não. Só mudou a forma de carregar; a árvore sintática de cada módulo, e de cada programa filho, é igual à da base depois de desfeita a troca da carga, os identificadores dos testes são os mesmos e a suíte do CI passa no head.

- ci: 355eca73abae308e690a8918c378fdf122de4cd2 verde

Base da comparação: 0a45e792ed01b5346293be64dbd64cf1c968f9b2. Sem teste novo nem linha de guarda no diff: não se aplicam o vermelho antes do verde nem os mutantes.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E900.842: mesmo número de testes | coleta por módulo, base e head, sem executar | 18 módulos | passou: 1276 e 1276, mesmos identificadores |
| E900.842: os cinco que o autor só carregou | execução de cada módulo, um por vez | n/a | passou |
| E900.842: nenhuma asserção muda | árvore sintática de base e head com a carga normalizada | módulos e três programas filhos | passou: iguais |
| E900.842: módulo registrado e com o mesmo nome | `tests/test_apoio_carregar.py` e sonda em processo filho com `-I` | nome repetido, falha na execução, arquivo sem extensão | passou |
| E900.842: programas filhos | testes que criam os filhos, nos dois módulos | locale fora de UTF-8, escritor concorrente | passou |

## Cenários e resultado real

### Contagem por módulo (base e head iguais)
`evals.test_placar` 69; em `tests/test_…`: comparar 89, erros_no_brief 49, etapa_do_brief 89, forge_dono 121, forge_estado_briefs 13, forge_onde 32, forge_pareceres 250, forge_pesado 23, forge_run 23, forge_tamanho 74, forge_vigia 35, historico_hora 7, portao_diff_proprio 19, repo_codigo_brief 8, selo_e_entrega 241, selo_paralelo 36, sobreposicao_quadro 98.

### Execução aqui
| Módulo | Saída |
|---|---|
| test_apoio_carregar | `Ran 5 tests` · `OK` |
| test_erros_no_brief | `Ran 49 tests in 69.221s` · `OK` |
| test_etapa_do_brief | `Ran 89 tests in 154.538s` · `OK` |
| test_forge_tamanho | `Ran 74 tests in 14.935s` · `OK` |
| test_selo_e_entrega | `Ran 241 tests in 1056.661s` · `OK` |
| test_sobreposicao_quadro | `Ran 98 tests in 69.032s` · `OK` |

Filhos: `-k fora_do_utf8` em test_forge_pareceres, 3 testes, `OK`; três testes escolhidos por nome em test_selo_paralelo, `OK`. Os demais módulos ficam com a suíte do CI.

Na rodada de test_selo_e_entrega o sandbox informou um destino de rede barrado, sem o nome na saída; nada foi liberado e o módulo passou.

### Registro do módulo
Em processo filho, `bin/forge-check` e `bin/forge_pareceres.py` saem iguais pelas duas formas em nome, registro em `sys.modules`, arquivo, pacote, nome e origem do spec e tipo do carregador. Os três programas filhos acham o apoio pela pasta `tests/` do repositório da ferramenta carregada, e os testes que os criam conferem o código de saída.

### Carga
`cpu.stat` do cgroup, sem `cpu.pressure`: início usage_usec 384106828432, nr_throttled 925263, throttled_usec 569825018101; fim usage_usec 390049630898, nr_throttled 940005, throttled_usec 576605510021.
