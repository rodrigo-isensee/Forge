---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-testes-vermelho-k
commit: 0b0fc9933736bdd9684e04f4ab843a43a017a508
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, prova do vermelho com filtro (PR 1969, E900.844; revalidação E900.850)

afrouxamento real: não. No delta, os controles ficam iguais ou mais fortes: o filtro repetido sem par, que saía 0, passa a sair 2, e o módulo com `load_tests` próprio deixa de escapar do filtro. Nenhuma recusa saiu, a falha de carga aparece com qualquer filtro e, sem `-k`, nada muda.

## Parecer
Aprovado, sem achado aberto.

**Delta lido.** De `add95f89c` a `0b0fc9933`, um commit: `bin/forge-testes`, o fragmento do changelog, as três specs de mutantes e `tests/test_forge_testes_vermelho_k.py`.

**Filtro repetido sem par (o A1 desta revisão, A2 do QA): fechado.** O filtro que não casa em módulo nenhum, numa das cópias, ganha a linha `filtro sem par`, com a cópia, e a rodada sai 2, mesmo que outro filtro prove.

**`load_tests` que ignorava o filtro (A1 do QA): fechado.** O filtro é aplicado à suíte já carregada e desce às suítes internas. Vale para módulo sem `load_tests`, com `load_tests` que usa o carregador e com suíte montada à mão.

**Falha de carga.** Fica na suíte seja qual for o filtro. Com ela, naquela cópia, nenhum filtro é dado como sem par, porque não se sabe o que casaria. Se a carga falha só na base, a cópia do HEAD ainda aponta o filtro errado; se falha no HEAD, a rodada não sai 0.

**Sem `-k`.** O carregador é o `defaultTestLoader`, como antes; a filtragem, o arquivo dos sem par e a linha nova não são alcançados. Um teste fixa a saída e o registro.

**"Casou em um módulo, tem par": engana?** Não. A regra só diz que o filtro não é inútil. O módulo em que nenhum filtro casa continua saindo 2, com o nome dele, e cada linha de prova traz o módulo, a classe e o teste. A saída não avisa que um filtro casou em um módulo e não em outro, mas nenhuma linha afirma o contrário.

**Sondas.** Quatro, no repositório de brinquedo dos testes: módulo pulado na importação ao lado de filtro inexistente (saída 2, sem registro); `load_tests` que devolve um teste solto, fora de suíte (o teste roda, mas o filtro sai como sem par, saída 2); `load_tests` pelo carregador (só o teste do filtro); dois filtros em dois módulos (saída 0, cada teste com o nome). Nenhuma dá prova indevida.

**Testes e guardas.** As guardas novas têm teste de comportamento e mutante declarado, em `tests/mutantes/v052-testes-vermelho-k-3.json`; as outras duas specs foram ajustadas ao código novo. O autor não rodou a mutação local; as três specs estão verdes no CI do head.

**Provas.** `python3 -m unittest tests.test_forge_testes_vermelho_k tests.test_forge_testes_vermelho_teste`: 22 testes, OK. A suíte e a mutação são as do CI.

- ci: 0b0fc9933736bdd9684e04f4ab843a43a017a508 verde

## Histórico: 1.ª rodada (E900.844)
Aprovado em `ebd3c79174c55be29758eba80c1c7d72afef1fbb`, com o CI verde naquele head e um recomendado, hoje fechado. O texto daquela rodada:

afrouxamento real, na 1.ª rodada: não. O `-k` com `--modulos` era recusado e passa a ser aceito, mas a rodada se declara restrita na saída e no registro, e nenhum portão lê esse veredito. Rodar menos que o módulo já era possível com `M.Classe.teste`. As outras recusas seguem, e entra uma nova: filtro que não casa com teste nenhum.

**A1 (recomendado, fechado), `bin/forge-testes:1452`.** Com `-k` repetido, o filtro que não casa com nada não é apontado: `-k test_dois -k inexistente` sai 0 e as linhas de restrição citam os dois. Quem lê só o código de saída e a última linha pode supor que os dois rodaram. Sugestão: listar o filtro sem par.

**Sem `-k`.** Pela leitura do diff, a saída, o registro, os códigos e o carregador são os de antes; os testes novos fixam a saída e o registro da rodada por classe e a classe sem teste. Só muda o texto da recusa do `-k` sem `--modulos`, que continua recusado.

**Com `-k`.** A mesma lista de filtros vai ao executor das duas cópias, em JSON e num argumento só. O filtro que não casa em uma das cópias, ou nas duas, sai 2, sem veredito, e a linha diz em qual. O carregador do filtro é próprio e não alcança o que um teste use.

**A prova diz que é restrita.** A primeira e a última linha dizem o filtro, e o `testes.log` grava `modo=vermelho-restrito` com `filtro=`. Isso vale também para o filtro vazio, que casa com tudo.

**Filtro repetido: engana?** Pouco. O veredito sai por teste, com o nome, e o filtro sem par não ganha linha de prova; a última linha nega que a rodada valha como a inteira. O engano possível é o do A1, de quem não lê as linhas dos testes. O PR já declara esse limite.

**Quem lê a saída.** Busquei `--vermelho`, `modo=vermelho`, `H=ok` e `testes.log` em `bin/`, `hooks/`, `scripts/`, `.githooks/`, `.github/`, `skills/`, `agents/`, `templates/`, `docs/regras/`, `docs/engineering/` e `tests/catraca.py`: nenhum código interpreta o veredito, e nenhuma skill ou modelo de parecer aceita a prova restrita como inteira. O hook de carga continua tratando `--vermelho` como pesado, com ou sem `-k`.

**Sondas.** Três, no repositório de brinquedo dos testes: filtro repetido com um sem par (saída 0, o A1), filtro vazio (roda tudo e se declara restrita) e filtro com a caixa trocada (saída 2).

**Testes e guardas.** Cada guarda nova tem teste de comportamento e mutante declarado, em `tests/mutantes/v052-testes-vermelho-k.json` e `tests/mutantes/v052-testes-vermelho-k-2.json`.

**Provas.** `python3 -m unittest tests.test_forge_testes_vermelho_k tests.test_forge_testes_vermelho_teste`: 16 testes, OK. A suíte e a mutação são as do CI, verdes no head.
