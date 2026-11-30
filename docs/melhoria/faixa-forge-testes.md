# Faixa `bin/forge-testes`: conferência dos 4 cartões (29/11, v048 E14.341)

Conferido na `develop` de 29/11 (`31ddb406`), com `git log --grep`, `gh pr list --state all --search` e o código de `bin/forge-testes`.

| Fila | Cartão | Situação na develop | Prova |
|---|---|---|---|
| 1/4 | AFETADOS-LOCAIS | Em parte. A metade AFETADOS-FORGE-TESTES (o `--afetados` virava a suíte inteira quando o diff tocava `bin/forge-testes`) entrou: acima de 1.000 testes, o `--afetados` roda só a catraca, o teste de custo e os testes do arquivo mudado. Faltava o plano padrão (`--listar`, o sem opção e o `forge-mutante`), que mandava a suíte inteira sempre que o diff trazia um módulo de teste. A lista dos rápidos levada ao `forge-check pronto` continua pendente. | #960 (`9e1df7c5`, E9.1 e E9.2); este PR para o plano padrão |
| 2/4 | VERMELHO-POR-CLASSE | Pendente: `--vermelho` recusa `-k` e o `--modulos` só aceita módulo. A parte juntada VERMELHO-TESTS-EVALS (módulo de pacote) entrou. | #970 (`4222d7ee`) para a parte juntada |
| 3/4 | VERMELHO-ERRO-NA-BASE | Feito (30/11, E14.701): o teste que cai na base por exceção em tempo de execução no próprio teste é `prova (exceção)`; o erro de carga (import, sintaxe) e o do módulo ou do setup seguem `sem veredito`. | branch `melhoria/v048-vermelho-erro-na-base` |
| 4/4 | FORGE-TESTES-MAPA-WORKFLOWS | Pendente: `.github/workflows/ci.yml` dá `suíte completa (... sem mapa)` no `--listar`. | código da develop |

## Os relatos de 29/11 (`--listar` com módulo sem mapa)

É o AFETADOS-LOCAIS. Dar só o módulo de teste (`--listar tests/test_vigia.py`) já dava o plano dirigido; a suíte inteira vinha quando o diff trazia o script e o teste dele (`--listar bin/forge-contador tests/test_forge_contador.py`, ou o `forge-mutante`, que passa todos os caminhos do diff), porque o `planejar` mandava todo módulo de teste do diff à suíte completa (opção C da M8, de quando a suíte local era o portão). Com a ordem do dono de 27/11 (a suíte inteira só no CI), o módulo de teste do diff passa a rodar ele mesmo, quem o importa (o fecho), quem reaproveita o código dele, quem cita o caminho dele e quem varre `tests/`, como no `--afetados`. As conferências C.1 e C.2 (`MapaCobreImportacaoEVarredura`) e a `MapaCobreOQueOsTestesLeem` passam a cobrar que esses módulos estejam no plano, no lugar da suíte completa; os dois testes renomeados pedem o rótulo `afrouxa-regra` do dono (troca da opção C da M8 pela ordem de 27/11). O módulo apagado segue na suíte completa.

Medido na develop de 29/11: `--listar bin/forge-contador tests/test_forge_contador.py` saía `suíte completa`; com a mudança sai um plano dirigido com 10 módulos (o `test_forge_contador`, os que varrem `tests/`, o índice, os oráculos e o teste de custo).
